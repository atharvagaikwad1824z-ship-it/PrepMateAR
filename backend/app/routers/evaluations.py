
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.dependencies import get_current_user, get_db
from app.models import (
    AnswerEvaluation,
    CandidateAnswer,
    InterviewQuestion,
    InterviewSession,
    User,
)
from app.schemas.evaluation import EvaluationOut
from app.services.evaluation_service import evaluate_answer
from app.services.performance_service import recalculate_topic_performance
from app.services.recommendation_service import generate_recommendations


router = APIRouter(
    prefix="/api/evaluations",
    tags=["Evaluations"],
)


# --------------------------------------------------
# 1. Evaluate a Candidate Answer
# --------------------------------------------------

@router.post(
    "/answer/{answer_id}",
    response_model=EvaluationOut,
)
def evaluate_candidate_answer(
    answer_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Evaluate an answer and automatically update performance and recommendations."""

    answer = (
        db.query(CandidateAnswer)
        .join(InterviewQuestion)
        .join(InterviewSession)
        .filter(
            CandidateAnswer.id == answer_id,
            InterviewSession.user_id == current_user.id,
        )
        .first()
    )

    if not answer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Answer not found",
        )

    if answer.is_skipped or not answer.answer_text.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Skipped or empty answers cannot be evaluated",
        )

    question = answer.question

    if not question.reference_answer:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Reference answer is not available",
        )

    result = evaluate_answer(
        answer_text=answer.answer_text,
        reference_answer=question.reference_answer,
        expected_concepts=question.expected_concepts or [],
    )

    evaluation = (
        db.query(AnswerEvaluation)
        .filter(AnswerEvaluation.answer_id == answer.id)
        .first()
    )

    try:
        if evaluation:
            # Update existing evaluation.
            for key, value in result.items():
                setattr(evaluation, key, value)

        else:
            # Create a new evaluation.
            evaluation = AnswerEvaluation(
                answer_id=answer.id,
                **result,
            )
            db.add(evaluation)

        # Save evaluation temporarily.
        db.flush()

        # Recalculate topic performance.
        recalculate_topic_performance(
            db=db,
            user_id=current_user.id,
            topic=question.topic,
            subtopic=question.subtopic or "General",
        )

        # Automatically generate or update recommendations.
        generate_recommendations(
            db=db,
            user_id=current_user.id,
            session_id=question.session_id,
        )

        # Commit all changes together.
        db.commit()
        db.refresh(evaluation)

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save answer evaluation and recommendations",
        )

    return evaluation


# --------------------------------------------------
# 2. Retrieve an Answer Evaluation
# --------------------------------------------------

@router.get(
    "/answer/{answer_id}",
    response_model=EvaluationOut,
)
def get_answer_evaluation(
    answer_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retrieve the evaluation of a submitted answer."""

    answer = (
        db.query(CandidateAnswer)
        .join(InterviewQuestion)
        .join(InterviewSession)
        .filter(
            CandidateAnswer.id == answer_id,
            InterviewSession.user_id == current_user.id,
        )
        .first()
    )

    if not answer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Answer not found",
        )

    evaluation = (
        db.query(AnswerEvaluation)
        .filter(AnswerEvaluation.answer_id == answer.id)
        .first()
    )

    if not evaluation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evaluation not found",
        )

    return evaluation
