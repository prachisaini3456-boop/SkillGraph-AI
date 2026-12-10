
import sqlite3
from pydantic import BaseModel

from fastapi import (
    FastAPI,
    Query,
    UploadFile,
    File,
    HTTPException
)
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from backend.similarity_engine import recommend_similar_repositories
from backend.github_service import fetch_repositories, search_repositories
from backend.trend_analyzer import analyze_languages
from backend.database import (
    initialize_database,
    save_repository_snapshot,
    save_curated_repositories,
    save_learning_progress,
    get_learning_progress,
    reset_learning_progress,
    DB_PATH
)
from backend.growth_analyzer import analyze_repository_growth
from backend.technology_trend_analyzer import analyze_technology_trends
from backend.technology_ecosystem import (
    get_related_technologies,
    build_technology_graph
)
from backend.visualization import (
    generate_language_chart,
    generate_top_repositories_chart
)
from backend.learning_path_generator import generate_learning_path
from backend.resume_analyzer import extract_resume_text, extract_skills
from backend.skill_gap_analyzer import (
    analyze_skill_gap,
    JOB_ROLE_SKILLS
)
class LearningProgressRequest(BaseModel):
    job_role: str
    skill_name: str
    completed: bool
class PersonalizedRecommendationRequest(BaseModel):
    skills: dict
    job_role: str
    top_k: int = 10

# ==========================================
# 1. CREATE FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="SkillGraph AI",
    description="Intelligent Skill Evolution and Resume Gap Analyzer",
    version="1.0.0"
)


# ==========================================
# 2. ENABLE CORS
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# 3. DATABASE INITIALIZATION
# ==========================================

@app.on_event("startup")
def startup_event():
    initialize_database()


# ==========================================
# 4. HOME API
# ==========================================

@app.get("/")
def home():
    return {
        "message": "Welcome to SkillGraph AI!",
        "status": "Backend is running successfully"
    }


# ==========================================
# 5. HEALTH CHECK API
# ==========================================

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "project": "SkillGraph AI"
    }


# ==========================================
# 6. GITHUB REPOSITORIES API
# ==========================================

@app.get("/github/repositories")
def get_github_repositories():

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT repository_name, description, language,
                   stars, forks, url
            FROM repositories
            ORDER BY stars DESC
            LIMIT 500
        """)

        rows = cursor.fetchall()

        repositories = []

        for row in rows:
            repo = dict(row)

            repositories.append({
                "name": repo["repository_name"].split("/")[-1],
                "full_name": repo["repository_name"],
                "description": repo["description"],
                "language": repo["language"],
                "stars": repo["stars"],
                "forks": repo["forks"],
                "url": repo["url"]
            })

        return {
            "total": len(repositories),
            "repositories": repositories
        }

    finally:
        connection.close()


# ==========================================
# 7. GITHUB LANGUAGE TRENDS API
# ==========================================

@app.get("/github/language-trends")
def get_language_trends():

    repositories = fetch_repositories()

    trends = analyze_languages(repositories)

    return {
        "total_languages": len(trends),
        "language_trends": trends
    }


# ==========================================
# 8. COLLECT AND SAVE GITHUB REPOSITORIES
# ==========================================

@app.post("/github/collect-snapshot")
def collect_snapshot():

    repositories = fetch_repositories()

    snapshot_count = save_repository_snapshot(repositories)

    curated_count = save_curated_repositories(repositories)

    return {
        "message": "GitHub repositories collected successfully",
        "snapshot_records_saved": snapshot_count,
        "curated_repositories_saved": curated_count
    }


# ==========================================
# 9. REPOSITORY GROWTH API
# ==========================================

@app.get("/github/repository-growth")
def get_repository_growth():

    growth = analyze_repository_growth()

    return {
        "repository_growth": growth
    }


# ==========================================
# 10. TECHNOLOGY TRENDS API
# ==========================================

@app.get("/github/technology-trends")
def get_technology_trends():

    trends = analyze_technology_trends()

    return {
        "technology_trends": trends
    }


# ==========================================
# 11. TECHNOLOGY ECOSYSTEM API
# ==========================================

@app.get("/github/technology-ecosystem/{language}")
def get_technology_ecosystem(language: str):

    ecosystem = get_related_technologies(language)

    return ecosystem


# ==========================================
# 12. TECHNOLOGY GRAPH API
# ==========================================

@app.get("/github/technology-graph")
def get_technology_graph():

    graph = build_technology_graph()

    return graph


# ==========================================
# 13. LIVE GITHUB SEARCH API
# ==========================================

@app.get("/github/search")
def github_search(
    query: str = Query(..., min_length=2, max_length=200),
    per_page: int = Query(30, ge=1, le=100)
):

    repositories = search_repositories(
        query=query,
        per_page=per_page
    )

    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT repository_name
            FROM repositories
        """)

        curated_names = {
            row[0].lower()
            for row in cursor.fetchall()
        }

    finally:
        connection.close()

    already_in_collection = []
    new_repositories = []

    for repo in repositories:

        repository_name = repo["full_name"].lower()

        if repository_name in curated_names:
            repo["collection_status"] = "Already in Collection"
            already_in_collection.append(repo)

        else:
            repo["collection_status"] = "New Repository"
            new_repositories.append(repo)

    return {
        "query": query,
        "total": len(repositories),
        "already_in_collection_count": len(already_in_collection),
        "new_repository_count": len(new_repositories),
        "already_in_collection": already_in_collection,
        "new_repositories": new_repositories
    }


