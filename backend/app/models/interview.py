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
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.mixins import TimestampMixin, utcnow


class InterviewSession(TimestampMixin, Base):
    """One interview attempt. Repeating an interview creates a NEW row."""

    __tablename__ = "interview_sessions"
    __table_args__ = (
        CheckConstraint(
            "overall_score IS NULL OR (overall_score >= 0 AND overall_score <= 10)",
            name="ck_session_overall_score_range",
        ),
        Index("ix_sessions_user_created", "user_id", "created_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )

    # Interview configuration
    job_role: Mapped[str] = mapped_column(String(50), nullable=False)
    topic: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    difficulty: Mapped[str] = mapped_column(String(20), nullable=False)
    interview_type: Mapped[str] = mapped_column(String(20), nullable=False)
    num_questions: Mapped[int] = mapped_column(Integer, nullable=False)

    # Lifecycle
    status: Mapped[str] = mapped_column(String(20), default="created", nullable=False, index=True)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    # Results (filled when the interview is completed)
    overall_score: Mapped[Optional[float]] = mapped_column(Float)  # 0-10
    summary: Mapped[Optional[str]] = mapped_column(Text)
    strengths: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    weaknesses: Mapped[list] = mapped_column(JSON, default=list, nullable=False)

    # Which AI provider produced the questions: "openai", "gemini", "mock", ...
    # Lets the app clearly separate real LLM output from fallback/mock output.
    ai_provider: Mapped[Optional[str]] = mapped_column(String(30))

    user: Mapped["User"] = relationship(back_populates="sessions")
    questions: Mapped[list["InterviewQuestion"]] = relationship(
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="InterviewQuestion.order_index",
    )
    performance_record: Mapped[Optional["PerformanceHistory"]] = relationship(
        back_populates="session", uselist=False, cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<InterviewSession id={self.id} {self.job_role}/{self.topic}/{self.difficulty}>"


class PerformanceHistory(Base):
    """Snapshot of a finished session, so trend charts need no heavy joins."""

    __tablename__ = "performance_history"
    __table_args__ = (
        CheckConstraint(
            "overall_score >= 0 AND overall_score <= 10",
            name="ck_history_overall_score_range",
        ),
        Index("ix_history_user_recorded", "user_id", "recorded_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    session_id: Mapped[int] = mapped_column(
        ForeignKey("interview_sessions.id", ondelete="CASCADE"), unique=True, nullable=False
    )

    overall_score: Mapped[float] = mapped_column(Float, nullable=False)
    job_role: Mapped[str] = mapped_column(String(50), nullable=False)
    topic: Mapped[str] = mapped_column(String(60), nullable=False)
    difficulty: Mapped[str] = mapped_column(String(20), nullable=False)
    interview_type: Mapped[str] = mapped_column(String(20), nullable=False)
    questions_answered: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    # Change versus the previous attempt in the same topic (None for the first attempt)
    score_change: Mapped[Optional[float]] = mapped_column(Float)
    weak_topics: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="performance_history")
    session: Mapped["InterviewSession"] = relationship(back_populates="performance_record")