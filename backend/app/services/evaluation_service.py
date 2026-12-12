
from app.constants import EVALUATION_WEIGHTS


def evaluate_answer(
    answer_text: str,
    reference_answer: str,
    expected_concepts: list,
):
    """
    Evaluate a candidate answer using a basic rule-based approach.

    Scores are calculated on a scale of 0 to 10.
    This is a fallback evaluator, not an actual AI evaluation.
    """

    candidate = answer_text.strip().lower()
    reference = reference_answer.strip().lower()

    concepts = [
        concept.strip()
        for concept in expected_concepts
        if concept and concept.strip()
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
                "Review the reference answer and relevant concepts.",
            ],
            "revision_topics": concepts,
            "evaluation_source": "fallback",
            "model_name": None,
        }

    # Check how many expected concepts appear in the answer.
    matched_concepts = [
        concept for concept in concepts
        if concept.lower() in candidate
    ]

    missing_concepts = [
        concept for concept in concepts
        if concept.lower() not in candidate
    ]

    concept_ratio = (
        len(matched_concepts) / len(concepts)
        if concepts else 0.0
    )

    # Basic reference-answer word overlap.
    reference_words = set(reference.split())
    candidate_words = set(candidate.split())

    meaningful_words = {
        word.strip(".,!?;:()[]{}")
        for word in reference_words
        if len(word.strip(".,!?;:()[]{}")) > 3
    }

    matched_words = meaningful_words.intersection(candidate_words)

    word_ratio = (
        len(matched_words) / len(meaningful_words)
        if meaningful_words else 0.0
    )

    # Rule-based scores.
    correctness = round(
        min(10.0, (concept_ratio * 7.0) + (word_ratio * 3.0)), 2
    )

    relevance = round(
        min(10.0, (concept_ratio * 8.0) + (word_ratio * 2.0)), 2
    )

    completeness = round(concept_ratio * 10.0, 2)

    word_count = len(candidate.split())

    if word_count < 5:
        clarity = 3.0
    elif word_count < 12:
        clarity = 6.0
    else:
        clarity = 8.0

    # Calculate weighted final score in backend.
    final_score = round(
        correctness * EVALUATION_WEIGHTS["correctness"]
        + relevance * EVALUATION_WEIGHTS["relevance"]
        + completeness * EVALUATION_WEIGHTS["completeness"]
        + clarity * EVALUATION_WEIGHTS["clarity"],
        2,
    )

    positive_aspects = []

    if matched_concepts:
        positive_aspects.append(
            "Correctly mentioned: " + ", ".join(matched_concepts)
        )

    if word_count >= 12:
        positive_aspects.append("Provided a reasonably detailed explanation.")

    suggestions = []

    if missing_concepts:
        suggestions.append(
            "Include these important concepts: "
            + ", ".join(missing_concepts)
        )

    if word_count < 12:
        suggestions.append(
            "Provide a more detailed explanation with an example."
        )

    if not suggestions:
        suggestions.append(
            "Continue practising to improve accuracy and clarity."
        )

    feedback = (
        f"Your answer received {final_score}/10. "
        f"You covered {len(matched_concepts)} out of "
        f"{len(concepts)} expected concepts. "
        "This is an automated rule-based evaluation."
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
