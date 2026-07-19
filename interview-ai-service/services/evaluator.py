import os
import re
import json
import google.generativeai as genai
import logging

logger = logging.getLogger("evaluator")

# Initialize Gemini
API_KEY = os.getenv("GEMINI_API_KEY")
if API_KEY:
    genai.configure(api_key=API_KEY)
else:
    logger.warning(
        "GEMINI_API_KEY environment variable is not set. "
        "Gemini evaluator will fallback to offline mock scores."
    )

# Phase 8 rule: Gemini must NEVER evaluate without retrieved context
_NO_CONTEXT_WARNING = (
    "WARNING: No documentation context was retrieved from the RAG system. "
    "Evaluation quality may be reduced."
)


def evaluate_with_rag(question: str, answer: str, context: list, expected_concepts: list) -> dict:
    """
    Phase 8 — Candidate Evaluation Pipeline.
    Phase 9 — AI Feedback Generation.

    Evaluates a candidate's answer using Gemini grounded in RAG-retrieved documentation.

    Pipeline:
        Question + Candidate Answer → Embedding → Retrieve Context → Gemini → Evaluation

    Phase 8 rule: Gemini NEVER evaluates without retrieved context.
    If context is empty, a warning is prepended so Gemini acknowledges the limitation.

    Phase 9 structured output includes:
        - overall_score         (0-100)
        - technical             (Technical Accuracy, 0-100)
        - communication         (Clarity & Structure, 0-100)
        - relevance             (Answer Relevance, 0-100)
        - concepts.detected     (Concept Understanding — correctly explained)
        - concepts.missed       (Missing Concepts)
        - weakConcepts          (Sub-concepts explained poorly)
        - strengths             (What candidate did well)
        - feedback              (Improvement Suggestions)
        - learningRecommendations (Suggested Learning Resources)
        - finalRecommendation   (Final Recommendation: Hire / Consider / Reject)
    """
    if not API_KEY:
        return _mock_response(expected_concepts)

    # Phase 8 enforcement: never pass empty context silently
    if not context:
        logger.warning(
            "evaluate_with_rag called with EMPTY context. "
            "RAG retrieval returned nothing. Prompting Gemini with a warning."
        )
        formatted_context = _NO_CONTEXT_WARNING
    else:
        formatted_context = "\n---\n".join(context)

    prompt = f"""You are an expert technical interviewer evaluating a candidate's response.
Your evaluation MUST be strictly grounded in the official technical documentation provided below.
Do NOT use outside knowledge or hallucinate information that is not present in the documentation.

===== INTERVIEW QUESTION =====
{question}

===== CANDIDATE'S ANSWER =====
{answer}

===== OFFICIAL TECHNICAL DOCUMENTATION (RAG Context) =====
{formatted_context}

===== EXPECTED CONCEPTS TO COVER =====
{expected_concepts}

===== EVALUATION INSTRUCTIONS =====
1. Evaluate ONLY based on the documentation above.
2. Identify which Expected Concepts the candidate correctly explained (detected) and which they missed.
3. Identify specific weak sub-concepts (e.g., "cleanup function", "dependency array").
4. List concrete strengths demonstrated in the answer.
5. Compute an overall_score as the weighted average: technical(50%) + communication(25%) + relevance(25%).
6. Give a finalRecommendation of exactly one of: "Strong Hire", "Hire", "Consider", "Reject".

Return your response in raw JSON format with EXACTLY this schema (no markdown, no extra fields):
{{
  "overall_score": <int: weighted average score 0-100>,
  "technical": <int: technical accuracy score 0-100 based on documentation>,
  "communication": <int: clarity and structure score 0-100>,
  "relevance": <int: how directly the answer addresses the question, 0-100>,
  "concepts": {{
    "detected": [<strings: concepts from Expected list that were correctly explained>],
    "missed": [<strings: concepts from Expected list that were NOT addressed>]
  }},
  "weakConcepts": [<strings: specific sub-concepts explained poorly or omitted, e.g. "cleanup function">],
  "strengths": [<strings: specific things the candidate did well>],
  "feedback": "<string: structured paragraph with strengths, gaps, and improvement suggestions>",
  "learningRecommendations": [<strings: specific topics or documentation sections to study>],
  "finalRecommendation": "<string: exactly one of: Strong Hire | Hire | Consider | Reject>"
}}

Do not include any markdown format tags like ```json or ``` in the response. Return raw JSON only.
"""

    try:
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)
        text = response.text.strip()

        # Strip any markdown code fence that Gemini occasionally adds
        if text.startswith("```"):
            text = re.sub(r'^```(?:json)?\n?|```$', '', text, flags=re.MULTILINE).strip()

        result = json.loads(text)

        # Compute overall_score server-side as a safety net if Gemini omits it
        if "overall_score" not in result:
            tech = result.get("technical", 0)
            comm = result.get("communication", 0)
            rel = result.get("relevance", 0)
            result["overall_score"] = round(tech * 0.5 + comm * 0.25 + rel * 0.25)

        # Ensure all required Phase 9 fields are present
        result.setdefault("strengths", [])
        result.setdefault("finalRecommendation", _infer_recommendation(result.get("overall_score", 0)))
        result.setdefault("weakConcepts", [])
        result.setdefault("learningRecommendations", [])

        return result

    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse Gemini JSON response: {e}\nRaw response: {text[:300]}")
        return _error_response(expected_concepts, str(e))
    except Exception as e:
        logger.error(f"Error calling Gemini API: {e}")
        return _error_response(expected_concepts, str(e))


def _infer_recommendation(overall_score: int) -> str:
    """Infer finalRecommendation from overall_score as a safety fallback."""
    if overall_score >= 85:
        return "Strong Hire"
    elif overall_score >= 70:
        return "Hire"
    elif overall_score >= 50:
        return "Consider"
    else:
        return "Reject"


def _mock_response(expected_concepts: list) -> dict:
    """Fallback mock response when GEMINI_API_KEY is not set."""
    return {
        "overall_score": 72,
        "technical": 75,
        "communication": 80,
        "relevance": 70,
        "concepts": {
            "detected": expected_concepts[:2] if expected_concepts else [],
            "missed": expected_concepts[2:] if expected_concepts else [],
        },
        "weakConcepts": ["Performance Optimization"],
        "strengths": ["Clear communication", "Basic concept awareness"],
        "feedback": (
            "Gemini API key is not configured. "
            "Running with mock fallback evaluation. "
            "Set GEMINI_API_KEY for real grounded evaluation."
        ),
        "learningRecommendations": [
            "Study official documentation for hooks and state.",
            "Review useEffect cleanup patterns.",
        ],
        "finalRecommendation": "Consider",
    }


def _error_response(expected_concepts: list, error_msg: str) -> dict:
    """Error fallback response when Gemini call or JSON parsing fails."""
    return {
        "overall_score": 60,
        "technical": 60,
        "communication": 70,
        "relevance": 65,
        "concepts": {
            "detected": [],
            "missed": expected_concepts,
        },
        "weakConcepts": ["General Concept Understanding"],
        "strengths": [],
        "feedback": f"AI evaluation encountered an error: {error_msg}. Please try again.",
        "learningRecommendations": ["Review foundational topics in the official documentation."],
        "finalRecommendation": "Consider",
    }
