
JOB_ROLE_SKILLS = {
    "Python Developer": [
        "Python", "FastAPI", "Django", "Flask",
        "SQL", "PostgreSQL", "Git", "Docker"
    ],

    "Frontend Developer": [
        "HTML", "CSS", "JavaScript", "TypeScript",
        "React", "Angular", "Vue", "Git"
    ],

    "Backend Developer": [
        "Python", "Java", "Node.js", "Express",
        "FastAPI", "Django", "SQL", "PostgreSQL",
        "MongoDB", "Docker", "Git"
    ],

    "Full Stack Developer": [
        "HTML", "CSS", "JavaScript", "React",
        "Node.js", "Express", "MongoDB", "SQL",
        "Git", "Docker"
    ],

    "AI/ML Engineer": [
        "Python", "Machine Learning", "Deep Learning",
        "TensorFlow", "PyTorch", "Pandas", "NumPy",
        "Scikit-learn", "SQL"
    ],

    "Data Analyst": [
        "Python", "SQL", "Pandas", "NumPy",
        "Excel", "Power BI", "Tableau"
    ]
}


def normalize_user_skills(user_skills):
    """
    Supports both categorized skills and flat skill dictionaries.
    """

    existing_skills = []

    if isinstance(user_skills, list):
        for skill in user_skills:
            if isinstance(skill, str):
                existing_skills.append(skill)

    elif isinstance(user_skills, dict):

        for key, value in user_skills.items():

            # Format: {"Python": 1, "Java": 1, "SQL": 0}
            if isinstance(value, (int, float, bool)):
                if value:
                    existing_skills.append(key)

            # Format: {"Programming": ["Python", "Java"]}
            elif isinstance(value, list):
                for skill in value:
                    if isinstance(skill, str):
                        existing_skills.append(skill)

            # Format: {"Programming": "Python"}
            elif isinstance(value, str):
                existing_skills.append(value)

            # Support nested dictionaries
            elif isinstance(value, dict):
                existing_skills.extend(
                    normalize_user_skills(value)
                )

    elif isinstance(user_skills, str):
        existing_skills.append(user_skills)

    return existing_skills


def analyze_skill_gap(user_skills, job_role):

    if job_role not in JOB_ROLE_SKILLS:
        raise ValueError("Unsupported job role.")

    existing_skills = normalize_user_skills(user_skills)

    existing_skill_map = {
        skill.strip().lower(): skill
        for skill in existing_skills
        if skill.strip()
    }

    required_skills = JOB_ROLE_SKILLS[job_role]

    matched_skills = []
    missing_skills = []

    for skill in required_skills:

        if skill.lower() in existing_skill_map:
            matched_skills.append(skill)
        else:
            missing_skills.append(skill)

    total_required = len(required_skills)
    total_matched = len(matched_skills)

    match_percentage = round(
        (total_matched / total_required) * 100, 2
    ) if total_required else 0

    return {
        "job_role": job_role,
        "required_skills": required_skills,
        "existing_skills": matched_skills,
        "missing_skills": missing_skills,
        "total_required": total_required,
        "total_matched": total_matched,
        "total_missing": len(missing_skills),
        "match_percentage": match_percentage
    }
