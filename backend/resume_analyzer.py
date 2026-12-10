
from io import BytesIO
from pathlib import Path
import re

from pypdf import PdfReader
from docx import Document


def extract_resume_text(file_bytes, filename):
    extension = Path(filename).suffix.lower()

    if extension == ".pdf":
        try:
            pdf = PdfReader(BytesIO(file_bytes), strict=False)
            text_parts = []

            for page in pdf.pages:
                text_parts.append(page.extract_text() or "")

            text = "\n".join(text_parts)

        except Exception as error:
            raise ValueError(f"Could not read PDF: {error}")

    elif extension == ".docx":
        try:
            doc = Document(BytesIO(file_bytes))
            text = "\n".join(
                paragraph.text for paragraph in doc.paragraphs
            )
        except Exception as error:
            raise ValueError(f"Could not read DOCX: {error}")

    else:
        raise ValueError("Only PDF and DOCX files are supported.")

    if not text.strip():
        raise ValueError("No readable text found in the resume.")

    return text


SKILL_DATABASE = {
    "Programming Languages": [
        "Python", "Java", "C", "C++", "JavaScript", "TypeScript"
    ],
    "Frontend": [
        "HTML", "CSS", "React", "Angular", "Vue", "Tailwind CSS"
    ],
    "Backend": [
        "Node.js", "Express", "FastAPI", "Django", "Flask", "Spring Boot"
    ],
    "Databases": [
        "MySQL", "PostgreSQL", "MongoDB", "SQLite", "Redis"
    ],
    "Cloud and DevOps": [
        "AWS", "Azure", "Docker", "Kubernetes", "Git", "GitHub"
    ],
    "AI and Data Science": [
        "Machine Learning", "Deep Learning", "TensorFlow",
        "PyTorch", "Pandas", "NumPy", "Scikit-learn"
    ]
}


def extract_skills(resume_text):
    extracted_skills = {}
    text = resume_text.lower()

    for category, skills in SKILL_DATABASE.items():
        matched_skills = []

        for skill in skills:
            pattern = (
                r"(?<!\w)"
                + re.escape(skill.lower())
                + r"(?!\w)"
            )

            if re.search(pattern, text):
                matched_skills.append(skill)

        if matched_skills:
            extracted_skills[category] = matched_skills

    return extracted_skills
