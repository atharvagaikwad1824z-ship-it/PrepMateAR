"""Checks the whole schema in an in-memory SQLite database.
Your real prepmate.db is NOT touched.

Run from the backend folder:  python -m scripts.smoke_test_db
"""

import sys
from datetime import datetime, timezone

from sqlalchemy import create_engine, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from app import models
from app.database import Base
from app.models import (
    AnswerEvaluation,
    CandidateAnswer,
    InterviewQuestion,
    InterviewSession,
    PerformanceHistory,
    Recommendation,
    TopicPerformance,
    User,
    UserProfile,
)

results: list[bool] = []


def check(name: str, condition: bool) -> None:
    results.append(condition)
    print(f"  [{'PASS' if condition else 'FAIL'}] {name}")


def count(db, model) -> int:
    return db.scalar(select(func.count()).select_from(model))


def main() -> int:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine, expire_on_commit=False)
    db = Session()

    print("\nPrepMate database smoke test\n")

    # 1. All 9 tables exist
    table_names = set(Base.metadata.tables.keys())
    expected = {
        "users", "user_profiles", "interview_sessions", "interview_questions",
        "candidate_answers", "answer_evaluations", "performance_history",
        "topic_performance", "recommendations",
    }
    check("All 9 tables are created", table_names == expected)

    # 2. Insert a full chain of related records
    user = User(email="test@example.com", hashed_password="x", full_name="Test User")
    user.profile = UserProfile(target_role="Data Analyst", preferred_topics=["SQL"])
    session = InterviewSession(
        job_role="Data Analyst", topic="SQL", difficulty="Medium",
        interview_type="Technical", num_questions=5, status="completed",
        overall_score=8.05, ai_provider="mock",
    )
    question = InterviewQuestion(
        order_index=1,
        question_text="Explain INNER JOIN vs LEFT JOIN.",
        job_role="Data Analyst", topic="SQL", subtopic="JOIN operations",
        difficulty="Medium", expected_concepts=["inner join", "left join", "NULL"],
        source="mock",
    )
    answer = CandidateAnswer(answer_text="INNER JOIN returns matching rows only...")
    # Rubric example from your synopsis: 8, 9, 7, 8  ->  8.05
    final = 8 * 0.40 + 9 * 0.25 + 7 * 0.20 + 8 * 0.15
    evaluation = AnswerEvaluation(
        correctness_score=8, relevance_score=9, completeness_score=7, clarity_score=8,
        final_score=final, missing_concepts=["NULL handling"], evaluation_source="fallback",
    )
    answer.evaluation = evaluation
    question.answer = answer
    session.questions.append(question)
    session.performance_record = PerformanceHistory(
        user=user, overall_score=8.05, job_role="Data Analyst", topic="SQL",
        difficulty="Medium", interview_type="Technical", questions_answered=1,
    )
    user.sessions.append(session)
    user.topic_performances.append(
        TopicPerformance(
            topic="SQL", subtopic="JOIN operations", questions_answered=1,
            average_score=8.05, best_score=8.05, last_score=8.05,
            strength_level="Strong", last_practiced_at=datetime.now(timezone.utc),
        )
    )
    user.recommendations.append(
        Recommendation(topic="SQL", subtopic="Window Functions",
                       title="Practise SQL window functions", priority=1)
    )
    db.add(user)
    db.commit()
    check("Full chain of related records saves", count(db, User) == 1)

    # 3. Relationships read back correctly
    loaded = db.scalar(select(User).where(User.email == "test@example.com"))
    ev = loaded.sessions[0].questions[0].answer.evaluation
    check("User -> session -> question -> answer -> evaluation works", ev is not None)
    check("Weighted score is 8.05", round(ev.final_score, 2) == 8.05)
    check("JSON list columns round-trip", ev.missing_concepts == ["NULL handling"])
    check("Timestamps are filled", loaded.created_at is not None and loaded.updated_at is not None)

    # 4. Duplicate email is rejected
    db.add(User(email="test@example.com", hashed_password="y", full_name="Dup"))
    try:
        db.flush()
        check("Duplicate email is rejected", False)
    except IntegrityError:
        check("Duplicate email is rejected", True)
    db.rollback()

    # 5. Out-of-range score is rejected by the database itself
    ev = db.scalar(select(AnswerEvaluation))
    ev.correctness_score = 11
    try:
        db.flush()
        check("Score above 10 is rejected", False)
    except IntegrityError:
        check("Score above 10 is rejected", True)
    db.rollback()

    # 6. A second attempt never overwrites the first (TC11)
    user = db.scalar(select(User))
    user.sessions.append(
        InterviewSession(job_role="Data Analyst", topic="SQL", difficulty="Medium",
                         interview_type="Technical", num_questions=5)
    )
    db.commit()
    check("Repeated interview creates a new session", count(db, InterviewSession) == 2)

    # 7. Deleting a user removes everything they own
    db.delete(db.scalar(select(User)))
    db.commit()
    leftovers = sum(
        count(db, m) for m in (
            User, UserProfile, InterviewSession, InterviewQuestion, CandidateAnswer,
            AnswerEvaluation, PerformanceHistory, TopicPerformance, Recommendation,
        )
    )
    check("Deleting a user cascades to all related tables", leftovers == 0)

    db.close()
    passed, total = sum(results), len(results)
    print(f"\n{passed}/{total} checks passed\n")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())