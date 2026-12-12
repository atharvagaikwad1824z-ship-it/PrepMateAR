
from datetime import datetime

from pydantic import BaseModel, ConfigDict, field_validator

from app.constants import (
    JOB_ROLES,
    DIFFICULTIES,
    TOPICS,
    QUESTION_COUNTS,
    INTERVIEW_TYPES,
)


class InterviewCreate(BaseModel):
    job_role: str
    difficulty: str
    topic: str
    num_questions: int
    interview_type: str

    @field_validator("job_role")
    @classmethod
    def validate_job_role(cls, value):
        if value not in JOB_ROLES:
            raise ValueError("Invalid job role")
        return value

    @field_validator("difficulty")
    @classmethod
    def validate_difficulty(cls, value):
        if value not in DIFFICULTIES:
            raise ValueError("Invalid difficulty")
        return value

    @field_validator("topic")
    @classmethod
    def validate_topic(cls, value):
        if value not in TOPICS:
            raise ValueError("Invalid topic")
        return value

    @field_validator("num_questions")
    @classmethod
    def validate_question_count(cls, value):
        if value not in QUESTION_COUNTS:
            raise ValueError("Invalid number of questions")
        return value

    @field_validator("interview_type")
    @classmethod
    def validate_interview_type(cls, value):
        if value not in INTERVIEW_TYPES:
            raise ValueError("Invalid interview type")
        return value


class InterviewSessionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    job_role: str
    difficulty: str
    topic: str
    num_questions: int
    interview_type: str
    status: str
    created_at: datetime
