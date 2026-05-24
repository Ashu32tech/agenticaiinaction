
from github import Github

GITHUB_TOKEN = "ghp_nnnnnnnnnnnnnnnnnnnnnnnnnnnnn"

github_client = Github(GITHUB_TOKEN)

def search_github_java_examples(query):

    repositories = github_client.search_repositories(
        query=f"{query} language:java"
    )

    results = []

    for repo in repositories[:5]:

        results.append({
            "name": repo.full_name,
            "url": repo.html_url
        })

    return results
