
"""
Question generation service for PrepMate.

Provides structured mock interview questions.
Uses a local question bank as the initial fallback.
"""


def generate_questions(
    job_role: str,
    topic: str,
    difficulty: str,
    num_questions: int,
    interview_type: str,
):
    """Generate interview questions for the requested configuration."""

    question_bank = {
        "SQL": [
            {
                "question": "What is the difference between WHERE and HAVING?",
                "subtopic": "SQL Filtering",
                "concepts": ["WHERE", "HAVING", "GROUP BY", "Filtering"],
                "answer": (
                    "WHERE filters rows before grouping, whereas HAVING "
                    "filters grouped results after GROUP BY."
                ),
            },
            {
                "question": "Explain the different types of SQL JOINs.",
                "subtopic": "SQL Joins",
                "concepts": ["INNER JOIN", "LEFT JOIN", "RIGHT JOIN", "FULL JOIN"],
                "answer": (
                    "INNER JOIN returns matching rows, LEFT JOIN returns "
                    "all left rows and matching right rows, RIGHT JOIN "
                    "does the reverse, and FULL JOIN returns all rows "
                    "from both tables."
                ),
            },
            {
                "question": "What is the difference between DELETE, TRUNCATE and DROP?",
                "subtopic": "SQL Commands",
                "concepts": ["DELETE", "TRUNCATE", "DROP", "DDL", "DML"],
                "answer": (
                    "DELETE removes selected rows, TRUNCATE removes all "
                    "rows while retaining the table, and DROP removes "
                    "the table itself."
                ),
            },
            {
                "question": "What is a primary key and a foreign key?",
                "subtopic": "Database Keys",
                "concepts": ["Primary Key", "Foreign Key", "Referential Integrity"],
                "answer": (
                    "A primary key uniquely identifies a row. A foreign "
                    "key references a key in another table and maintains "
                    "referential integrity."
                ),
            },
            {
                "question": "What is database normalization?",
                "subtopic": "Normalization",
                "concepts": ["1NF", "2NF", "3NF", "Redundancy"],
                "answer": (
                    "Normalization organizes tables to reduce redundancy "
                    "and improve data integrity. Common normal forms are "
                    "1NF, 2NF and 3NF."
                ),
            },
        ]
    }

    selected_questions = question_bank.get(topic, [])

    if not selected_questions:
        selected_questions = [
            {
                "question": f"Explain the fundamental concepts of {topic}.",
                "subtopic": topic,
                "concepts": [topic, "Fundamentals"],
                "answer": f"A clear explanation of the fundamental concepts of {topic}.",
            },
            {
                "question": f"What are the practical applications of {topic} in a {job_role} role?",
                "subtopic": topic,
                "concepts": [topic, job_role, "Practical Applications"],
                "answer": f"An explanation of how {topic} is applied in {job_role} work.",
            },
        ]

    generated = []

    for index in range(num_questions):
        question = selected_questions[index % len(selected_questions)]

        generated.append({
            "order_index": index + 1,
            "question_text": question["question"],
            "job_role": job_role,
            "topic": topic,
            "subtopic": question["subtopic"],
            "difficulty": difficulty,
            "question_type": interview_type,
            "expected_concepts": question["concepts"],
            "reference_answer": question["answer"],
            "source": "question_bank",
        })

    return generated
