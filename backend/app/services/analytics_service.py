
from sqlalchemy.orm import Session

from app.models import InterviewSession
from app.models.interview import PerformanceHistory


def get_dashboard_analytics(db: Session, user_id: int):
    # Fetch all interviews belonging to the user
    interviews = (
        db.query(InterviewSession)
        .filter(InterviewSession.user_id == user_id)
        .all()
    )

    # Fetch completed interview history
    history = (
        db.query(PerformanceHistory)
        .filter(PerformanceHistory.user_id == user_id)
        .order_by(PerformanceHistory.recorded_at.asc())
        .all()
    )

    total_interviews = len(interviews)

    completed_interviews = sum(
        1 for interview in interviews
        if interview.status == "completed"
    )

    in_progress_interviews = sum(
        1 for interview in interviews
        if interview.status == "in_progress"
    )

    scores = [
        float(record.overall_score)
        for record in history
    ]

    average_score = (
        round(sum(scores) / len(scores), 2)
        if scores else 0.0
    )

    best_score = max(scores) if scores else 0.0

    total_questions_answered = sum(
        record.questions_answered
        for record in history
    )

    score_trend = [
        {
            "session_id": record.session_id,
            "topic": record.topic,
            "overall_score": float(record.overall_score),
            "recorded_at": record.recorded_at,
        }
        for record in history
    ]

    return {
        "summary": {
            "total_interviews": total_interviews,
            "completed_interviews": completed_interviews,
            "in_progress_interviews": in_progress_interviews,
            "average_score": average_score,
            "best_score": best_score,
            "total_questions_answered": total_questions_answered,
        },
        "score_trend": score_trend,
    }
