import re
import shutil
from pathlib import Path
from typing import NamedTuple
from git import GitCommandError, Repo
from backend.utils.helpers import ensure_directory, slugify_repo_name

DEFAULT_CLONE_ROOT = Path("data/repositories")
_GITHUB_URL_PATTERN = re.compile(
    r"^(?:https?://github\.com/|git@github\.com:)"
    r"(?P<owner>[A-Za-z0-9_.-]+)/"
    r"(?P<repo>[A-Za-z0-9_.-]+?)"
    r"(?:\.git)?/?$"
)

class InvalidRepositoryURLError(ValueError):
    """Raised when the provided string is not a valid GitHub repository URL."""

class RepositoryAlreadyExistsError(FileExistsError):
    """Raised when the target clone directory already exists and force=False."""

class RepositoryCloneError(RuntimeError):
    """Raised when GitPython fails to clone the repository (network, auth,
    repo doesn't exist, repo is private, etc.)."""

class ParsedRepoURL(NamedTuple):
    owner: str
    repo: str
    normalized_url: str

def validate_github_url(url: str) -> ParsedRepoURL:
    if not url or not isinstance(url, str):
        raise InvalidRepositoryURLError("A non-empty GitHub URL string is required.")
    match = _GITHUB_URL_PATTERN.match(url.strip())
    if not match:
        raise InvalidRepositoryURLError(
            f"'{url}' does not look like a valid GitHub repository URL. "
            "Expected something like https://github.com/owner/repo"
        )
    owner, repo = match.group("owner"), match.group("repo")
    normalized_url = f"https://github.com/{owner}/{repo}.git"
    return ParsedRepoURL(owner=owner, repo=repo, normalized_url=normalized_url)

def clone_repository(
    github_url: str,
    clone_root: Path = DEFAULT_CLONE_ROOT,
    force: bool = False,
) -> Path:
    parsed = validate_github_url(github_url)
    dir_name = slugify_repo_name(parsed.owner, parsed.repo)
    target_path = clone_root / dir_name
    ensure_directory(clone_root)
    if target_path.exists():
        if not force:
            raise RepositoryAlreadyExistsError(
                f"Repository already cloned at '{target_path}'. "
                "Pass force=True to re-clone."
            )
        shutil.rmtree(target_path)
    try:
        Repo.clone_from(parsed.normalized_url, target_path)
    except GitCommandError as exc:
        if target_path.exists():
            shutil.rmtree(target_path, ignore_errors=True)
        raise RepositoryCloneError(
            f"Failed to clone '{parsed.normalized_url}': {exc}"
        ) from exc
    return target_path