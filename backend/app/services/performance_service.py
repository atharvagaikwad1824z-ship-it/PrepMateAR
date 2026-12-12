
from app.constants import (
    STRENGTH_STRONG_MIN,
    STRENGTH_NEEDS_IMPROVEMENT_MIN,
)
from app.models import (
    AnswerEvaluation,
    CandidateAnswer,
    InterviewQuestion,
    InterviewSession,
    TopicPerformance,
)
from app.models.mixins import utcnow


def recalculate_topic_performance(
    db,
    user_id: int,
    topic: str,
    subtopic: str,
):
    """Recalculate topic performance using all saved answer evaluations."""

    subtopic = subtopic or "General"

    results = (
        db.query(
            AnswerEvaluation.final_score,
            CandidateAnswer.submitted_at,
            CandidateAnswer.id,
        )
        .join(
            CandidateAnswer,
            AnswerEvaluation.answer_id == CandidateAnswer.id,
        )
        .join(
            InterviewQuestion,
            CandidateAnswer.question_id == InterviewQuestion.id,
        )
        .join(
            InterviewSession,
            InterviewQuestion.session_id == InterviewSession.id,
        )
        .filter(
            InterviewSession.user_id == user_id,
            InterviewQuestion.topic == topic,
            InterviewQuestion.subtopic == subtopic
            if subtopic != "General"
            else (
                (InterviewQuestion.subtopic == "General")
                | (InterviewQuestion.subtopic.is_(None))
            ),
        )
        .order_by(
            CandidateAnswer.submitted_at.desc(),
            CandidateAnswer.id.desc(),
        )
        .all()
    )

    performance = (
        db.query(TopicPerformance)
        .filter(
            TopicPerformance.user_id == user_id,
            TopicPerformance.topic == topic,
            TopicPerformance.subtopic == subtopic,
        )
        .first()
    )

    if not results:
        if performance:
            db.delete(performance)
        return None

    scores = [float(result.final_score) for result in results]

    average_score = round(sum(scores) / len(scores), 2)
    best_score = round(max(scores), 2)
    last_score = round(scores[0], 2)

    if not performance:
        performance = TopicPerformance(
            user_id=user_id,
            topic=topic,
            subtopic=subtopic,
        )
        db.add(performance)

    performance.questions_answered = len(scores)
    performance.average_score = average_score
    performance.best_score = best_score
    performance.last_score = last_score

    if average_score >= STRENGTH_STRONG_MIN:
        performance.strength_level = "Strong"
    elif average_score >= STRENGTH_NEEDS_IMPROVEMENT_MIN:
        performance.strength_level = "Needs Improvement"
    else:
        performance.strength_level = "Weak"

    performance.last_practiced_at = (
        results[0].submitted_at or utcnow()
    )

    return performance
