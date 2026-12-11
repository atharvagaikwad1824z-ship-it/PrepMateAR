"""Importing this package registers every model with SQLAlchemy."""

from app.models.evaluation import AnswerEvaluation, Recommendation, TopicPerformance
from app.models.interview import InterviewSession, PerformanceHistory
from app.models.question import CandidateAnswer, InterviewQuestion
from app.models.user import User, UserProfile

__all__ = [
    "User",
    "UserProfile",
    "InterviewSession",
    "PerformanceHistory",
    "InterviewQuestion",
    "CandidateAnswer",
    "AnswerEvaluation",
    "TopicPerformance",
    "Recommendation",
]