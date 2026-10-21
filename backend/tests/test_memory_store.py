import pytest
from app.memory.store import MemoryStore
from app.database import repository

@pytest.mark.asyncio
async def test_verified_fix_memory_storage_and_retrieval(db_session):
    user = await repository.get_or_create_user(db_session, "test_mem_user")
    
    vm = await MemoryStore.store_verified_fix(
        session=db_session,
        project_id="proj_123",
        bug_title="Division by zero crash in calculator",
        root_cause="Missing check for b == 0 in divide method",
        patch_id="patch_abc",
        verification_status="VERIFIED"
    )
    assert vm.id is not None
    assert vm.verification_status == "VERIFIED"

    # Search for similar bug
    results = await MemoryStore.retrieve_relevant_fixes(
        session=db_session,
        query_text="zero division error in core calculator",
        limit=2
    )
    assert len(results) >= 1
    assert "Division by zero" in results[0]["bug_title"]

@pytest.mark.asyncio
async def test_user_memory_storage_and_search(db_session):
    user = await repository.get_or_create_user(db_session, "test_mem_user_2")
    
    mem = await MemoryStore.store_user_memory(
        session=db_session,
        user_id=user.id,
        title="Python API Guidelines",
        content="Always use Pydantic v2 for request validation and type safety.",
        category="guideline"
    )
    assert mem.version == 1

    matches = await MemoryStore.search_user_memories(
        session=db_session,
        user_id=user.id,
        query_text="Pydantic validation guidelines",
        limit=2
    )
    assert len(matches) >= 1
    assert "Python API Guidelines" in matches[0]["title"]
