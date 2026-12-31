"""Generate the profile statistics card using only public GitHub data."""
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

USER = "matteocollina"
API = "https://api.github.com"
headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-stats"}
if os.environ.get("GITHUB_TOKEN"):
    headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]

def get(path):
    with urlopen(Request(API + path, headers=headers), timeout=30) as response:
        return json.load(response)

def main():
    public_repositories = 0
    page = 1
    while True:
        items = get(f"/users/{USER}/repos?type=owner&per_page=100&page={page}")
        if not isinstance(items, list):
            raise ValueError("Unexpected repository API response")
        public_repositories += sum(
            1 for repo in items
            if repo.get("private") is False
            and repo.get("owner", {}).get("login", "").lower() == USER
            and repo.get("name", "").lower() != USER
        )
        if len(items) < 100:
            break
        page += 1
    followers = int(get(f"/users/{USER}")["followers"])
    repos = public_repositories
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="198" viewBox="0 0 1200 198" role="img" aria-labelledby="title desc">
  <title id="title">GitHub at a glance</title><desc id="desc">{repos} public project repositories, {followers} followers. Public GitHub data.</desc>
  <defs><linearGradient id="bg" x1="0" x2="1"><stop stop-color="#0A1426"/><stop offset="1" stop-color="#102A36"/></linearGradient></defs>
  <rect x="1" y="1" width="1198" height="196" rx="24" fill="url(#bg)" stroke="#36545B" stroke-width="2"/>
  <g font-family="system-ui, -apple-system, Segoe UI, sans-serif">
    <text x="42" y="41" fill="#AEBED2" font-size="17" letter-spacing="2">PUBLIC GITHUB SNAPSHOT</text>
    <text x="42" y="112" fill="#F4F7FF" font-size="55" font-weight="750">{repos}</text>
    <text x="42" y="145" fill="#A9E9DA" font-size="22">Public repositories</text>
    <path d="M600 68v84" stroke="#36545B"/>
    <text x="648" y="112" fill="#F4F7FF" font-size="55" font-weight="750">{followers}</text>
    <text x="648" y="145" fill="#A9E9DA" font-size="22">Followers</text>
    <text x="42" y="177" fill="#AEBED2" font-size="14">Repository count excludes this profile repository.</text>
  </g>
</svg>'''
    path = Path(__file__).resolve().parents[1] / "assets" / "github-stats.svg"
    path.write_text(svg, encoding="utf-8")

if __name__ == "__main__":
    main()
