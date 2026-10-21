import os
import zipfile
from pathlib import Path
from typing import Tuple, List
from app.config import settings
from app.security.path_guard import ensure_within_directory

MAX_UNCOMPRESSED_SIZE_BYTES = 100 * 1024 * 1024  # 100 MB
MAX_FILES = 1000
DANGEROUS_EXTENSIONS = {".exe", ".dll", ".so", ".dylib", ".bat", ".cmd", ".ps1", ".vbs", ".sh"}

class ArchiveValidationError(Exception):
    pass

def validate_and_extract_zip(zip_path: Path, destination_dir: Path) -> Tuple[int, List[str]]:
    """
    Validates a ZIP archive against Zip Slip, zip bombs, and unsafe entries,
    and safely extracts legitimate files into destination_dir.
    Returns (file_count, list_of_extracted_relative_paths).
    """
    destination_dir = destination_dir.resolve()
    destination_dir.mkdir(parents=True, exist_ok=True)
    
    if not zipfile.is_zipfile(zip_path):
        raise ArchiveValidationError("Uploaded file is not a valid ZIP archive")
    
    total_uncompressed_size = 0
    file_count = 0
    extracted_rel_paths: List[str] = []
    
    with zipfile.ZipFile(zip_path, 'r') as zf:
        infolist = zf.infolist()
        if len(infolist) > MAX_FILES:
            raise ArchiveValidationError(f"Archive contains too many entries ({len(infolist)} > {MAX_FILES})")
        
        # Pre-check all members before extracting any
        for member in infolist:
            # Check for directory traversal in filename
            filename = member.filename
            if ".." in filename or filename.startswith("/") or filename.startswith("\\") or ":" in filename:
                raise ArchiveValidationError(f"Zip slip vulnerability detected: {filename}")
            
            # Destination path check
            target_path = (destination_dir / filename).resolve()
            try:
                ensure_within_directory(target_path, destination_dir)
            except ValueError:
                raise ArchiveValidationError(f"Archive entry escapes destination: {filename}")
            
            # Check uncompressed size
            total_uncompressed_size += member.file_size
            if total_uncompressed_size > MAX_UNCOMPRESSED_SIZE_BYTES:
                raise ArchiveValidationError("Archive uncompressed size exceeds maximum safe limit (zip bomb prevention)")
            
            # Disallow symlinks
            if (member.external_attr >> 16) & 0o120000 == 0o120000:
                raise ArchiveValidationError(f"Symbolic links in archives are forbidden: {filename}")
        
        # Extract files safely
        for member in infolist:
            target_path = (destination_dir / member.filename).resolve()
            if member.is_dir():
                target_path.mkdir(parents=True, exist_ok=True)
            else:
                target_path.parent.mkdir(parents=True, exist_ok=True)
                with zf.open(member) as source, open(target_path, "wb") as target:
                    # Write in chunks
                    while chunk := source.read(65536):
                        target.write(chunk)
                
                rel_path = target_path.relative_to(destination_dir).as_posix()
                extracted_rel_paths.append(rel_path)
                file_count += 1
                
    return file_count, extracted_rel_paths
