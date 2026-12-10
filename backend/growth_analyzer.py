
import sqlite3
from backend.database import DB_PATH


def analyze_repository_growth():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    # Get the latest two snapshots
    cursor.execute("""
        SELECT DISTINCT collected_at
        FROM repository_snapshots
        ORDER BY collected_at DESC
        LIMIT 2
    """)

    timestamps = cursor.fetchall()

    if len(timestamps) < 2:
        connection.close()
        return {
            "message": "At least two snapshots are required."
        }

    latest_time = timestamps[0][0]
    previous_time = timestamps[1][0]

    # Get latest snapshot data
    cursor.execute("""
        SELECT repository_name, stars, forks
        FROM repository_snapshots
        WHERE collected_at = ?
    """, (latest_time,))

    latest_data = cursor.fetchall()

    # Get previous snapshot data
    cursor.execute("""
        SELECT repository_name, stars, forks
        FROM repository_snapshots
        WHERE collected_at = ?
    """, (previous_time,))

    previous_data = cursor.fetchall()

    connection.close()

    previous_repos = {
        repo[0]: {"stars": repo[1], "forks": repo[2]}
        for repo in previous_data
    }

    growth_results = []

    for repo in latest_data:

        name, current_stars, current_forks = repo

        if name not in previous_repos:
            continue

        old_stars = previous_repos[name]["stars"]
        old_forks = previous_repos[name]["forks"]

        star_growth = current_stars - old_stars
        fork_growth = current_forks - old_forks

        growth_results.append({
            "repository": name,
            "star_growth": star_growth,
            "fork_growth": fork_growth
        })

    growth_results.sort(
        key=lambda item: item["star_growth"],
        reverse=True
    )

    return growth_results
 