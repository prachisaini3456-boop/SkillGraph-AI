
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

# Database location
DB_PATH = Path(__file__).resolve().parent.parent / "data" / "github_history.db"


# Create database and tables
def initialize_database():

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    # Historical repository snapshots
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS repository_snapshots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            collected_at TEXT NOT NULL,
            repository_name TEXT NOT NULL,
            language TEXT,
            stars INTEGER,
            forks INTEGER
        )
    """)

    # Main curated repository collection
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS repositories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            repository_name TEXT UNIQUE NOT NULL,
            description TEXT,
            language TEXT,
            stars INTEGER,
            forks INTEGER,
            url TEXT
        )
    """)

    # Learning progress tracking
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS learning_progress (
            job_role TEXT NOT NULL,
            skill_name TEXT NOT NULL,
            completed INTEGER NOT NULL DEFAULT 0,
            updated_at TEXT NOT NULL,
            PRIMARY KEY (job_role, skill_name)
        )
    """)

    connection.commit()
    connection.close()


# Save GitHub repository data as historical snapshots
def save_repository_snapshot(repositories):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    collected_at = datetime.now(timezone.utc).isoformat()

    for repo in repositories:

        cursor.execute("""
            INSERT INTO repository_snapshots
            (collected_at, repository_name, language, stars, forks)
            VALUES (?, ?, ?, ?, ?)
        """, (
            collected_at,
            repo["full_name"],
            repo["language"],
            repo["stars"],
            repo["forks"]
        ))

    connection.commit()
    connection.close()

    return len(repositories)


# Save or update the curated repository collection
def save_curated_repositories(repositories):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    for repo in repositories:

        cursor.execute("""
            INSERT INTO repositories
            (repository_name, description, language, stars, forks, url)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(repository_name) DO UPDATE SET
                description = excluded.description,
                language = excluded.language,
                stars = excluded.stars,
                forks = excluded.forks,
                url = excluded.url
        """, (
            repo["full_name"],
            repo["description"],
            repo["language"],
            repo["stars"],
            repo["forks"],
            repo["url"]
        ))

    connection.commit()
    connection.close()

    return len(repositories)


# Save or update a skill's learning progress
def save_learning_progress(job_role, skill_name, completed):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    updated_at = datetime.now(timezone.utc).isoformat()

    cursor.execute("""
        INSERT INTO learning_progress
        (job_role, skill_name, completed, updated_at)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(job_role, skill_name) DO UPDATE SET
            completed = excluded.completed,
            updated_at = excluded.updated_at
    """, (
        job_role,
        skill_name,
        int(completed),
        updated_at
    ))

    connection.commit()
    connection.close()

    return {
        "job_role": job_role,
        "skill_name": skill_name,
        "completed": bool(completed)
    }


# Get saved progress for a job role
def get_learning_progress(job_role):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT skill_name, completed
        FROM learning_progress
        WHERE job_role = ?
    """, (job_role,))

    rows = cursor.fetchall()
    connection.close()

    return {
        row[0]: bool(row[1])
        for row in rows
    }


# Reset saved progress for a job role
def reset_learning_progress(job_role):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM learning_progress
        WHERE job_role = ?
    """, (job_role,))

    deleted_count = cursor.rowcount

    connection.commit()
    connection.close()

    return deleted_count
