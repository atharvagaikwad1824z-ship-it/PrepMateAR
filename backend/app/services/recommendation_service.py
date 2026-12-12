
from app.models import Recommendation, TopicPerformance


def generate_recommendations(
    db,
    user_id: int,
    session_id: int | None = None,
):
    """Generate recommendations while preventing duplicate active records."""

    performances = (
        db.query(TopicPerformance)
        .filter(TopicPerformance.user_id == user_id)
        .all()
    )

    generated = []

    for performance in performances:

        if performance.strength_level == "Weak":
            title = f"Revise {performance.subtopic} Fundamentals"
            description = (
                f"Your average score in {performance.topic} - "
                f"{performance.subtopic} is "
                f"{performance.average_score}/10. "
                "Revise the basic concepts and practise fundamental questions."
            )
            difficulty = "Beginner"
            priority = 1

        elif performance.strength_level == "Needs Improvement":
            title = f"Improve Your {performance.subtopic} Skills"
            description = (
                f"Your average score in {performance.topic} - "
                f"{performance.subtopic} is "
                f"{performance.average_score}/10. "
                "Practise more questions and focus on the concepts "
                "you missed in previous answers."
            )
            difficulty = "Medium"
            priority = 2

        else:
            title = f"Master {performance.subtopic}"
            description = (
                f"You are performing well in {performance.topic} - "
                f"{performance.subtopic}, with an average score of "
                f"{performance.average_score}/10. "
                "Challenge yourself with advanced questions."
            )
            difficulty = "Hard"
            priority = 3

        existing_records = (
            db.query(Recommendation)
            .filter(
                Recommendation.user_id == user_id,
                Recommendation.topic == performance.topic,
                Recommendation.subtopic == performance.subtopic,
                Recommendation.status == "active",
            )
            .order_by(Recommendation.id.desc())
            .all()
        )

        if existing_records:
            # Keep the newest active recommendation.
            recommendation = existing_records[0]

            # Preserve older records but deactivate duplicate active ones.
            for duplicate in existing_records[1:]:
                duplicate.status = "dismissed"

            recommendation.title = title
            recommendation.description = description
            recommendation.recommended_difficulty = difficulty
            recommendation.priority = priority

            if session_id is not None:
                recommendation.session_id = session_id

        else:
            recommendation = Recommendation(
                user_id=user_id,
                session_id=session_id,
                topic=performance.topic,
                subtopic=performance.subtopic,
                title=title,
                description=description,
                recommended_difficulty=difficulty,
                priority=priority,
                status="active",
            )

            db.add(recommendation)

        generated.append(recommendation)

    return generated
