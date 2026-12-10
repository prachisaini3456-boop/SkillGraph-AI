
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def extract_keywords(text):
    """Extract meaningful words from text."""

    stop_words = {
        "the", "and", "for", "with", "from", "that",
        "this", "are", "was", "you", "your", "into",
        "using", "use", "about", "build", "building"
    }

    words = re.findall(r"[a-zA-Z0-9+#.]+", text.lower())

    return {
        word for word in words
        if len(word) > 1 and word not in stop_words
    }


def recommend_similar_repositories(
    query,
    repositories,
    top_k=10,
    min_score=0.35
):

    if not repositories or not query.strip():
        return []

    # Prepare repository text
    repository_texts = []

    for repo in repositories:

        name = repo.get("full_name") or repo.get("name") or ""
        description = repo.get("description") or ""
        language = repo.get("language") or ""

        text = (
            f"{name}. "
            f"{description}. "
            f"Programming language: {language}"
        )

        repository_texts.append(text)

    # Generate TF-IDF vectors
    try:
        vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            stop_words="english",
            sublinear_tf=True,
            token_pattern=r"(?u)\b\w[\w+#.]*\b"
        )

        all_texts = [query] + repository_texts
        embeddings = vectorizer.fit_transform(all_texts)

    except ValueError:
        return []

    query_embedding = embeddings[0:1]
    repository_embeddings = embeddings[1:]

    # Calculate similarity
    semantic_scores = cosine_similarity(
        query_embedding,
        repository_embeddings
    )[0]

    # Keyword matching
    query_keywords = extract_keywords(query)

    recommendations = []

    for repo, semantic_score, repo_text in zip(
        repositories,
        semantic_scores,
        repository_texts
    ):

        repo_keywords = extract_keywords(repo_text)

        if query_keywords:
            keyword_score = (
                len(query_keywords.intersection(repo_keywords))
                / len(query_keywords)
            )
        else:
            keyword_score = 0

        # Combine similarity and keyword scores
        final_score = (
            0.80 * float(semantic_score)
            + 0.20 * keyword_score
        )

        # Remove weak matches
        if final_score < min_score:
            continue

        result = repo.copy()

        result["similarity_score"] = round(
            final_score * 100, 2
        )

        result["semantic_score"] = round(
            float(semantic_score) * 100, 2
        )

        result["keyword_score"] = round(
            keyword_score * 100, 2
        )

        recommendations.append(result)

    # Highest relevance first
    recommendations.sort(
        key=lambda item: item["similarity_score"],
        reverse=True
    )

    return recommendations[:top_k]
