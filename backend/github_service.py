
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

GITHUB_API = "https://api.github.com"


def create_github_session():

    session = requests.Session()

    retry_strategy = Retry(
        total=3,
        connect=3,
        read=2,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"]
    )

    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("https://", adapter)

    return session


def format_repository(repo):

    return {
        "name": repo["name"],
        "full_name": repo["full_name"],
        "description": repo["description"],
        "language": repo["language"],
        "stars": repo["stargazers_count"],
        "forks": repo["forks_count"],
        "url": repo["html_url"]
    }


# Fetch our main 500 repositories
def fetch_repositories():

    session = create_github_session()

    repositories = []

    for page in range(1, 6):

        params = {
            "q": "stars:>1000",
            "sort": "stars",
            "order": "desc",
            "per_page": 100,
            "page": page
        }

        response = session.get(
            f"{GITHUB_API}/search/repositories",
            params=params,
            headers={"Accept": "application/vnd.github+json",
                     "User-Agent": "SkillGraph-AI"},
            timeout=20
        )

        response.raise_for_status()

        data = response.json()

        for repo in data["items"]:
            repositories.append(format_repository(repo))

    session.close()

    return repositories


# Search for repositories beyond our main dataset
def search_repositories(query, per_page=30):

    session = create_github_session()

    params = {
        "q": query,
        "sort": "stars",
        "order": "desc",
        "per_page": min(per_page, 100)
    }

    response = session.get(
        f"{GITHUB_API}/search/repositories",
        params=params,
        headers={"Accept": "application/vnd.github+json",
                 "User-Agent": "SkillGraph-AI"},
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    repositories = [
        format_repository(repo)
        for repo in data["items"]
    ]

    session.close()

    return repositories
