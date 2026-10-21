import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app

@pytest.mark.asyncio
async def test_health_and_readiness_endpoints():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Liveness
        res = await client.get("/api/health")
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "healthy"

        # Readiness
        res = await client.get("/api/ready")
        assert res.status_code == 200
        ready_data = res.json()
        assert "dependencies" in ready_data
        assert "sqlite" in ready_data["dependencies"]
        assert "chromadb" in ready_data["dependencies"]

@pytest.mark.asyncio
async def test_providers_endpoint():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        res = await client.get("/api/providers")
        assert res.status_code == 200
        data = res.json()
        assert "providers" in data
        assert any(p["id"] == "ollama" for p in data["providers"])
        assert any(p["id"] == "openai" for p in data["providers"])

@pytest.mark.asyncio
async def test_workflow_templates_endpoint():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        res = await client.get("/api/workflows/templates")
        assert res.status_code == 200
        data = res.json()
        assert "templates" in data
        assert any(t["id"] == "tpl_collaborative_team" for t in data["templates"])
