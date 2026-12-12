
from datetime import datetime
from pydantic import BaseModel, ConfigDict


class TopicPerformanceOut(BaseModel):
    id: int
    topic: str
    subtopic: str
    questions_answered: int
    average_score: float
    best_score: float
    last_score: float
    strength_level: str
    last_practiced_at: datetime | None

    model_config = ConfigDict(from_attributes=True)

class PerformanceHistoryOut(BaseModel):
    id: int
    session_id: int
    overall_score: float
    job_role: str
    topic: str
    difficulty: str
    interview_type: str
    questions_answered: int
    score_change: float | None
    weak_topics: list[str]
    recorded_at: datetime

    model_config = ConfigDict(from_attributes=True)
