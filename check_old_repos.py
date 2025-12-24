#!/usr/bin/env python3
"""
Script to identify GitHub repositories that haven't been updated in over 2.5 years
"""
import json
import os
import subprocess
from datetime import datetime, timedelta
from typing import List, Dict

def get_repos_using_git() -> List[Dict]:
    """Get repositories using git config to find GitHub username"""
    try:
        # Try to get username from git config
        result = subprocess.run(
            ["git", "config", "user.name"],
            capture_output=True,
            text=True,
            check=True
        )
        username = result.stdout.strip()

        # Get email as fallback
        email_result = subprocess.run(
            ["git", "config", "user.email"],
            capture_output=True,
            text=True,
            check=True
        )
        email = email_result.stdout.strip()

        # Try to extract username from remote URL
        remote_result = subprocess.run(
            ["git", "remote", "get-url", "origin"],
            capture_output=True,
            text=True,
            check=True
        )
        remote_url = remote_result.stdout.strip()

        # Extract username from GitHub URL
        if "github.com" in remote_url:
            if ":" in remote_url:  # SSH format
                username = remote_url.split(":")[1].split("/")[0]
            elif "/" in remote_url:  # HTTPS format
                parts = remote_url.split("/")
                username = parts[-2] if len(parts) >= 2 else username

        print(f"Detected GitHub username: {username}")
        print(f"Git email: {email}\n")

        return username
    except Exception as e:
        print(f"Could not determine username from git: {e}")
        return None

def fetch_repos(username: str) -> List[Dict]:
    """Fetch repositories from GitHub API"""
    import urllib.request
    import urllib.error

    repos = []
    page = 1
    per_page = 100

    # Check for GitHub token in environment
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")

    print(f"Fetching repositories for user: {username}")
    if token:
        print("Using authenticated API (higher rate limit)")
    else:
        print("Using unauthenticated API (rate limit: 60 requests/hour)")

    while True:
        url = f"https://api.github.com/users/{username}/repos?page={page}&per_page={per_page}&type=all"

        req = urllib.request.Request(url)
        req.add_header("Accept", "application/vnd.github.v3+json")
        if token:
            req.add_header("Authorization", f"token {token}")

        try:
            with urllib.request.urlopen(req) as response:
                data = json.loads(response.read().decode())

                if not data:
                    break

                repos.extend(data)
                page += 1

                print(f"Fetched {len(data)} repos (page {page-1})...")

        except urllib.error.HTTPError as e:
            if e.code == 404:
                print(f"User '{username}' not found on GitHub")
            else:
                print(f"HTTP Error {e.code}: {e.reason}")
            break
        except Exception as e:
            print(f"Error fetching repos: {e}")
            break

    return repos

def analyze_repos(repos: List[Dict]) -> None:
    """Analyze repositories and identify old ones"""
    # Calculate cutoff date (2.5 years ago)
    cutoff_date = datetime.now() - timedelta(days=365 * 2.5)

    old_repos = []
    recent_repos = []

    for repo in repos:
        # Use pushed_at (last push) or updated_at (last activity)
        last_update_str = repo.get("pushed_at") or repo.get("updated_at")

        if last_update_str:
            last_update = datetime.strptime(last_update_str, "%Y-%m-%dT%H:%M:%SZ")

            repo_info = {
                "name": repo["name"],
                "url": repo["html_url"],
                "last_update": last_update,
                "last_update_str": last_update.strftime("%Y-%m-%d"),
                "is_fork": repo.get("fork", False),
                "is_archived": repo.get("archived", False),
                "description": repo.get("description", ""),
                "language": repo.get("language", "N/A"),
            }

            if last_update < cutoff_date:
                old_repos.append(repo_info)
            else:
                recent_repos.append(repo_info)

    # Sort by last update date (oldest first)
    old_repos.sort(key=lambda x: x["last_update"])
    recent_repos.sort(key=lambda x: x["last_update"])

    # Display results
    print("\n" + "="*80)
    print(f"ANALYSIS RESULTS (Cutoff date: {cutoff_date.strftime('%Y-%m-%d')})")
    print("="*80)

    print(f"\nTotal repositories: {len(repos)}")
    print(f"Old repos (>2.5 years without updates): {len(old_repos)}")
    print(f"Recent repos: {len(recent_repos)}")

    if old_repos:
        print("\n" + "="*80)
        print("OLD REPOSITORIES (>2.5 years without updates)")
        print("="*80)

        for i, repo in enumerate(old_repos, 1):
            archived_tag = " [ARCHIVED]" if repo["is_archived"] else ""
            fork_tag = " [FORK]" if repo["is_fork"] else ""

            print(f"\n{i}. {repo['name']}{archived_tag}{fork_tag}")
            print(f"   URL: {repo['url']}")
            print(f"   Last update: {repo['last_update_str']}")
            print(f"   Language: {repo['language']}")
            if repo['description']:
                print(f"   Description: {repo['description']}")

    # Summary by status
    archived_old = [r for r in old_repos if r["is_archived"]]
    fork_old = [r for r in old_repos if r["is_fork"]]

    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print(f"Already archived: {len(archived_old)}")
    print(f"Forks: {len(fork_old)}")
    print(f"Active but old: {len([r for r in old_repos if not r['is_archived'] and not r['is_fork']])}")

    # Save to file
    output_file = "old_repos_report.json"
    with open(output_file, "w") as f:
        json.dump({
            "cutoff_date": cutoff_date.strftime("%Y-%m-%d"),
            "total_repos": len(repos),
            "old_repos_count": len(old_repos),
            "old_repos": [{
                "name": r["name"],
                "url": r["url"],
                "last_update": r["last_update_str"],
                "is_archived": r["is_archived"],
                "is_fork": r["is_fork"],
                "language": r["language"],
                "description": r["description"]
            } for r in old_repos]
        }, f, indent=2)

    print(f"\nDetailed report saved to: {output_file}")

def main():
    # Get GitHub username
    username = get_repos_using_git()

    if not username:
        # Fallback: ask for username
        print("\nCould not auto-detect GitHub username.")
        username = input("Please enter your GitHub username: ").strip()

    if not username:
        print("Error: No username provided")
        return

    # Fetch repositories
    repos = fetch_repos(username)

    if not repos:
        print("No repositories found or error occurred")
        return

    # Analyze and display results
    analyze_repos(repos)

if __name__ == "__main__":
    main()
