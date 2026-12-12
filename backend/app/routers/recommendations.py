
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.dependencies import get_current_user, get_db
from app.models import Recommendation, User
from app.schemas.recommendation import (
    RecommendationOut,
    RecommendationStatusUpdate,
)
from app.services.recommendation_service import generate_recommendations


router = APIRouter(
    prefix="/api/recommendations",
    tags=["Recommendations"],
)


# --------------------------------------------------
# 1. Get User Recommendations
# --------------------------------------------------

@router.get(
    "/",
    response_model=list[RecommendationOut],
)
def get_my_recommendations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retrieve active recommendations belonging to the logged-in user."""

    return (
        db.query(Recommendation)
        .filter(
            Recommendation.user_id == current_user.id,
            Recommendation.status == "active",
        )
        .order_by(
            Recommendation.priority.asc(),
            Recommendation.id.desc(),
        )
        .all()
    )

# --------------------------------------------------
# 2. Update Recommendation Status
# --------------------------------------------------

@router.patch(
    "/{recommendation_id}/status",
    response_model=RecommendationOut,
)
def update_recommendation_status(
    recommendation_id: int,
    payload: RecommendationStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Mark a recommendation as completed or dismissed."""

    if payload.status not in ["completed", "dismissed"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Status must be completed or dismissed",
        )

    recommendation = (
        db.query(Recommendation)
        .filter(
            Recommendation.id == recommendation_id,
            Recommendation.user_id == current_user.id,
        )
        .first()
    )

    if not recommendation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recommendation not found",
        )

    recommendation.status = payload.status

    try:
        db.commit()
        db.refresh(recommendation)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update recommendation",
        )

    return recommendation


# --------------------------------------------------
# 3. Generate Recommendations Manually
# --------------------------------------------------

@router.post(
    "/generate",
    response_model=list[RecommendationOut],
)
def create_recommendations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Generate recommendations using existing topic performance."""

    try:
        recommendations = generate_recommendations(
            db=db,
            user_id=current_user.id,
        )

        db.commit()

        for recommendation in recommendations:
            db.refresh(recommendation)

        return recommendations

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate recommendations",
        )
