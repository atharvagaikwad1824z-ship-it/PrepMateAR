
from datetime import timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.dependencies import get_current_user, get_db
from app.models import (
    CandidateAnswer,
    InterviewQuestion,
    InterviewSession,
    User,
)
from app.models.mixins import utcnow
from app.schemas.question import AnswerSubmit, AnswerOut


router = APIRouter(
    prefix="/api/answers",
    tags=["Answers"],
)


def get_owned_question(question_id: int, current_user: User, db: Session):
    """Find a question belonging to the logged-in user's interview."""

    question = (
        db.query(InterviewQuestion)
        .join(InterviewSession)
        .filter(
            InterviewQuestion.id == question_id,
            InterviewSession.user_id == current_user.id,
        )
        .first()
    )

    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found",
        )

    return question


def get_active_interview(question: InterviewQuestion, db: Session):
    """Ensure the interview is currently accepting answers."""

    interview = db.query(InterviewSession).filter(
        InterviewSession.id == question.session_id
    ).first()

    if not interview or interview.status != "in_progress":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This interview is not currently accepting answers",
        )

    return interview


# --------------------------------------------------
# 1. Submit or Update an Answer
# --------------------------------------------------

@router.post(
    "/question/{question_id}",
    response_model=AnswerOut,
)
def submit_answer(
    question_id: int,
    data: AnswerSubmit,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Submit a new answer or update an existing answer."""

    question = get_owned_question(question_id, current_user, db)
    get_active_interview(question, db)

    if not data.is_skipped and not data.answer_text.strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Answer cannot be empty. Mark the question as skipped instead.",
        )

    answer = (
        db.query(CandidateAnswer)
        .filter(CandidateAnswer.question_id == question_id)
        .first()
    )

    if answer:
        answer.answer_text = data.answer_text.strip()
        answer.is_skipped = data.is_skipped
        answer.time_taken_seconds = data.time_taken_seconds
        answer.submitted_at = utcnow()
    else:
        answer = CandidateAnswer(
            question_id=question_id,
            answer_text=data.answer_text.strip(),
            is_skipped=data.is_skipped,
            time_taken_seconds=data.time_taken_seconds,
            submitted_at=utcnow(),
        )
        db.add(answer)

    try:
        db.commit()
        db.refresh(answer)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save answer",
        )

    return answer


# --------------------------------------------------
# 2. Get a Saved Answer for a Question
# --------------------------------------------------

@router.get(
    "/question/{question_id}",
    response_model=AnswerOut,
)
def get_question_answer(
    question_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retrieve the logged-in user's saved answer."""

    question = get_owned_question(question_id, current_user, db)

    answer = (
        db.query(CandidateAnswer)
        .filter(CandidateAnswer.question_id == question.id)
        .first()
    )

    if not answer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No answer has been submitted for this question",
        )

    return answer


# --------------------------------------------------
# 3. Get All Answers for an Interview
# --------------------------------------------------

@router.get(
    "/interview/{interview_id}",
    response_model=list[AnswerOut],
)
def get_interview_answers(
    interview_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retrieve all saved answers for the user's interview."""

    interview = (
        db.query(InterviewSession)
        .filter(
            InterviewSession.id == interview_id,
            InterviewSession.user_id == current_user.id,
        )
        .first()
    )

    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview session not found",
        )

    answers = (
        db.query(CandidateAnswer)
        .join(InterviewQuestion)
        .filter(InterviewQuestion.session_id == interview_id)
        .order_by(InterviewQuestion.order_index)
        .all()
    )

    return answers
