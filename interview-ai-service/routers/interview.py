from typing import List, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.interview_generator import generate_interview_questions
import logging

logger = logging.getLogger("interview_router")

router = APIRouter()


class GenerateQuestionsRequest(BaseModel):
    topic: str
    difficulty: str
    previously_asked_questions: Optional[List[str]] = []


class QuestionResult(BaseModel):
    questionText: str
    expectedAnswer: str
    expectedConcepts: List[str]


class GenerateQuestionsResponse(BaseModel):
    questions: List[QuestionResult]
    topic: str
    difficulty: str
    total: int


@router.post("/generate-questions", response_model=GenerateQuestionsResponse)
async def generate_questions(request: GenerateQuestionsRequest):
    """
    Phase 7 — Interview Question Engine.

    Generates an interview session with:
    - Selected topic and difficulty level
    - Five progressive questions (no duplicates)
    """
    if not request.topic or not request.topic.strip():
        raise HTTPException(status_code=400, detail="Topic is required")

    if not request.difficulty or not request.difficulty.strip():
        raise HTTPException(status_code=400, detail="Difficulty level is required")

    # Generate 5 progressive, de-duplicated questions via Gemini
    generated = generate_interview_questions(
        topic=request.topic,
        difficulty=request.difficulty,
        previously_asked=request.previously_asked_questions or []
    )

    if not generated:
        raise HTTPException(
            status_code=500,
            detail="Failed to generate questions. Check GEMINI_API_KEY."
        )

    questions = [QuestionResult(**q) for q in generated]

    return GenerateQuestionsResponse(
        questions=questions,
        topic=request.topic,
        difficulty=request.difficulty,
        total=len(questions),
    )
