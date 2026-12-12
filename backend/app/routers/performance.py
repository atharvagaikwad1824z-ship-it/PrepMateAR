
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_current_user, get_db
from app.models import TopicPerformance, User
from app.schemas.performance import TopicPerformanceOut
from app.models.interview import PerformanceHistory
from app.schemas.performance import PerformanceHistoryOut

router = APIRouter(
    prefix="/api/performance",
    tags=["Performance"],
)


@router.get("/", response_model=list[TopicPerformanceOut])
def get_my_topic_performance(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retrieve topic-wise performance of the logged-in user."""

    performances = (
        db.query(TopicPerformance)
        .filter(TopicPerformance.user_id == current_user.id)
        .order_by(TopicPerformance.average_score.desc())
        .all()
    )

    return performances

@router.get(
    "/history",
    response_model=list[PerformanceHistoryOut],
)
def get_performance_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    history = (
        db.query(PerformanceHistory)
        .filter(PerformanceHistory.user_id == current_user.id)
        .order_by(PerformanceHistory.recorded_at.desc())
        .all()
    )

    return history
