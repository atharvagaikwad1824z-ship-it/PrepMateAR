
from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session

from app.constants import (
    JOB_ROLES,
    DIFFICULTIES,
    TOPICS,
    QUESTION_COUNTS,
    INTERVIEW_TYPES,
)
from app.dependencies import get_current_user, get_db
from app.models import InterviewSession, InterviewQuestion, User
from app.models.mixins import utcnow
from app.services.question_generator import generate_questions
from app.schemas.interview import InterviewCreate, InterviewSessionOut
from app.services.interview_completion_service import complete_interview


router = APIRouter(
    prefix="/api/interviews",
    tags=["Interviews"],
)


# --------------------------------------------------
# GET INTERVIEW OPTIONS
# --------------------------------------------------

@router.get("/options")
def get_interview_options():
    return {
        "job_roles": JOB_ROLES,
        "difficulties": DIFFICULTIES,
        "topics": TOPICS,
        "question_counts": QUESTION_COUNTS,
        "interview_types": INTERVIEW_TYPES,
    }


# --------------------------------------------------
# CREATE INTERVIEW
# --------------------------------------------------

@router.post(
    "/",
    response_model=InterviewSessionOut,
    status_code=status.HTTP_201_CREATED,
)
def create_interview(
    data: InterviewCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    interview = InterviewSession(
        user_id=current_user.id,
        job_role=data.job_role,
        difficulty=data.difficulty,
        topic=data.topic,
        num_questions=data.num_questions,
        interview_type=data.interview_type,
        status="created",
    )

    db.add(interview)
    db.commit()
    db.refresh(interview)

    return interview


# --------------------------------------------------
# GET ALL USER INTERVIEWS
# --------------------------------------------------

@router.get("/", response_model=list[InterviewSessionOut])
def get_my_interviews(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    interviews = (
        db.query(InterviewSession)
        .filter(InterviewSession.user_id == current_user.id)
        .order_by(InterviewSession.created_at.desc())
        .all()
    )

    return interviews


# --------------------------------------------------
# GET INTERVIEW BY ID
# --------------------------------------------------

@router.get("/{interview_id}", response_model=InterviewSessionOut)
def get_interview_by_id(
    interview_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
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
            status_code=404,
            detail="Interview session not found",
        )

    return interview


# --------------------------------------------------
# GET COMPLETED INTERVIEW DETAILS
# --------------------------------------------------

@router.get("/{interview_id}/details")
def get_interview_details(
    interview_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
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
            status_code=404,
            detail="Interview session not found",
        )

    questions = (
        db.query(InterviewQuestion)
        .filter(InterviewQuestion.session_id == interview_id)
        .order_by(InterviewQuestion.order_index)
        .all()
    )

    question_details = []

    for question in questions:
        answer = question.answer
        evaluation = answer.evaluation if answer else None

        question_details.append({
            "id": question.id,
            "order_index": question.order_index,
            "question_text": question.question_text,
            "topic": question.topic,
            "difficulty": question.difficulty,

            "answer": {
                "id": answer.id,
                "answer_text": answer.answer_text,
                "is_skipped": answer.is_skipped,
            } if answer else None,

            "evaluation": {
                "correctness_score": evaluation.correctness_score,
                "relevance_score": evaluation.relevance_score,
                "completeness_score": evaluation.completeness_score,
                "clarity_score": evaluation.clarity_score,
                "final_score": evaluation.final_score,
                "detailed_feedback": evaluation.detailed_feedback,
                "positive_aspects": evaluation.positive_aspects,
                "missing_concepts": evaluation.missing_concepts,
                "suggested_improvements": evaluation.suggested_improvements,
            } if evaluation else None,
        })

    return {
        "interview_id": interview.id,
        "job_role": interview.job_role,
        "topic": interview.topic,
        "difficulty": interview.difficulty,
        "overall_score": interview.overall_score,
        "status": interview.status,
        "questions": question_details,
    }


# --------------------------------------------------
# START INTERVIEW
# --------------------------------------------------

@router.post("/{interview_id}/start")
def start_interview(
    interview_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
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
            status_code=404,
            detail="Interview session not found",
        )

    if interview.status == "completed":
        raise HTTPException(
            status_code=400,
            detail="This interview has already been completed",
        )

    if interview.status == "in_progress":
        existing_questions = (
            db.query(InterviewQuestion)
            .filter(InterviewQuestion.session_id == interview.id)
            .order_by(InterviewQuestion.order_index)
            .all()
        )

        return {
            "message": "Interview is already in progress",
            "interview_id": interview.id,
            "status": interview.status,
            "questions": [
                {
                    "id": q.id,
                    "order_index": q.order_index,
                    "question_text": q.question_text,
                    "topic": q.topic,
                    "subtopic": q.subtopic,
                    "difficulty": q.difficulty,
                }
                for q in existing_questions
            ],
        }

    try:
        generated_questions = generate_questions(
            job_role=interview.job_role,
            topic=interview.topic,
            difficulty=interview.difficulty,
            num_questions=interview.num_questions,
            interview_type=interview.interview_type,
        )

        for question_data in generated_questions:
            db.add(
                InterviewQuestion(
                    session_id=interview.id,
                    **question_data,
                )
            )

        interview.status = "in_progress"
        interview.started_at = utcnow()
        interview.ai_provider = "question_bank"

        db.commit()
        db.refresh(interview)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to start interview",
        )

    saved_questions = (
        db.query(InterviewQuestion)
        .filter(InterviewQuestion.session_id == interview.id)
        .order_by(InterviewQuestion.order_index)
        .all()
    )

    return {
        "message": "Interview started successfully",
        "interview_id": interview.id,
        "status": interview.status,
        "questions": [
            {
                "id": q.id,
                "order_index": q.order_index,
                "question_text": q.question_text,
                "topic": q.topic,
                "subtopic": q.subtopic,
                "difficulty": q.difficulty,
            }
            for q in saved_questions
        ],
    }


# --------------------------------------------------
# COMPLETE INTERVIEW
# --------------------------------------------------

@router.post("/{interview_id}/complete")
def finish_interview(
    interview_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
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
            status_code=404,
            detail="Interview session not found",
        )

    if interview.status == "completed":
        return {
            "message": "Interview is already completed",
            "interview_id": interview.id,
            "overall_score": interview.overall_score,
        }

    if interview.status != "in_progress":
        raise HTTPException(
            status_code=400,
            detail="Only in-progress interviews can be completed",
        )

    try:
        history = complete_interview(
            db=db,
            interview=interview,
        )

        db.commit()
        db.refresh(interview)
        db.refresh(history)

        return {
            "message": "Interview completed successfully",
            "interview_id": interview.id,
            "overall_score": interview.overall_score,
            "questions_answered": history.questions_answered,
            "score_change": history.score_change,
            "strengths": interview.strengths,
            "weaknesses": interview.weaknesses,
            "status": interview.status,
        }

    except ValueError as error:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to complete interview",
        )
