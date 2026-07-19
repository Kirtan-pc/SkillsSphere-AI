from typing import List, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.learning_recommender import generate_learning_plan

router = APIRouter()


class RecommendLearningRequest(BaseModel):
    weak_concepts: List[str]
    topic: Optional[str] = "React"


class LearningPlanItem(BaseModel):
    concept: str
    explanation: str
    resources: List[str]
    studyOrder: int = 1
    estimatedTime: str = "1-2 hours"


class RecommendLearningResponse(BaseModel):
    """
    Phase 11 — Personalized Learning Recommendations response.

    Fields:
        plan:       Ordered list of concept-specific study plans
        summary:    Overall learning path summary
        totalTime:  Total estimated study time across all concepts
    """
    plan: List[LearningPlanItem]
    summary: str = ""
    totalTime: str = ""


@router.post("/recommend-learning", response_model=RecommendLearningResponse)
async def recommend_learning(request: RecommendLearningRequest):
    """
    Phase 11 — Learning Recommendations.

    Generates a personalized learning plan based on weak concepts
    detected in Phase 10 (Weak Concept Detection).

    Pipeline:
        Weak Concepts → Retrieve Related Docs (RAG) → Gemini → Ordered Learning Plan
    """
    if not request.weak_concepts:
        raise HTTPException(
            status_code=400,
            detail="weak_concepts list cannot be empty"
        )

    result = generate_learning_plan(request.weak_concepts, request.topic or "React")

    return RecommendLearningResponse(
        plan=[LearningPlanItem(**item) for item in result.get("plan", [])],
        summary=result.get("summary", ""),
        totalTime=result.get("totalTime", ""),
    )
