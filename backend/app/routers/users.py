from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_current_user, get_db
from app.models import User
from app.schemas.user import ProfileOut, ProfileUpdate, UserOut, UserProfileResponse
from app.services import auth_service

router = APIRouter(prefix="/api/users", tags=["Users"])


def _build_response(user: User) -> UserProfileResponse:
    return UserProfileResponse(
        user=UserOut.model_validate(user),
        profile=ProfileOut.model_validate(user.profile),
    )


@router.get("/profile", response_model=UserProfileResponse)
def get_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    auth_service.get_or_create_profile(db, current_user)
    return _build_response(current_user)


@router.put("/profile", response_model=UserProfileResponse)
def update_profile(
    data: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user = auth_service.update_profile(db, current_user, data)
    return _build_response(user)