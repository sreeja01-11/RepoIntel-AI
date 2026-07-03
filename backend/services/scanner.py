import os
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Set

DEFAULT_IGNORED_DIRS: Set[str] = {
    ".git",
    "venv",
    ".venv",
    "env",
    "__pycache__",
    "node_modules",
}
PYTHON_EXTENSION = ".py"

class DirectoryNotFoundError(FileNotFoundError):
    """Raised when the directory to scan doesn't exist or isn't a directory."""

def _count_lines(file_path: Path) -> Optional[int]:
    try:
        with file_path.open("r", encoding="utf-8", errors="ignore") as f:
            return sum(1 for _ in f)
    except OSError:
        return None

def _iter_python_files(
    root_dir: Path,
    ignored_dirs: Set[str],
) -> Iterable[Path]:
    
    for current_dir, dirnames, filenames in os.walk(root_dir):
        dirnames[:] = [d for d in dirnames if d not in ignored_dirs]
        for filename in filenames:
            if filename.endswith(PYTHON_EXTENSION):
                yield Path(current_dir) / filename

def scan_directory(
    root_dir: str | Path,
    ignored_dirs: Optional[Set[str]] = None,
) -> List[Dict[str, Any]]:
    
    root_path = Path(root_dir).resolve()
    if not root_path.exists():
        raise DirectoryNotFoundError(f"Directory does not exist: '{root_path}'")
    if not root_path.is_dir():
        raise DirectoryNotFoundError(f"Not a directory: '{root_path}'")
    active_ignored_dirs = (
        ignored_dirs if ignored_dirs is not None else DEFAULT_IGNORED_DIRS
    )
    results: List[Dict[str, Any]] = []
    for file_path in _iter_python_files(root_path, active_ignored_dirs):
        try:
            file_size_bytes = file_path.stat().st_size
        except OSError:
            continue
        results.append(
            {
                "absolute_path": str(file_path.resolve()),
                "relative_path": str(file_path.resolve().relative_to(root_path)),
                "file_size_bytes": file_size_bytes,
                "line_count": _count_lines(file_path),
            }
        )
    return results