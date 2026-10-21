import os
from pathlib import Path

def ensure_within_directory(target_path: Path | str, base_dir: Path | str) -> Path:
    """
    Ensures that target_path resolves strictly within base_dir.
    Raises ValueError if path traversal or escape is detected.
    """
    base = Path(base_dir).resolve()
    target = Path(target_path).resolve()
    
    try:
        target.relative_to(base)
    except ValueError:
        raise ValueError(f"Path traversal detected: {target} is outside {base}")
    
    return target

def is_safe_relative_path(rel_path: str) -> bool:
    """Checks if a relative path string is safe from directory traversal."""
    if not rel_path or not rel_path.strip():
        return False
    
    clean = rel_path.replace("\\", "/").strip()
    if clean.startswith("/") or clean.startswith("~"):
        return False
    if ":" in clean:  # Windows drive letter
        return False
    
    parts = clean.split("/")
    if any(p == ".." or p == "." for p in parts if p):
        return False
    return True
