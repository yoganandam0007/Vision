import zipfile
import pytest
from pathlib import Path
from app.security.archive_validator import validate_and_extract_zip, ArchiveValidationError

def test_safe_zip_extraction(tmp_path: Path):
    zip_file = tmp_path / "valid.zip"
    dest_dir = tmp_path / "extracted"
    
    with zipfile.ZipFile(zip_file, "w") as zf:
        zf.writestr("calc/core.py", "def add(a, b): return a + b\n")
        zf.writestr("calc/__init__.py", "")
        
    file_count, paths = validate_and_extract_zip(zip_file, dest_dir)
    assert file_count == 2
    assert (dest_dir / "calc" / "core.py").exists()

def test_zip_slip_prevention(tmp_path: Path):
    zip_file = tmp_path / "malicious.zip"
    dest_dir = tmp_path / "extracted_bad"
    
    with zipfile.ZipFile(zip_file, "w") as zf:
        zf.writestr("../../../evil.py", "print('hacked')\n")
        
    with pytest.raises(ArchiveValidationError, match="Zip slip"):
        validate_and_extract_zip(zip_file, dest_dir)

def test_zip_absolute_path_rejection(tmp_path: Path):
    zip_file = tmp_path / "abs.zip"
    dest_dir = tmp_path / "extracted_abs"
    
    with zipfile.ZipFile(zip_file, "w") as zf:
        zf.writestr("/etc/passwd", "root:x:0:0\n")
        
    with pytest.raises(ArchiveValidationError):
        validate_and_extract_zip(zip_file, dest_dir)
