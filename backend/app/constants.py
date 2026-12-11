"""Shared constants. Plain strings (not DB enums) so new roles/topics can be
added here later without changing the database schema."""

JOB_ROLES = [
    "Data Analyst",
    "Software Developer",
    "Frontend Developer",
    "Backend Developer",
    "Python Developer",
    "Java Developer",
    "Full Stack Developer",
    "QA Engineer",
    "Business Analyst",
]

DIFFICULTIES = ["Beginner", "Easy", "Medium", "Hard", "Expert"]

TOPICS = [
    "SQL",
    "Python",
    "JavaScript",
    "Java",
    "C/C++",
    "Data Structures and Algorithms",
    "DBMS",
    "Operating Systems",
    "Computer Networks",
    "Excel",
    "Statistics",
    "Power BI",
    "Data Visualization",
    "Software Testing",
]

QUESTION_COUNTS = [5, 10, 15, 20]

INTERVIEW_TYPES = ["Technical", "HR", "Behavioral", "Mixed"]

# Interview session lifecycle
SESSION_STATUSES = ["created", "in_progress", "completed", "abandoned"]

# Topic strength labels (thresholds are on the 0-10 score scale)
STRENGTH_STRONG_MIN = 7.5
STRENGTH_NEEDS_IMPROVEMENT_MIN = 5.0  # below this -> "Weak"
STRENGTH_LEVELS = ["Strong", "Needs Improvement", "Weak"]

# Answer evaluation rubric weights (used in Phase 8)
EVALUATION_WEIGHTS = {
    "correctness": 0.40,
    "relevance": 0.25,
    "completeness": 0.20,
    "clarity": 0.15,
}

RECOMMENDATION_STATUSES = ["active", "completed", "dismissed"]