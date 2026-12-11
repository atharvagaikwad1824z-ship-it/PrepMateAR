from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import DUMMY_HASH, hash_password, verify_password
from app.models import User, UserProfile
from app.schemas.user import ProfileUpdate, UserRegister


class EmailAlreadyRegistered(Exception):
    """Raised when someone registers with an email that already exists."""


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    return db.scalar(select(User).where(User.email == email.lower()))


def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
    return db.get(User, user_id)


def register_user(db: Session, data: UserRegister) -> User:
    if get_user_by_email(db, data.email):
        raise EmailAlreadyRegistered()

    user = User(
        email=data.email,
        hashed_password=hash_password(data.password),
        full_name=data.full_name,
    )
    user.profile = UserProfile()
    db.add(user)
    db.commit()  # one transaction: user and profile are saved together
    db.refresh(user)
    return user


def authenticate_user(db: Session, email: str, password: str) -> Optional[User]:
    """Return the user if credentials are right, otherwise None.
    The same amount of work is done either way, so timing reveals nothing."""
    user = get_user_by_email(db, email)
    if user is None:
        verify_password(password, DUMMY_HASH)
        return None
    if not verify_password(password, user.hashed_password):
        return None
    if not user.is_active:
        return None

    user.last_login_at = datetime.now(timezone.utc)
    db.commit()
    return user


def get_or_create_profile(db: Session, user: User) -> UserProfile:
    if user.profile is None:
        user.profile = UserProfile()
        db.commit()
        db.refresh(user)
    return user.profile


def update_profile(db: Session, user: User, data: ProfileUpdate) -> User:
    profile = get_or_create_profile(db, user)
    changes = data.model_dump(exclude_unset=True)

    if "full_name" in changes and changes["full_name"] is not None:
        user.full_name = " ".join(changes.pop("full_name").split())
    else:
        changes.pop("full_name", None)

    for field, value in changes.items():
        if field == "preferred_topics":
            value = value or []
        elif isinstance(value, str) and value.strip() == "":
            value = None  # an empty string clears the field
        setattr(profile, field, value)

    db.commit()
    db.refresh(user)
    return user