import os
import shutil
import uuid
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.connection import get_db
from app.security.auth import CurrentUser, get_current_user
from app.security.archive_validator import validate_and_extract_zip, ArchiveValidationError
from app.security.git_validator import clone_git_repo, GitValidationError
from app.security.path_guard import ensure_within_directory
from app.config import settings
from app.database import repository

router = APIRouter(prefix="/api/projects", tags=["projects"])

class GitImportRequest(BaseModel):
    name: str
    git_url: str

@router.get("")
async def list_projects(
    user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Lists projects imported by the current user."""
    projects = await repository.list_projects(session, user.user_id)
    return {
        "projects": [
            {
                "id": p.id,
                "name": p.name,
                "source_type": p.source_type,
                "file_count": p.file_count,
                "created_at": p.created_at.isoformat() if p.created_at else None
            }
            for p in projects
        ]
    }

@router.post("/upload")
async def upload_zip_project(
    name: str = Form(...),
    file: UploadFile = File(...),
    user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Uploads and validates a Python project ZIP archive."""
    if not file.filename or not file.filename.endswith(".zip"):
        raise HTTPException(status_code=400, detail="Only .zip archives are supported")

    project_id = str(uuid.uuid4())
    dest_dir = settings.WORKSPACES_DIR / project_id
    temp_zip = settings.WORKSPACES_DIR / f"temp_{project_id}.zip"

    try:
        # Save temporary zip
        with open(temp_zip, "wb") as f:
            while chunk := await file.read(65536):
                f.write(chunk)

        # Validate and extract
        file_count, extracted = validate_and_extract_zip(temp_zip, dest_dir)
        
        proj = await repository.create_project(
            session=session,
            user_id=user.user_id,
            name=name,
            source_type="upload",
            storage_path=str(dest_dir),
            file_count=file_count
        )
        return {
            "id": proj.id,
            "name": proj.name,
            "file_count": file_count,
            "files": extracted[:20]
        }
    except ArchiveValidationError as ave:
        if dest_dir.exists():
            shutil.rmtree(dest_dir, ignore_errors=True)
        raise HTTPException(status_code=400, detail=str(ave))
    finally:
        if temp_zip.exists():
            temp_zip.unlink(missing_ok=True)

@router.post("/git-import")
async def import_git_project(
    req: GitImportRequest,
    user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Imports a Git repository via safe HTTPS clone."""
    project_id = str(uuid.uuid4())
    dest_dir = settings.WORKSPACES_DIR / project_id

    try:
        success, message = clone_git_repo(req.git_url, dest_dir, timeout_seconds=40)
        if not success:
            raise HTTPException(status_code=400, detail=message)

        # Count extracted files
        file_count = sum(1 for p in dest_dir.rglob("*") if p.is_file() and ".git" not in p.parts)
        proj = await repository.create_project(
            session=session,
            user_id=user.user_id,
            name=req.name,
            source_type="git",
            storage_path=str(dest_dir),
            file_count=file_count
        )
        return {
            "id": proj.id,
            "name": proj.name,
            "file_count": file_count
        }
    except GitValidationError as gve:
        raise HTTPException(status_code=400, detail=str(gve))

@router.post("/demo")
async def load_demo_project(
    user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Initializes the bundled broken calculator Python demo project."""
    project_id = str(uuid.uuid4())
    dest_dir = settings.WORKSPACES_DIR / project_id
    demo_source = settings.DEMO_DIR / "broken_python_demo"

    if not demo_source.exists():
        # Create demo files dynamically if not already on disk
        demo_source.mkdir(parents=True, exist_ok=True)
        (demo_source / "calculator").mkdir(parents=True, exist_ok=True)
        (demo_source / "tests").mkdir(parents=True, exist_ok=True)
        
        calc_code = (
            "class Calculator:\n"
            "    def add(self, a, b):\n"
            "        return a + b\n\n"
            "    def subtract(self, a, b):\n"
            "        return a - b\n\n"
            "    def multiply(self, a, b):\n"
            "        return a * b\n\n"
            "    def divide(self, a, b):\n"
            "        # BUG: Does not handle b == 0, causes ZeroDivisionError\n"
            "        return a / b\n"
        )
        (demo_source / "calculator" / "core.py").write_text(calc_code, encoding="utf-8")
        (demo_source / "calculator" / "__init__.py").write_text("", encoding="utf-8")
        
        test_code = (
            "import pytest\n"
            "from calculator.core import Calculator\n\n"
            "def test_addition():\n"
            "    calc = Calculator()\n"
            "    assert calc.add(2, 3) == 5\n\n"
            "def test_division_normal():\n"
            "    calc = Calculator()\n"
            "    assert calc.divide(10, 2) == 5.0\n\n"
            "def test_division_by_zero_handling():\n"
            "    calc = Calculator()\n"
            "    # Should return None or raise ValueError when dividing by zero\n"
            "    with pytest.raises(ValueError, match='Cannot divide by zero'):\n"
            "        calc.divide(10, 0)\n"
        )
        (demo_source / "tests" / "test_core.py").write_text(test_code, encoding="utf-8")

    shutil.copytree(demo_source, dest_dir)
    file_count = sum(1 for p in dest_dir.rglob("*") if p.is_file())

    proj = await repository.create_project(
        session=session,
        user_id=user.user_id,
        name="Broken Python Calculator Demo",
        source_type="demo",
        storage_path=str(dest_dir),
        file_count=file_count
    )

    return {
        "id": proj.id,
        "name": proj.name,
        "file_count": file_count,
        "sample_bug": {
            "title": "Division by zero crashes calculator",
            "description": "Calculator raises an unhandled ZeroDivisionError when dividing by 0 instead of returning ValueError with 'Cannot divide by zero'.",
            "affected_file": "calculator/core.py"
        }
    }

@router.get("/{project_id}/files")
async def get_project_files(
    project_id: str,
    user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Returns the file tree for a project repository."""
    proj = await repository.get_project(session, project_id)
    if not proj or proj.user_id != user.user_id:
        raise HTTPException(status_code=404, detail="Project not found")

    base = Path(proj.storage_path)
    if not base.exists():
        raise HTTPException(status_code=404, detail="Workspace directory missing")

    tree = []
    for item in base.rglob("*"):
        if ".git" in item.parts or ".vision_snapshots" in item.parts or "__pycache__" in item.parts:
            continue
        rel = item.relative_to(base).as_posix()
        tree.append({
            "path": rel,
            "name": item.name,
            "is_dir": item.is_dir(),
            "size": item.stat().st_size if item.is_file() else 0
        })

    return {"files": tree}

@router.get("/{project_id}/file-content")
async def get_file_content(
    project_id: str,
    path: str,
    user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Safely reads source code content of a file within the workspace."""
    proj = await repository.get_project(session, project_id)
    if not proj or proj.user_id != user.user_id:
        raise HTTPException(status_code=404, detail="Project not found")

    base = Path(proj.storage_path).resolve()
    target = (base / path).resolve()
    
    try:
        ensure_within_directory(target, base)
    except ValueError:
        raise HTTPException(status_code=403, detail="Path traversal forbidden")

    if not target.exists() or target.is_dir():
        raise HTTPException(status_code=404, detail="File not found")

    content = target.read_text(encoding="utf-8", errors="replace")
    return {"path": path, "content": content}
