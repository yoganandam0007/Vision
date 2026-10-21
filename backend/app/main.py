from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.config import settings
from app.database.connection import init_db
from app.api.routes_health import router as health_router
from app.api.routes_providers import router as providers_router
from app.api.routes_workflows import router as workflows_router
from app.api.routes_compare import router as compare_router
from app.api.routes_usage import router as usage_router
from app.api.routes_memory import router as memory_router
from app.api.routes_projects import router as projects_router
from app.api.routes_jobs import router as jobs_router
from app.api.routes_patches import router as patches_router
from app.api.routes_settings import router as settings_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize SQLite database and tables
    await init_db()
    yield

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="VISION — Versioned Intelligence Storage with Optimized Navigation: Multi-AI Orchestration & Autonomous Debugging Platform",
    lifespan=lifespan
)

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Permits local frontend access
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global error handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal server error: {str(exc)}"}
    )

# Register all API routers
app.include_router(health_router)
app.include_router(providers_router)
app.include_router(workflows_router)
app.include_router(compare_router)
app.include_router(usage_router)
app.include_router(memory_router)
app.include_router(projects_router)
app.include_router(jobs_router)
app.include_router(patches_router)
app.include_router(settings_router)

@app.get("/")
async def root():
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "tagline": "Versioned Intelligence Storage with Optimized Navigation",
        "docs_url": "/docs"
    }
