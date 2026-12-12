
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class EvaluationOut(BaseModel):
    """Schema for returning answer evaluation results."""

    id: int
    answer_id: int

    correctness_score: float
    relevance_score: float
    completeness_score: float
    clarity_score: float
    final_score: float

    positive_aspects: list[str]
    missing_concepts: list[str]
    incorrect_concepts: list[str]

    detailed_feedback: str
    suggested_improvements: list[str]
    revision_topics: list[str]

    evaluation_source: str
    model_name: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
