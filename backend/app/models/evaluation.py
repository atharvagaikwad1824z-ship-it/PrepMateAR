from datetime import datetime
from typing import Optional

from sqlalchemy import (
    JSON,
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.mixins import TimestampMixin, utcnow


class AnswerEvaluation(Base):
    __tablename__ = "answer_evaluations"
    __table_args__ = (
        CheckConstraint("correctness_score BETWEEN 0 AND 10", name="ck_eval_correctness"),
        CheckConstraint("relevance_score BETWEEN 0 AND 10", name="ck_eval_relevance"),
        CheckConstraint("completeness_score BETWEEN 0 AND 10", name="ck_eval_completeness"),
        CheckConstraint("clarity_score BETWEEN 0 AND 10", name="ck_eval_clarity"),
        CheckConstraint("final_score BETWEEN 0 AND 10", name="ck_eval_final"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    answer_id: Mapped[int] = mapped_column(
        ForeignKey("candidate_answers.id", ondelete="CASCADE"), unique=True, nullable=False
    )

    # Rubric scores, each out of 10
    correctness_score: Mapped[float] = mapped_column(Float, nullable=False)
    relevance_score: Mapped[float] = mapped_column(Float, nullable=False)
    completeness_score: Mapped[float] = mapped_column(Float, nullable=False)
    clarity_score: Mapped[float] = mapped_column(Float, nullable=False)
    # Weighted score, calculated by OUR code (never trusted from the AI)
    final_score: Mapped[float] = mapped_column(Float, nullable=False)

    positive_aspects: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    missing_concepts: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    incorrect_concepts: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    detailed_feedback: Mapped[str] = mapped_column(Text, default="", nullable=False)
    suggested_improvements: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    revision_topics: Mapped[list] = mapped_column(JSON, default=list, nullable=False)

    # "llm" = real model output, "fallback" = rule-based/mock. Never mix these up.
    evaluation_source: Mapped[str] = mapped_column(String(20), default="llm", nullable=False)
    model_name: Mapped[Optional[str]] = mapped_column(String(80))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    answer: Mapped["CandidateAnswer"] = relationship(back_populates="evaluation")


class TopicPerformance(TimestampMixin, Base):
    """Running summary per user, topic and subtopic (e.g. SQL / Window Functions)."""

    __tablename__ = "topic_performance"
    __table_args__ = (
        UniqueConstraint("user_id", "topic", "subtopic", name="uq_topicperf_user_topic_sub"),
        CheckConstraint("average_score BETWEEN 0 AND 10", name="ck_topicperf_avg"),
        Index("ix_topicperf_user_level", "user_id", "strength_level"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    topic: Mapped[str] = mapped_column(String(60), nullable=False)
    subtopic: Mapped[str] = mapped_column(String(100), default="General", nullable=False)

    questions_answered: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    average_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    best_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    last_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    # "Strong", "Needs Improvement" or "Weak" (thresholds in constants.py)
    strength_level: Mapped[str] = mapped_column(String(20), default="Weak", nullable=False)
    last_practiced_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    user: Mapped["User"] = relationship(back_populates="topic_performances")


class Recommendation(TimestampMixin, Base):
    __tablename__ = "recommendations"
    __table_args__ = (Index("ix_reco_user_status", "user_id", "status"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    # Which interview triggered it (kept as NULL if that session is deleted)
    session_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("interview_sessions.id", ondelete="SET NULL")
    )

    topic: Mapped[str] = mapped_column(String(60), nullable=False)
    subtopic: Mapped[Optional[str]] = mapped_column(String(100))
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    recommended_difficulty: Mapped[Optional[str]] = mapped_column(String(20))
    priority: Mapped[int] = mapped_column(Integer, default=3, nullable=False)  # 1 = highest
    status: Mapped[str] = mapped_column(String(20), default="active", nullable=False)

    user: Mapped["User"] = relationship(back_populates="recommendations")