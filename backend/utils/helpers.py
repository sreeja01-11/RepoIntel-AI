import re
from pathlib import Path

def slugify_repo_name(owner: str, repo: str) -> str:
    combined = f"{owner}__{repo}".lower()
    safe = re.sub(r"[^a-z0-9_-]+", "-", combined)
    return safe.strip("-")

def ensure_directory(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)