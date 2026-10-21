import hashlib
from pathlib import Path
from typing import List, Tuple
from app.patching.diff_parser import parse_unified_diff, DiffParseError
from app.security.path_guard import ensure_within_directory, is_safe_relative_path

PROTECTED_PATHS = {".git", ".env", "Dockerfile", "docker-compose.yml"}
FORBIDDEN_EXTENSIONS = {".exe", ".dll", ".so", ".dylib", ".bin"}

class PatchValidationError(Exception):
    pass

def validate_patch_security(diff_text: str, workspace_dir: Path) -> Tuple[str, List[str]]:
    """
    Validates a proposed patch against path escaping, protected files, and syntax errors.
    Returns (sha256_content_hash, list_of_changed_relative_paths).
    """
    if not diff_text or not diff_text.strip():
        raise PatchValidationError("Patch content cannot be empty")
        
    try:
        file_patches = parse_unified_diff(diff_text)
    except DiffParseError as e:
        raise PatchValidationError(f"Invalid unified diff syntax: {str(e)}")

    workspace_dir = workspace_dir.resolve()
    changed_files: List[str] = []

    for patch in file_patches:
        target_rel = patch.new_file or patch.old_file
        
        # Check relative safety
        if not is_safe_relative_path(target_rel):
            raise PatchValidationError(f"Unsafe file path in diff: {target_rel}")
            
        target_path = (workspace_dir / target_rel).resolve()
        
        # Containment check
        try:
            ensure_within_directory(target_path, workspace_dir)
        except ValueError:
            raise PatchValidationError(f"Patch target path escapes workspace: {target_rel}")

        # Protected path check
        parts = Path(target_rel).parts
        if any(p in PROTECTED_PATHS for p in parts):
            raise PatchValidationError(f"Modification of protected file/directory is forbidden: {target_rel}")

        # Forbidden extension check
        ext = target_path.suffix.lower()
        if ext in FORBIDDEN_EXTENSIONS:
            raise PatchValidationError(f"Binary or forbidden file extension cannot be patched: {ext}")

        changed_files.append(target_rel)

    content_hash = hashlib.sha256(diff_text.encode("utf-8")).hexdigest()
    return content_hash, changed_files
