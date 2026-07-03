from pathlib import Path

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from backend.services.scanner import scan_directory
from backend.services.parser import parse_file
from backend.services.graph_builder import create_dependency_graph
from backend.services.metrics import get_repository_metrics
from backend.services.llm_engine import get_ai_summary

from backend.services.cloner import (
    InvalidRepositoryURLError,
    RepositoryAlreadyExistsError,
    RepositoryCloneError,
    clone_repository,
)

app = FastAPI(
    title="GitHub Repo Intelligence API",
    description="Backend service for cloning and analyzing GitHub repositories.",
    version="0.1.0",
)

class CloneRequest(BaseModel):
    github_url: str = Field(
        ...,
        description="A GitHub repository URL, e.g. https://github.com/owner/repo",
        examples=["https://github.com/octocat/Hello-World"],
    )
    force: bool = Field(
        default=False,
        description="If true, re-clone even if a local copy already exists.",
    )

class CloneResponse(BaseModel):
    status: str
    github_url: str
    local_path: str

@app.get("/", tags=["health"])
def health_check() -> dict:
    """Simple liveness check so you can confirm the API is up."""
    return {"status": "ok", "service": "github-repo-intelligence"}

@app.post("/clone", response_model=CloneResponse, tags=["cloning"])
def clone_endpoint(request: CloneRequest) -> CloneResponse:
    try:
        local_path: Path = clone_repository(
            github_url=request.github_url,
            force=request.force,
        )
    except InvalidRepositoryURLError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    except RepositoryAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
    except RepositoryCloneError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc
    return CloneResponse(
        status="success",
        github_url=request.github_url,
        local_path=str(local_path),
    )

@app.post("/analyze", tags=["analysis"])
def analyze_endpoint(request: CloneRequest):
    try:
        repo_path = clone_repository(github_url=request.github_url, force=request.force)
    except Exception:
        from backend.services.cloner import slugify_repo_name, validate_github_url
        parsed = validate_github_url(request.github_url)
        repo_path = Path("data/repositories") / slugify_repo_name(parsed.owner, parsed.repo)
    files = scan_directory(repo_path)
    parsed_data = []
    for f in files:
        try:
            analysis = parse_file(f["absolute_path"])
            merged_entry = {**f, **analysis} 
            parsed_data.append(merged_entry)
        except Exception as e:
            print(f"Skipping file {f['absolute_path']} due to error: {e}")
            continue
    graph_data = create_dependency_graph(str(repo_path), parsed_data)
    metrics = get_repository_metrics(files, parsed_data)
    readme_content = ""
    readme_path = repo_path / "README.md"
    if readme_path.exists():
        readme_content = readme_path.read_text(errors="ignore")
    full_analysis = {
        **metrics,
        "graph_data": graph_data,
        "readme_content": readme_content
    }
    try:
        ai_summary = get_ai_summary(full_analysis, provider="openai")
    except Exception as e:
        ai_summary = f"AI Summary unavailable: {str(e)}"
    return {
        "repo_name": repo_path.name,
        "metrics": metrics,
        "graph_data": graph_data,
        "ai_summary": ai_summary
    }