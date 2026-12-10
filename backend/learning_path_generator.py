
from backend.skill_gap_analyzer import analyze_skill_gap


SKILL_LEARNING_DETAILS = {
    "Python": {
        "duration": "2 weeks",
        "level": "Beginner",
        "prerequisites": []
    },
    "HTML": {
        "duration": "1 week",
        "level": "Beginner",
        "prerequisites": []
    },
    "CSS": {
        "duration": "1 week",
        "level": "Beginner",
        "prerequisites": ["HTML"]
    },
    "JavaScript": {
        "duration": "3 weeks",
        "level": "Intermediate",
        "prerequisites": ["HTML", "CSS"]
    },
    "TypeScript": {
        "duration": "2 weeks",
        "level": "Intermediate",
        "prerequisites": ["JavaScript"]
    },
    "React": {
        "duration": "3 weeks",
        "level": "Intermediate",
        "prerequisites": ["JavaScript", "HTML", "CSS"]
    },
    "Node.js": {
        "duration": "2 weeks",
        "level": "Intermediate",
        "prerequisites": ["JavaScript"]
    },
    "Express": {
        "duration": "1 week",
        "level": "Intermediate",
        "prerequisites": ["Node.js"]
    },
    "SQL": {
        "duration": "2 weeks",
        "level": "Beginner",
        "prerequisites": []
    },
    "PostgreSQL": {
        "duration": "2 weeks",
        "level": "Intermediate",
        "prerequisites": ["SQL"]
    },
    "MongoDB": {
        "duration": "2 weeks",
        "level": "Intermediate",
        "prerequisites": []
    },
    "Git": {
        "duration": "1 week",
        "level": "Beginner",
        "prerequisites": []
    },
    "Docker": {
        "duration": "2 weeks",
        "level": "Intermediate",
        "prerequisites": ["Git"]
    },
    "FastAPI": {
        "duration": "2 weeks",
        "level": "Intermediate",
        "prerequisites": ["Python"]
    },
    "Django": {
        "duration": "3 weeks",
        "level": "Intermediate",
        "prerequisites": ["Python"]
    },
    "Flask": {
        "duration": "2 weeks",
        "level": "Intermediate",
        "prerequisites": ["Python"]
    },
    "Angular": {
        "duration": "3 weeks",
        "level": "Advanced",
        "prerequisites": ["JavaScript", "TypeScript"]
    },
    "Vue": {
        "duration": "2 weeks",
        "level": "Intermediate",
        "prerequisites": ["JavaScript"]
    },
    "Java": {
        "duration": "3 weeks",
        "level": "Beginner",
        "prerequisites": []
    },
    "Machine Learning": {
        "duration": "4 weeks",
        "level": "Intermediate",
        "prerequisites": ["Python", "NumPy", "Pandas"]
    },
    "Deep Learning": {
        "duration": "4 weeks",
        "level": "Advanced",
        "prerequisites": ["Machine Learning"]
    },
    "TensorFlow": {
        "duration": "3 weeks",
        "level": "Advanced",
        "prerequisites": ["Python", "Machine Learning"]
    },
    "PyTorch": {
        "duration": "3 weeks",
        "level": "Advanced",
        "prerequisites": ["Python", "Machine Learning"]
    },
    "Pandas": {
        "duration": "2 weeks",
        "level": "Beginner",
        "prerequisites": ["Python"]
    },
    "NumPy": {
        "duration": "2 weeks",
        "level": "Beginner",
        "prerequisites": ["Python"]
    },
    "Scikit-learn": {
        "duration": "2 weeks",
        "level": "Intermediate",
        "prerequisites": ["Python", "NumPy", "Pandas", "Machine Learning"]
    },
    "Excel": {
        "duration": "2 weeks",
        "level": "Beginner",
        "prerequisites": []
    },
    "Power BI": {
        "duration": "2 weeks",
        "level": "Intermediate",
        "prerequisites": ["Excel"]
    },
    "Tableau": {
        "duration": "2 weeks",
        "level": "Intermediate",
        "prerequisites": ["Excel"]
    }
}


def sort_by_prerequisites(missing_skills, existing_skills):
    """
    Arrange missing skills so prerequisites appear first.
    Skills already known by the user are not repeated.
    """

    ordered = []
    visited = set()
    visiting = set()

    missing_set = set(missing_skills)
    existing_set = {skill.lower() for skill in existing_skills}

    def visit(skill):
        if skill in visited:
            return

        if skill in visiting:
            return

        visiting.add(skill)

        details = SKILL_LEARNING_DETAILS.get(skill, {})
        prerequisites = details.get("prerequisites", [])

        for prerequisite in prerequisites:
            if (
                prerequisite in missing_set
                and prerequisite.lower() not in existing_set
            ):
                visit(prerequisite)

        visiting.remove(skill)
        visited.add(skill)
        ordered.append(skill)

    for skill in missing_skills:
        visit(skill)

    return ordered


def generate_learning_path(user_skills, job_role):

    gap_result = analyze_skill_gap(user_skills, job_role)

    missing_skills = gap_result["missing_skills"]

    existing_skills = [
        skill
        for category_skills in user_skills.values()
        for skill in category_skills
    ]

    # Sort skills according to prerequisites
    ordered_skills = sort_by_prerequisites(
        missing_skills,
        existing_skills
    )

    learning_path = []

    for skill in ordered_skills:

        details = SKILL_LEARNING_DETAILS.get(
            skill,
            {
                "duration": "2 weeks",
                "level": "Intermediate",
                "prerequisites": []
            }
        )

        learning_path.append({
            "skill": skill,
            "duration": details["duration"],
            "level": details["level"],
            "prerequisites": details["prerequisites"],
            "status": "Not Started"
        })

    return {
        "job_role": job_role,
        "match_percentage": gap_result["match_percentage"],
        "total_missing_skills": len(learning_path),
        "learning_path": learning_path
    }
