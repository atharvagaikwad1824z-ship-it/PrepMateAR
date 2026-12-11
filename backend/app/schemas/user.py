from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.constants import JOB_ROLES, TOPICS

EXPERIENCE_LEVELS = ["Student", "Fresher", "1-3 years", "3+ years"]


class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    full_name: str = Field(min_length=2, max_length=100)

    @field_validator("email")
    @classmethod
    def lowercase_email(cls, value: str) -> str:
        return value.lower()

    @field_validator("full_name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        value = " ".join(value.split())
        if len(value) < 2:
            raise ValueError("Full name must be at least 2 characters")
        return value

    @field_validator("password")
    @classmethod
    def strong_password(cls, value: str) -> str:
        if not any(c.isalpha() for c in value) or not any(c.isdigit() for c in value):
            raise ValueError("Password must contain at least one letter and one number")
        return value


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=72)

    @field_validator("email")
    @classmethod
    def lowercase_email(cls, value: str) -> str:
        return value.lower()


class UserOut(BaseModel):
    """Safe user data. The password hash is never included."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    full_name: str
    is_active: bool
    created_at: datetime
    last_login_at: Optional[datetime] = None


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class ProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    target_role: Optional[str] = None
    experience_level: Optional[str] = None
    education: Optional[str] = None
    bio: Optional[str] = None
    preferred_topics: list[str] = []


class ProfileUpdate(BaseModel):
    """Every field is optional, so the client can send only what changed."""

    full_name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    target_role: Optional[str] = None
    experience_level: Optional[str] = None
    education: Optional[str] = Field(default=None, max_length=150)
    bio: Optional[str] = Field(default=None, max_length=1000)
    preferred_topics: Optional[list[str]] = Field(default=None, max_length=14)

    @field_validator("target_role")
    @classmethod
    def valid_role(cls, value: Optional[str]) -> Optional[str]:
        if value is not None and value != "" and value not in JOB_ROLES:
            raise ValueError(f"target_role must be one of: {', '.join(JOB_ROLES)}")
        return value

    @field_validator("experience_level")
    @classmethod
    def valid_experience(cls, value: Optional[str]) -> Optional[str]:
        if value is not None and value != "" and value not in EXPERIENCE_LEVELS:
            raise ValueError(f"experience_level must be one of: {', '.join(EXPERIENCE_LEVELS)}")
        return value

    @field_validator("preferred_topics")
    @classmethod
    def valid_topics(cls, value: Optional[list[str]]) -> Optional[list[str]]:
        if value is None:
            return value
        invalid = [t for t in value if t not in TOPICS]
        if invalid:
            raise ValueError(f"Unknown topics: {', '.join(invalid)}")
        return list(dict.fromkeys(value))  # remove duplicates, keep order


class UserProfileResponse(BaseModel):
    user: UserOut
    profile: ProfileOut