
import sqlite3
from backend.database import DB_PATH


def analyze_technology_trends():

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

    # Calculate total stars for each language
    def get_language_stars(timestamp):

        cursor.execute("""
            SELECT language, SUM(stars)
            FROM repository_snapshots
            WHERE collected_at = ?
            AND language IS NOT NULL
            GROUP BY language
        """, (timestamp,))

        return dict(cursor.fetchall())

    current_data = get_language_stars(latest_time)
    previous_data = get_language_stars(previous_time)

    connection.close()

    trends = []

    # Compare all languages from both snapshots
    all_languages = set(current_data) | set(previous_data)

    for language in all_languages:

        current_stars = current_data.get(language, 0)
        previous_stars = previous_data.get(language, 0)

        star_growth = current_stars - previous_stars

        if previous_stars > 0:
            growth_percentage = (
                star_growth / previous_stars
            ) * 100
        else:
            growth_percentage = None

        trends.append({
            "language": language,
            "previous_stars": previous_stars,
            "current_stars": current_stars,
            "star_growth": star_growth,
            "growth_percentage": (
                round(growth_percentage, 2)
                if growth_percentage is not None
                else None
            )
        })

    # Sort languages by star growth
    trends.sort(
        key=lambda item: item["star_growth"],
        reverse=True
    )

    return trends
