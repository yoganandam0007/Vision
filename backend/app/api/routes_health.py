from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.database.connection import get_db
from app.memory.chroma_client import ChromaMemoryClient
from app.providers.ollama_provider import OllamaProvider
from app.sandbox.docker_runner import DockerSandboxRunner
from app.config import settings

router = APIRouter(prefix="/api", tags=["health"])

@router.get("/health")
async def health_check():
    """Liveness probe: verifies that the FastAPI process is responsive."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT
    }

@router.get("/ready")
async def readiness_check(session: AsyncSession = Depends(get_db)):
    """
    Readiness probe: performs real health checks on every dependency:
    - SQLite database
    - ChromaDB vector store
    - Ollama local AI server
    - Docker test sandbox
    """
    checks = {}

    # 1. SQLite Database
    try:
        await session.execute(text("SELECT 1"))
        checks["sqlite"] = {"status": "ready", "message": "Connected to SQLite database"}
    except Exception as e:
        checks["sqlite"] = {"status": "error", "message": f"Database error: {str(e)}"}

    # 2. ChromaDB
    try:
        client = ChromaMemoryClient.get_client()
        coll = client.get_or_create_collection("health_check")
        count = coll.count()
        checks["chromadb"] = {"status": "ready", "message": f"ChromaDB ready ({count} documents in collection)"}
    except Exception as e:
        checks["chromadb"] = {"status": "error", "message": f"ChromaDB error: {str(e)}"}

    # 3. Ollama Service
    ollama = OllamaProvider()
    is_ollama, ollama_msg, models = await ollama.test_connection()
    checks["ollama"] = {
        "status": "ready" if is_ollama else "warning",
        "message": ollama_msg,
        "installed_models": models
    }

    # 4. Docker Sandbox
    is_docker, docker_msg = DockerSandboxRunner.is_docker_available()
    checks["docker"] = {
        "status": "ready" if is_docker else "warning",
        "message": docker_msg
    }

    all_ready = (checks["sqlite"]["status"] == "ready" and checks["chromadb"]["status"] == "ready")

    return {
        "ready": all_ready,
        "dependencies": checks
    }
