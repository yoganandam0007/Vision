import json
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.connection import get_db
from app.security.auth import CurrentUser, get_current_user
from app.security.crypto import encrypt_key, decrypt_key, mask_key
from app.providers.openai_provider import OpenAIProvider
from app.providers.gemini_provider import GeminiProvider
from app.providers.anthropic_provider import AnthropicProvider
from app.providers.ollama_provider import OllamaProvider
from app.database import repository

router = APIRouter(prefix="/api/providers", tags=["providers"])

class ProviderConnectRequest(BaseModel):
    provider: str  # openai, gemini, anthropic, ollama
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    selected_models: Optional[List[str]] = None

class ProviderTestRequest(BaseModel):
    provider: str
    api_key: Optional[str] = None
    base_url: Optional[str] = None

@router.get("")
async def list_providers(
    user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Lists all supported AI providers and the current user's connection status."""
    await repository.get_or_create_user(session, user.user_id, user.name, user.email)
    saved_conns = await repository.get_provider_connections(session, user.user_id)
    saved_dict = {c.provider.lower(): c for c in saved_conns}

    supported = [
        {"id": "ollama", "name": "Ollama (Local AI)", "requires_key": False, "default_base_url": "http://localhost:11434"},
        {"id": "openai", "name": "OpenAI", "requires_key": True, "default_base_url": "https://api.openai.com/v1"},
        {"id": "gemini", "name": "Google Gemini", "requires_key": True, "default_base_url": "https://generativelanguage.googleapis.com/v1beta"},
        {"id": "anthropic", "name": "Anthropic Claude", "requires_key": True, "default_base_url": "https://api.anthropic.com/v1"},
    ]

    response = []
    for p in supported:
        p_id = p["id"]
        conn = saved_dict.get(p_id)
        
        masked = ""
        models_list = []
        status = "disconnected"
        err = None
        base_url = p["default_base_url"]

        if conn:
            status = conn.status
            err = conn.error_message
            base_url = conn.base_url or p["default_base_url"]
            if conn.encrypted_api_key:
                raw_key = decrypt_key(conn.encrypted_api_key)
                masked = mask_key(raw_key)
            try:
                models_list = json.loads(conn.selected_models_json or "[]")
            except Exception:
                models_list = []

        response.append({
            "id": p_id,
            "name": p["name"],
            "requires_key": p["requires_key"],
            "base_url": base_url,
            "masked_key": masked,
            "status": status,
            "available_models": models_list,
            "error_message": err,
            "last_tested": conn.last_tested_at.isoformat() if conn and conn.last_tested_at else None
        })

    return {"providers": response}

@router.post("/test")
async def test_provider_connection(
    req: ProviderTestRequest,
    user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Tests connection to an AI provider with the supplied credentials."""
    p_id = req.provider.lower().strip()
    
    # If no key was supplied in request, check if user has a previously saved key
    api_key = req.api_key
    if not api_key:
        conn = await repository.get_provider_connection(session, user.user_id, p_id)
        if conn and conn.encrypted_api_key:
            api_key = decrypt_key(conn.encrypted_api_key)

    if p_id == "ollama":
        adapter = OllamaProvider(base_url=req.base_url)
    elif p_id == "openai":
        adapter = OpenAIProvider(api_key=api_key or "", base_url=req.base_url)
    elif p_id == "gemini":
        adapter = GeminiProvider(api_key=api_key or "")
    elif p_id == "anthropic":
        adapter = AnthropicProvider(api_key=api_key or "")
    else:
        raise HTTPException(status_code=400, detail=f"Unsupported provider: {req.provider}")

    success, message, models = await adapter.test_connection()
    return {
        "success": success,
        "message": message,
        "models": models
    }

@router.post("/connect")
async def connect_provider(
    req: ProviderConnectRequest,
    user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Saves encrypted credentials and configures an AI provider."""
    p_id = req.provider.lower().strip()

    # Test before saving if key was passed
    api_key = req.api_key
    if p_id == "ollama":
        adapter = OllamaProvider(base_url=req.base_url)
    elif p_id == "openai":
        adapter = OpenAIProvider(api_key=api_key or "", base_url=req.base_url)
    elif p_id == "gemini":
        adapter = GeminiProvider(api_key=api_key or "")
    elif p_id == "anthropic":
        adapter = AnthropicProvider(api_key=api_key or "")
    else:
        raise HTTPException(status_code=400, detail="Unknown provider")

    success, message, models_found = await adapter.test_connection()
    models_to_save = req.selected_models or models_found
    encrypted = encrypt_key(api_key) if api_key else None

    conn = await repository.save_provider_connection(
        session=session,
        user_id=user.user_id,
        provider=p_id,
        encrypted_key=encrypted,
        base_url=req.base_url,
        selected_models=models_to_save,
        status="connected" if success else "error",
        error_message=None if success else message
    )

    return {
        "success": success,
        "provider": p_id,
        "status": conn.status,
        "message": message,
        "available_models": models_to_save
    }

@router.delete("/{provider}")
async def disconnect_provider(
    provider: str,
    user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Disconnects a provider and removes stored encrypted credentials."""
    conn = await repository.get_provider_connection(session, user.user_id, provider.lower())
    if conn:
        conn.encrypted_api_key = None
        conn.status = "disconnected"
        conn.error_message = None
        await session.commit()
    return {"success": True, "message": f"{provider} disconnected"}
