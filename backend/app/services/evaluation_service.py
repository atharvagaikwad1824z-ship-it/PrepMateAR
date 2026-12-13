
import re
from app.constants import EVALUATION_WEIGHTS


def normalize_text(text: str) -> list[str]:
    """Normalize text into comparable words."""
    words = re.findall(r"[a-z0-9]+", text.lower())

    normalized = []
    for word in words:
        # Handle common plural forms.
        if len(word) > 4 and word.endswith("ies"):
            word = word[:-3] + "y"
        elif len(word) > 4 and word.endswith("s") and not word.endswith("ss"):
            word = word[:-1]

        normalized.append(word)

    return normalized


def evaluate_answer(
    answer_text: str,
    reference_answer: str,
    expected_concepts: list,
):
    candidate = answer_text.strip()
    reference = reference_answer.strip()

    concepts = [
        str(concept).strip()
        for concept in (expected_concepts or [])
        if concept and str(concept).strip()
    ]

    if not candidate:
        return {
            "correctness_score": 0.0,
            "relevance_score": 0.0,
            "completeness_score": 0.0,
            "clarity_score": 0.0,
            "final_score": 0.0,
            "positive_aspects": [],
            "missing_concepts": concepts,
            "incorrect_concepts": [],
            "detailed_feedback": "No answer was provided.",
            "suggested_improvements": [
                "Attempt the question before submitting.",
                "Review the relevant concepts and reference answer.",
            ],
            "revision_topics": concepts,
            "evaluation_source": "fallback",
            "model_name": None,
        }

    candidate_words = normalize_text(candidate)
    reference_words = normalize_text(reference)

    candidate_set = set(candidate_words)
    reference_set = set(reference_words)

    # Match concepts using normalized words and phrases.
    matched_concepts = []
    missing_concepts = []

    for concept in concepts:
        concept_words = normalize_text(concept)

        if concept_words and all(
            word in candidate_set for word in concept_words
        ):
            matched_concepts.append(concept)
        else:
            missing_concepts.append(concept)

    concept_ratio = (
        len(matched_concepts) / len(concepts)
        if concepts else 0.0
    )

    # Compare meaningful reference words.
    meaningful_reference = {
        word for word in reference_set if len(word) > 3
    }

    matched_reference = meaningful_reference.intersection(candidate_set)

    word_ratio = (
        len(matched_reference) / len(meaningful_reference)
        if meaningful_reference else 0.0
    )

    # Calculate scores.
    correctness = round(
        min(10.0, concept_ratio * 7 + word_ratio * 3), 2
    )

    relevance = round(
        min(10.0, concept_ratio * 8 + word_ratio * 2), 2
    )

    completeness = round(
        concept_ratio * 10, 2
    )

    word_count = len(candidate_words)

    if word_count < 5:
        clarity = 3.0
    elif word_count < 12:
        clarity = 6.0
    else:
        clarity = 8.0

    weights = EVALUATION_WEIGHTS

    final_score = round(
        correctness * weights["correctness"]
        + relevance * weights["relevance"]
        + completeness * weights["completeness"]
        + clarity * weights["clarity"],
        2,
    )

    positive_aspects = []

    if matched_concepts:
        positive_aspects.append(
            "Covered concepts: " + ", ".join(matched_concepts)
        )

    if word_count >= 12:
        positive_aspects.append(
            "Provided a detailed response."
        )

    suggestions = []

    if missing_concepts:
        suggestions.append(
            "Explain these missing concepts: "
            + ", ".join(missing_concepts)
        )

    if word_count < 12:
        suggestions.append(
            "Provide more explanation and include a practical example."
        )

    if not suggestions:
        suggestions.append(
            "Continue practising to improve answer quality."
        )

    feedback = (
        f"Your answer received {final_score}/10. "
        f"You covered {len(matched_concepts)} out of "
        f"{len(concepts)} expected concepts. "
        "This is an automated rule-based evaluation, "
        "not a semantic AI assessment."
    )

    return {
        "correctness_score": correctness,
        "relevance_score": relevance,
        "completeness_score": completeness,
        "clarity_score": clarity,
        "final_score": final_score,
        "positive_aspects": positive_aspects,
        "missing_concepts": missing_concepts,
        "incorrect_concepts": [],
        "detailed_feedback": feedback,
        "suggested_improvements": suggestions,
        "revision_topics": missing_concepts,
        "evaluation_source": "fallback",
        "model_name": None,
    }
