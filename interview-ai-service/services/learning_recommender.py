import os
import re
import json
import logging
import google.generativeai as genai
from services.retriever import retrieve_context

logger = logging.getLogger("learning_recommender")

API_KEY = os.getenv("GEMINI_API_KEY")
if API_KEY:
    genai.configure(api_key=API_KEY)


def generate_learning_plan(weak_concepts: list, topic: str) -> dict:
    """
    Phase 11 — Learning Recommendations.

    Generates a personalized, RAG-grounded learning plan for a candidate
    based on their detected weak concepts from the evaluation (Phase 10).

    Pipeline:
        Weak Concepts (from Phase 10)
            → Retrieve Related Documentation (top-2 chunks per concept)
            → Gemini (generates structured study plan grounded in docs)
            → Personalized Learning Plan

    Returns:
        {
            "plan": [
                {
                    "concept":       str,   # The weak concept name
                    "explanation":   str,   # Brief explanation from documentation
                    "resources":     list,  # Actionable study steps
                    "studyOrder":    int,   # Priority order (1 = highest priority)
                    "estimatedTime": str,   # Estimated study time (e.g., "2-3 hours")
                }
            ],
            "summary": str,    # Overall learning path summary
            "totalTime": str,  # Total estimated study time
        }
    """
    if not weak_concepts:
        return {"plan": [], "summary": "No weak concepts identified.", "totalTime": "0 hours"}

    if not API_KEY:
        logger.warning("GEMINI_API_KEY not set. Using mock learning plan.")
        return _mock_plan(weak_concepts, topic)

    # --- Phase 11: Retrieve RAG context for each weak concept ---
    combined_context = []
    for concept in weak_concepts:
        # Use a focused retrieval query combining topic + concept
        retrieval_query = f"{topic} {concept}"
        contexts = retrieve_context(query=retrieval_query, topic=topic, top_k=2)
        if contexts:
            combined_context.append(f"=== Documentation for: {concept} ===")
            combined_context.extend(contexts)

    if not combined_context:
        logger.warning(
            f"No documentation context retrieved for weak concepts {weak_concepts} "
            f"in topic '{topic}'. Learning plan will be less specific."
        )
        formatted_context = (
            "No specific documentation was found for these concepts. "
            "Provide general guidance based on best practices."
        )
    else:
        formatted_context = "\n".join(combined_context)

    prompt = f"""You are an expert technical tutor and career coach.
A candidate recently completed a technical interview on '{topic}' and struggled with these concepts:
{json.dumps(weak_concepts, indent=2)}

Here is the official technical documentation relevant to their weak areas:
{formatted_context}

Based ONLY on the provided documentation, create a structured, personalized learning plan.
Order concepts by priority (most critical gaps first).

Return your response in raw JSON format with EXACTLY this schema:
{{
  "plan": [
    {{
      "concept": "<string: the weak concept name>",
      "explanation": "<string: clear explanation of the concept from the documentation>",
      "resources": [
        "<string: specific actionable study step, e.g. 'Read the useEffect section in React docs'>",
        "<string: practice exercise, e.g. 'Build a counter with useEffect cleanup'>",
        "<string: additional reference>"
      ],
      "studyOrder": <int: priority order, 1 = most important to study first>,
      "estimatedTime": "<string: e.g. '1-2 hours' or '30 minutes'>"
    }}
  ],
  "summary": "<string: 2-3 sentence overall learning path summary for the candidate>",
  "totalTime": "<string: total estimated time to cover all concepts, e.g. '4-6 hours'>"
}}

Rules:
1. Explanation must come from the provided documentation, not general knowledge.
2. Resources must be specific and actionable, not vague.
3. studyOrder must be unique integers starting from 1.
4. Do not include markdown format tags like ```json. Return raw JSON only.
"""

    try:
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)
        text = response.text.strip()

        if text.startswith("```"):
            text = re.sub(r'^```(?:json)?\n?|```$', '', text, flags=re.MULTILINE).strip()

        result = json.loads(text)

        # Ensure required top-level fields exist
        result.setdefault("summary", f"Focus on improving your understanding of {', '.join(weak_concepts)}.")
        result.setdefault("totalTime", "Varies")

        # Ensure each plan item has all required fields
        for i, item in enumerate(result.get("plan", [])):
            item.setdefault("studyOrder", i + 1)
            item.setdefault("estimatedTime", "1-2 hours")
            item.setdefault("resources", [f"Review {topic} documentation on {item.get('concept', 'this topic')}"])

        return result

    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse Gemini learning plan JSON: {e}")
        return _mock_plan(weak_concepts, topic)
    except Exception as e:
        logger.error(f"Error generating learning plan: {e}")
        return _error_plan(weak_concepts, topic)


def _mock_plan(weak_concepts: list, topic: str) -> dict:
    """Mock plan when GEMINI_API_KEY is not configured."""
    return {
        "plan": [
            {
                "concept": concept,
                "explanation": f"Mock explanation for {concept} in {topic}.",
                "resources": [
                    f"Read the official {topic} documentation on {concept}.",
                    f"Practice building a small example using {concept}.",
                ],
                "studyOrder": i + 1,
                "estimatedTime": "1-2 hours",
            }
            for i, concept in enumerate(weak_concepts)
        ],
        "summary": (
            f"Focus on {', '.join(weak_concepts)} to strengthen your {topic} knowledge. "
            "Set GEMINI_API_KEY for a personalized RAG-grounded plan."
        ),
        "totalTime": f"{len(weak_concepts) * 1}-{len(weak_concepts) * 2} hours",
    }


def _error_plan(weak_concepts: list, topic: str) -> dict:
    """Error fallback plan."""
    return {
        "plan": [
            {
                "concept": concept,
                "explanation": "Failed to generate detailed explanation. Please try again.",
                "resources": [f"Review {topic} fundamentals for {concept}."],
                "studyOrder": i + 1,
                "estimatedTime": "1-2 hours",
            }
            for i, concept in enumerate(weak_concepts)
        ],
        "summary": f"Study {topic} focusing on: {', '.join(weak_concepts)}.",
        "totalTime": "Varies",
    }
