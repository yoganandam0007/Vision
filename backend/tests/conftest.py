import sys
from pathlib import Path

backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

import pytest
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.database.connection import Base, get_db, init_db
from app.config import settings
from app.main import app

TEST_DB_PATH = settings.DATA_DIR / "test_vision.db"
TEST_DB_URL = f"sqlite+aiosqlite:///{TEST_DB_PATH.as_posix()}"

test_engine = create_async_engine(TEST_DB_URL, echo=False)
TestAsyncSession = async_sessionmaker(test_engine, expire_on_commit=False, class_=AsyncSession)

@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="session", autouse=True)
async def setup_test_db():
    # Initialize main app DB for API tests as well
    await init_db()
    
    # Initialize test-specific DB
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
        
    # Reset Chroma test collections to prevent stale vectors from previous test runs
    from app.memory.chroma_client import ChromaMemoryClient
    from app.memory.store import COLLECTION_VERIFIED_FIXES, COLLECTION_USER_MEMORIES
    ChromaMemoryClient.reset_collection(COLLECTION_VERIFIED_FIXES)
    ChromaMemoryClient.reset_collection(COLLECTION_USER_MEMORIES)
    
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await test_engine.dispose()

@pytest.fixture
async def db_session():
    async with TestAsyncSession() as session:
        yield session
