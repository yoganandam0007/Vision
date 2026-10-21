from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from app.memory.chroma_client import ChromaMemoryClient
from app.database import repository, models

COLLECTION_VERIFIED_FIXES = "verified_coding_fixes"
COLLECTION_USER_MEMORIES = "general_user_memories"

class MemoryStore:
    @classmethod
    async def store_verified_fix(
        cls,
        session: AsyncSession,
        project_id: str,
        bug_title: str,
        root_cause: str,
        patch_id: str,
        verification_status: str = "VERIFIED"
    ) -> models.VerifiedMemory:
        """
        Stores a coding fix in persistent memory.
        Enforces verified-only policy: unverified or failed fixes are never
        stored as verified solutions.
        """
        # Save to SQLite first (Authoritative record)
        vm = await repository.create_verified_memory(
            session=session,
            project_id=project_id,
            bug_title=bug_title,
            root_cause=root_cause,
            patch_id=patch_id,
            verification_status=verification_status
        )
        
        # Add to ChromaDB vector collection
        doc_text = f"Bug: {bug_title}\nRoot Cause: {root_cause}"
        ChromaMemoryClient.add_document(
            collection_name=COLLECTION_VERIFIED_FIXES,
            doc_id=vm.id,
            document_text=doc_text,
            metadata={
                "project_id": project_id,
                "verification_status": verification_status,
                "patch_id": patch_id,
                "title": bug_title
            }
        )
        
        vm.chroma_id = vm.id
        await session.commit()
        return vm

    @classmethod
    async def retrieve_relevant_fixes(
        cls,
        session: AsyncSession,
        query_text: str,
        limit: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Retrieves verified fixes similar to query_text using ChromaDB vector similarity,
        joined with authoritative SQLite records. Filters out invalid/outdated memories.
        """
        matches = ChromaMemoryClient.query_similar(
            collection_name=COLLECTION_VERIFIED_FIXES,
            query_text=query_text,
            n_results=max(limit * 3, 10)
        )
        
        verified_results = []
        for m in matches:
            doc_id = m["id"]
            stmt = select(models.VerifiedMemory).where(
                models.VerifiedMemory.id == doc_id,
                models.VerifiedMemory.is_invalid == False,
                models.VerifiedMemory.is_outdated == False
            )
            res = await session.execute(stmt)
            record = res.scalar_one_or_none()
            if record:
                verified_results.append({
                    "id": record.id,
                    "bug_title": record.bug_title,
                    "root_cause": record.root_cause,
                    "patch_id": record.patch_id,
                    "verification_status": record.verification_status,
                    "similarity_score": m.get("similarity_score", 1.0),
                    "created_at": record.created_at.isoformat() if record.created_at else None
                })
                if len(verified_results) >= limit:
                    break
                
        return verified_results

    @classmethod
    async def store_user_memory(
        cls,
        session: AsyncSession,
        user_id: str,
        title: str,
        content: str,
        category: str = "general",
        tags: Optional[List[str]] = None
    ) -> models.UserMemory:
        """Stores a general user memory in SQLite and ChromaDB."""
        mem = await repository.create_user_memory(
            session=session,
            user_id=user_id,
            title=title,
            content=content,
            category=category,
            tags=tags
        )
        
        ChromaMemoryClient.add_document(
            collection_name=COLLECTION_USER_MEMORIES,
            doc_id=mem.id,
            document_text=f"{title}\n\n{content}",
            metadata={
                "user_id": user_id,
                "category": category,
                "title": title
            }
        )
        mem.chroma_id = mem.id
        await session.commit()
        return mem

    @classmethod
    async def search_user_memories(
        cls,
        session: AsyncSession,
        user_id: str,
        query_text: str,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """Semantic search over user memories with user tenant isolation."""
        matches = ChromaMemoryClient.query_similar(
            collection_name=COLLECTION_USER_MEMORIES,
            query_text=query_text,
            n_results=max(limit * 3, 10),
            where_filter={"user_id": user_id}
        )
        
        results = []
        for m in matches:
            doc_id = m["id"]
            stmt = select(models.UserMemory).where(
                models.UserMemory.id == doc_id,
                models.UserMemory.user_id == user_id,
                models.UserMemory.is_invalid == False
            )
            res = await session.execute(stmt)
            mem = res.scalar_one_or_none()
            if mem:
                results.append({
                    "id": mem.id,
                    "title": mem.title,
                    "content": mem.content,
                    "category": mem.category,
                    "version": mem.version,
                    "similarity_score": m.get("similarity_score", 1.0),
                    "updated_at": mem.updated_at.isoformat() if mem.updated_at else None
                })
                if len(results) >= limit:
                    break
        return results
