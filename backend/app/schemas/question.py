
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class AnswerSubmit(BaseModel):
    """Schema for submitting or updating a candidate answer."""

    answer_text: str = Field(
        default="",
        max_length=10000,
        description="Candidate's answer to the interview question",
    )

    is_skipped: bool = False

    time_taken_seconds: Optional[int] = Field(
        default=None,
        ge=0,
        description="Time taken to answer in seconds",
    )


class AnswerOut(BaseModel):
    """Schema for returning a saved candidate answer."""

    id: int
    question_id: int
    answer_text: str
    is_skipped: bool
    time_taken_seconds: Optional[int]
    submitted_at: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)


class QuestionOut(BaseModel):
    """Schema for displaying an interview question to the candidate."""

    id: int
    order_index: int
    question_text: str
    topic: str
    subtopic: Optional[str]
    difficulty: str
    question_type: str

    model_config = ConfigDict(from_attributes=True)
