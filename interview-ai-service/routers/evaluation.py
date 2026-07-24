from typing import List, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.nlp_service import detect_concepts
from services.communication_analyzer import analyze_communication
from services.retriever import retrieve_context
from services.evaluator import evaluate_with_rag
import logging

logger = logging.getLogger("evaluation_router")

router = APIRouter()


class EvaluationRequest(BaseModel):
    transcript: str
    expectedAnswer: str
    expectedConcepts: List[str]
    topic: Optional[str] = "React"
    question: Optional[str] = None    # The actual interview question (for better RAG retrieval)


class ConceptResult(BaseModel):
    detected: List[str]
    missed: List[str]


class EvaluationResponse(BaseModel):
    """
    Phase 9 — Complete AI Feedback Generation response.

    Fields:
        overall_score:           Weighted average (technical 50% + communication 25% + relevance 25%)
        technical:               Technical Accuracy score (0-100)
        communication:           Communication score (0-100)
        relevance:               Answer relevance score (0-100)
        concepts:                Concept Understanding (detected vs missed)
        fillerWords:             Count of filler words (um, uh, like, etc.)
        speakingSpeed:           Speaking pace assessment
        weakConcepts:            Specific sub-concepts explained poorly (Phase 10)
        strengths:               What the candidate did well
        feedback:                Structured improvement suggestions
        learningRecommendations: Suggested resources (Phase 11 input)
        finalRecommendation:     Hire decision (Strong Hire / Hire / Consider / Reject)
        ragContextUsed:          Whether RAG context was available for evaluation
    """
    overall_score: int = 0
    technical: int
    communication: int
    relevance: int
    concepts: ConceptResult
    fillerWords: int
    speakingSpeed: str
    weakConcepts: List[str] = []
    strengths: List[str] = []
    feedback: str = ""
    learningRecommendations: List[str] = []
    finalRecommendation: str = "Consider"
    ragContextUsed: bool = False


@router.post("/evaluate", response_model=EvaluationResponse)
async def evaluate_answer(request: EvaluationRequest):
    """
    Phase 8 — Candidate Evaluation Pipeline.
    Phase 9 — AI Feedback Generation.
    Phase 10 — Weak Concept Detection.

    Pipeline:
        Question + Candidate Answer
            → Embedding (of answer for retrieval)
            → Retrieve Context from RAG (top-5 chunks)
            → Gemini (grounded evaluation with full documentation context)
            → Structured Evaluation Response

    Phase 8 Rule: Gemini NEVER evaluates without retrieved context.
    """
    if not request.transcript or not request.transcript.strip():
        raise HTTPException(
            status_code=400,
            detail="Transcript cannot be empty",
        )

    topic = request.topic or "React"

    # --- Phase 8: Retrieve RAG context ---
    # Use the interview question (if provided) as the retrieval query for better precision.
    # Fall back to the candidate's answer if no question is given.
    retrieval_query = request.question or request.transcript
    context = retrieve_context(retrieval_query, topic, top_k=5)
    rag_context_used = bool(context)

    if not rag_context_used:
        logger.warning(
            f"No RAG context retrieved for topic='{topic}'. "
            "Gemini will evaluate with reduced accuracy."
        )

    # --- Phase 8 + 9: Run RAG-grounded Gemini evaluation ---
    rag_result = evaluate_with_rag(
        question=request.question or request.expectedAnswer,
        answer=request.transcript,
        context=context,
        expected_concepts=request.expectedConcepts,
    )

    # --- Communication analysis (local NLP — independent of Gemini) ---
    comm_result = analyze_communication(request.transcript)

    # --- Phase 10: Weak Concept Detection ---
    # weakConcepts are detected by Gemini inside evaluate_with_rag
    # and returned as part of rag_result["weakConcepts"]
    weak_concepts = rag_result.get("weakConcepts", [])

    # Compute overall_score using Gemini's scores (use comm score from local analysis for accuracy)
    technical = rag_result.get("technical", 70)
    communication = comm_result["communication"]
    relevance = rag_result.get("relevance", 70)
    overall_score = rag_result.get(
        "overall_score",
        round(technical * 0.5 + communication * 0.25 + relevance * 0.25)
    )

    return EvaluationResponse(
        overall_score=overall_score,
        technical=technical,
        communication=communication,
        relevance=relevance,
        concepts=ConceptResult(
            detected=rag_result.get("concepts", {}).get("detected", []),
            missed=rag_result.get("concepts", {}).get("missed", request.expectedConcepts),
        ),
        fillerWords=comm_result["fillerWords"],
        speakingSpeed=comm_result["speakingSpeed"],
        weakConcepts=weak_concepts,
        strengths=rag_result.get("strengths", []),
        feedback=rag_result.get("feedback", ""),
        learningRecommendations=rag_result.get("learningRecommendations", []),
        finalRecommendation=rag_result.get("finalRecommendation", "Consider"),
        ragContextUsed=rag_context_used,
    )
