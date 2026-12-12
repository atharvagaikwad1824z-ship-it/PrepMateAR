
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DashboardSummaryOut(BaseModel):
    total_interviews: int
    completed_interviews: int
    in_progress_interviews: int
    average_score: float
    best_score: float
    total_questions_answered: int


class ScoreTrendOut(BaseModel):
    session_id: int
    topic: str
    overall_score: float
    recorded_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AnalyticsDashboardOut(BaseModel):
    summary: DashboardSummaryOut
    score_trend: list[ScoreTrendOut]
