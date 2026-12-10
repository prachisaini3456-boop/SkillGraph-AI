
def analyze_languages(repositories):

    language_stats = {}

    for repo in repositories:

        language = repo.get("language")

        # Ignore repositories without a programming language
        if language is None:
            continue

        if language not in language_stats:
            language_stats[language] = {
                "repository_count": 0,
                "total_stars": 0
            }

        language_stats[language]["repository_count"] += 1

        language_stats[language]["total_stars"] += repo.get("stars", 0)

    results = []

    for language, stats in language_stats.items():

        count = stats["repository_count"]
        total_stars = stats["total_stars"]

        average_stars = round(total_stars / count, 2)

        results.append({
            "language": language,
            "repository_count": count,
            "total_stars": total_stars,
            "average_stars": average_stars
        })

    # Sort languages by total stars
    results.sort(
        key=lambda item: item["total_stars"],
        reverse=True
    )

    return results
