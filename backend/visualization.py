

import sqlite3
import pandas as pd

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt

from backend.database import DB_PATH

def generate_language_chart():

    # Connect to database
    connection = sqlite3.connect(DB_PATH)

    query = """
        SELECT language
        FROM repositories
        WHERE language IS NOT NULL
    """

    df = pd.read_sql_query(query, connection)

    connection.close()

    if df.empty:
        raise ValueError("No repository language data available")

    # Count top 10 languages
    language_counts = df["language"].value_counts().head(10)

    # Generate chart
    plt.figure(figsize=(12, 6))

    language_counts.plot(
        kind="bar",
        edgecolor="black"
    )

    plt.title("Top 10 Programming Languages")
    plt.xlabel("Programming Languages")
    plt.ylabel("Number of Repositories")

    plt.xticks(rotation=45)
    plt.tight_layout()

    # Save inside data folder
    chart_path = DB_PATH.parent / "language_distribution.png"

    plt.savefig(
        chart_path,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    return language_counts.to_dict()

def generate_top_repositories_chart():

    # Connect to database
    connection = sqlite3.connect(DB_PATH)

    # Fetch top 10 repositories by stars
    query = """
        SELECT repository_name, stars
        FROM repositories
        ORDER BY stars DESC
        LIMIT 10
    """

    df = pd.read_sql_query(query, connection)

    connection.close()

    if df.empty:
        raise ValueError("No repository data available")

    # Sort for horizontal chart
    df = df.sort_values(by="stars", ascending=True)

    # Create chart
    plt.figure(figsize=(12, 7))

    plt.barh(
        df["repository_name"],
        df["stars"],
        edgecolor="black"
    )

    plt.title("Top 10 GitHub Repositories by Stars")
    plt.xlabel("GitHub Stars")
    plt.ylabel("Repositories")

    plt.tight_layout()

    # Save chart
    chart_path = DB_PATH.parent / "top_repositories.png"

    plt.savefig(
        chart_path,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    return df.to_dict(orient="records")
