from datetime import datetime
from typing import Optional

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.mixins import TimestampMixin


class InterviewQuestion(TimestampMixin, Base):
    __tablename__ = "interview_questions"
    __table_args__ = (
        UniqueConstraint("session_id", "order_index", name="uq_question_session_order"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    session_id: Mapped[int] = mapped_column(
        ForeignKey("interview_sessions.id", ondelete="CASCADE"), index=True, nullable=False
    )
    order_index: Mapped[int] = mapped_column(Integer, nullable=False)  # 1, 2, 3 ...

    question_text: Mapped[str] = mapped_column(Text, nullable=False)
    job_role: Mapped[str] = mapped_column(String(50), nullable=False)
    topic: Mapped[str] = mapped_column(String(60), nullable=False)
    # Finer-grained concept, e.g. "Window Functions". Drives weak-topic analysis.
    subtopic: Mapped[Optional[str]] = mapped_column(String(100))
    difficulty: Mapped[str] = mapped_column(String(20), nullable=False)
    question_type: Mapped[str] = mapped_column(String(20), default="Technical", nullable=False)

    expected_concepts: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    reference_answer: Mapped[Optional[str]] = mapped_column(Text)

    # Set only for follow-up questions
    parent_question_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("interview_questions.id", ondelete="SET NULL")
    )
    # "llm", "mock" or "question_bank": shows where the question came from
    source: Mapped[str] = mapped_column(String(20), default="llm", nullable=False)

    session: Mapped["InterviewSession"] = relationship(back_populates="questions")
    answer: Mapped[Optional["CandidateAnswer"]] = relationship(
        back_populates="question",
        uselist=False,
        cascade="all, delete-orphan",
        foreign_keys="CandidateAnswer.question_id",
    )

    def __repr__(self) -> str:
        return f"<InterviewQuestion id={self.id} #{self.order_index}>"


class CandidateAnswer(TimestampMixin, Base):
    """One answer per question. The user may edit it until the interview ends."""

    __tablename__ = "candidate_answers"

    id: Mapped[int] = mapped_column(primary_key=True)
    question_id: Mapped[int] = mapped_column(
        ForeignKey("interview_questions.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    answer_text: Mapped[str] = mapped_column(Text, default="", nullable=False)
    is_skipped: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    time_taken_seconds: Mapped[Optional[int]] = mapped_column(Integer)
    submitted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    question: Mapped["InterviewQuestion"] = relationship(
        back_populates="answer", foreign_keys=[question_id]
    )
    evaluation: Mapped[Optional["AnswerEvaluation"]] = relationship(
        back_populates="answer", uselist=False, cascade="all, delete-orphan"
    )