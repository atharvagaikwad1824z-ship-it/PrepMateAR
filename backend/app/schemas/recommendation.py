
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class RecommendationOut(BaseModel):
    id: int
    topic: str
    subtopic: Optional[str]
    title: str
    description: str
    recommended_difficulty: Optional[str]
    priority: int
    status: str
    session_id: Optional[int]

    model_config = ConfigDict(from_attributes=True)


class RecommendationStatusUpdate(BaseModel):
    status: str