# ==========================================
# 14. AI REPOSITORY RECOMMENDATIONS API
# ==========================================

@app.get("/github/recommendations")
def get_repository_recommendations(
    query: str = Query(..., min_length=2, max_length=200),
    top_k: int = Query(10, ge=1, le=50)
):

    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT repository_name, description, language,
                   stars, forks, url
            FROM repositories
        """)

        rows = cursor.fetchall()

    finally:
        connection.close()

    repositories = []

    for row in rows:

        repositories.append({
            "full_name": row[0],
            "description": row[1],
            "language": row[2],
            "stars": row[3],
            "forks": row[4],
            "url": row[5]
        })

    recommendations = recommend_similar_repositories(
        query,
        repositories,
        top_k
    )

    return {
        "query": query,
        "total_recommendations": len(recommendations),
        "recommendations": recommendations
    }


# ==========================================
# 15. LANGUAGE DISTRIBUTION CHART API
# ==========================================

@app.get("/github/language-distribution-chart")
def language_distribution_chart():

    generate_language_chart()

    chart_path = DB_PATH.parent / "language_distribution.png"

    return FileResponse(
        path=chart_path,
        media_type="image/png",
        filename="language_distribution.png"
    )


# ==========================================
# 16. TOP REPOSITORIES CHART API
# ==========================================

@app.get("/github/top-repositories-chart")
def top_repositories_chart():

    generate_top_repositories_chart()

    chart_path = DB_PATH.parent / "top_repositories.png"

    return FileResponse(
        path=chart_path,
        media_type="image/png",
        filename="top_repositories.png"
    )


# ==========================================
# 17. RESUME ANALYZER API
# ==========================================

@app.post("/resume/analyze")
async def analyze_resume(file: UploadFile = File(...)):

    try:

        filename = file.filename or ""

        # Validate file extension
        if not filename.lower().endswith((".pdf", ".docx")):
            raise HTTPException(
                status_code=400,
                detail="Only PDF and DOCX files are supported."
            )

        # Read uploaded file
        file_bytes = await file.read()

        if not file_bytes:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty."
            )

        # Validate file size (5 MB)
        if len(file_bytes) > 5 * 1024 * 1024:
            raise HTTPException(
                status_code=400,
                detail="File size must be below 5 MB."
            )

        # Extract resume text
        resume_text = extract_resume_text(
            file_bytes,
            filename
        )

        # Extract technical skills
        skills = extract_skills(resume_text)

        return {
            "filename": filename,
            "message": "Resume analyzed successfully",
            "extracted_text": resume_text,
            "skills": skills,
            "total_skills": sum(
                len(skill_list)
                for skill_list in skills.values()
            )
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Resume analysis failed: " + str(error)
        )

    finally:
        await file.close()


# ==========================================
# 18. SKILL GAP AVAILABLE ROLES API
# ==========================================

@app.get("/skill-gap/roles")
def get_available_roles():

    return {
        "available_roles": list(JOB_ROLE_SKILLS.keys())
    }


# ==========================================
# 19. SKILL GAP ANALYSIS API
# ==========================================

@app.post("/skill-gap/analyze")
async def skill_gap_analysis(payload: dict):

    try:

        user_skills = payload.get("skills", {})
        job_role = payload.get("job_role", "")

        if not isinstance(user_skills, dict):
            raise HTTPException(
                status_code=400,
                detail="Skills must be provided as a dictionary."
            )

        if not job_role:
            raise HTTPException(
                status_code=400,
                detail="Please select a job role."
            )

        result = analyze_skill_gap(
            user_skills,
            job_role
        )

        return result

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
@app.post("/learning-path/generate")
async def create_learning_path(payload: dict):

    try:
        user_skills = payload.get("skills", {})
        job_role = payload.get("job_role", "")

        if not isinstance(user_skills, dict):
            raise HTTPException(
                status_code=400,
                detail="Skills must be provided as a dictionary."
            )

        if not job_role:
            raise HTTPException(
                status_code=400,
                detail="Please select a job role."
            )

        result = generate_learning_path(user_skills, job_role)

        return result

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
        # --------------------------------
# LEARNING PROGRESS APIs
# --------------------------------

# Save learning progress
@app.post("/learning-progress")
def save_progress(data: LearningProgressRequest):

    if not data.job_role.strip() or not data.skill_name.strip():
        raise HTTPException(
            status_code=400,
            detail="Job role and skill name are required."
        )

    return save_learning_progress(
        data.job_role,
        data.skill_name,
        data.completed
    )


# Get learning progress
@app.get("/learning-progress")
def fetch_learning_progress(job_role: str):

    if not job_role.strip():
        raise HTTPException(
            status_code=400,
            detail="Job role is required."
        )

    return {
        "job_role": job_role,
        "progress": get_learning_progress(job_role)
    }


# Reset learning progress
@app.delete("/learning-progress")
def clear_learning_progress(job_role: str):

    deleted = reset_learning_progress(job_role)

    return {
        "message": "Learning progress reset successfully.",
        "deleted_records": deleted
    }

# ==========================================
# PERSONALIZED AI RECOMMENDATIONS API
# ==========================================

@app.post("/github/personalized-recommendations")
def personalized_recommendations(
    data: PersonalizedRecommendationRequest
):

    try:
        # Validate input
        if not data.job_role.strip():
            raise HTTPException(
                status_code=400,
                detail="Please provide a job role."
            )

        if not isinstance(data.skills, dict):
            raise HTTPException(
                status_code=400,
                detail="Skills must be provided as a dictionary."
            )

        if data.top_k < 1 or data.top_k > 50:
            raise HTTPException(
                status_code=400,
                detail="top_k must be between 1 and 50."
            )

        # Analyze resume skills against the selected role
        gap_result = analyze_skill_gap(
            data.skills,
            data.job_role
        )

        missing_skills = gap_result["missing_skills"]

        # Build personalized search query
        if missing_skills:
            recommendation_query = (
                data.job_role + " "
                + " ".join(missing_skills)
            )
        else:
            recommendation_query = (
                data.job_role + " "
                + " ".join(gap_result["required_skills"])
            )

        # Fetch repositories from SQLite
        connection = sqlite3.connect(DB_PATH)

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT repository_name, description, language,
                       stars, forks, url
                FROM repositories
            """)

            rows = cursor.fetchall()

        finally:
            connection.close()

        repositories = []

        for row in rows:
            repositories.append({
                "full_name": row[0],
                "description": row[1],
                "language": row[2],
                "stars": row[3],
                "forks": row[4],
                "url": row[5]
            })

        # Generate semantic recommendations
        recommendations = recommend_similar_repositories(
            recommendation_query,
            repositories,
            data.top_k
        )

        return {
            "job_role": data.job_role,
            "match_percentage": gap_result["match_percentage"],
            "missing_skills": missing_skills,
            "recommendation_query": recommendation_query,
            "total_recommendations": len(recommendations),
            "recommendations": recommendations
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Personalized recommendations failed: " + str(error)
        )
