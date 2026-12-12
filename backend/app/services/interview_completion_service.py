
from sqlalchemy.orm import Session

from app.models import (
    AnswerEvaluation,
    CandidateAnswer,
    InterviewQuestion,
    InterviewSession,
    PerformanceHistory,
)


def complete_interview(
    db: Session,
    interview: InterviewSession,
):
    """Calculate and save the final interview performance snapshot."""

    if interview.status == "completed":
        return interview.performance_record

    questions = (
        db.query(InterviewQuestion)
        .filter(InterviewQuestion.session_id == interview.id)
        .order_by(InterviewQuestion.order_index)
        .all()
    )

    if not questions:
        raise ValueError("Interview has no questions")

    total_questions = len(questions)
    evaluated_scores = []
    questions_answered = 0
    weak_topics = set()

    for question in questions:
        answer = (
            db.query(CandidateAnswer)
            .filter(CandidateAnswer.question_id == question.id)
            .first()
        )

        if answer is None:
            raise ValueError(
                f"Question {question.order_index} has not been answered or skipped"
            )

        if answer.is_skipped:
            continue

        if not answer.answer_text.strip():
            raise ValueError(
                f"Question {question.order_index} has an empty answer"
            )

        evaluation = (
            db.query(AnswerEvaluation)
            .filter(AnswerEvaluation.answer_id == answer.id)
            .first()
        )

        if evaluation is None:
            raise ValueError(
                f"Question {question.order_index} has not been evaluated"
            )

        questions_answered += 1
        evaluated_scores.append(float(evaluation.final_score))

        if evaluation.final_score < 5.0:
            weak_topics.add(question.subtopic or question.topic)

    if not evaluated_scores:
        raise ValueError(
            "At least one non-skipped answer must be evaluated"
        )

    overall_score = round(
        sum(evaluated_scores) / total_questions, 2
    )

    previous_record = (
        db.query(PerformanceHistory)
        .filter(
            PerformanceHistory.user_id == interview.user_id,
            PerformanceHistory.topic == interview.topic,
        )
        .order_by(PerformanceHistory.recorded_at.desc())
        .first()
    )

    score_change = None

    if previous_record:
        score_change = round(
            overall_score - previous_record.overall_score, 2
        )

    strengths = []
    if overall_score >= 7.5:
        strengths.append(f"Strong overall performance in {interview.topic}")
    if questions_answered == total_questions:
        strengths.append("Attempted every interview question")

    interview.overall_score = overall_score
    interview.strengths = strengths
    interview.weaknesses = sorted(weak_topics)
    interview.summary = (
        f"You scored {overall_score}/10 in your "
        f"{interview.topic} interview. "
        f"You answered {questions_answered} out of "
        f"{total_questions} questions."
    )

    from app.models.mixins import utcnow

    interview.status = "completed"
    interview.completed_at = utcnow()

    history = PerformanceHistory(
        user_id=interview.user_id,
        session_id=interview.id,
        overall_score=overall_score,
        job_role=interview.job_role,
        topic=interview.topic,
        difficulty=interview.difficulty,
        interview_type=interview.interview_type,
        questions_answered=questions_answered,
        score_change=score_change,
        weak_topics=sorted(weak_topics),
    )

    db.add(history)
    db.flush()

    return history
