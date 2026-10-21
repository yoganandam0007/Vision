from typing import Optional, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from app.providers.base import ProviderAdapter
from app.providers.ollama_provider import OllamaProvider
from app.providers.openai_provider import OpenAIProvider
from app.providers.gemini_provider import GeminiProvider
from app.providers.anthropic_provider import AnthropicProvider
from app.providers.mock_provider import MockProvider
from app.security.crypto import decrypt_key
from app.database import repository

class ProviderRegistry:
    @staticmethod
    async def get_provider(
        session: AsyncSession,
        user_id: str,
        provider_name: str
    ) -> ProviderAdapter:
        """Resolves a ProviderAdapter with decrypted credentials for the given user."""
        name = provider_name.lower().strip()
        
        if name == "mock":
            return MockProvider()
        
        if name == "ollama":
            conn = await repository.get_provider_connection(session, user_id, "ollama")
            base_url = conn.base_url if conn and conn.base_url else None
            return OllamaProvider(base_url=base_url)
        
        conn = await repository.get_provider_connection(session, user_id, name)
        decrypted_key = decrypt_key(conn.encrypted_api_key) if conn and conn.encrypted_api_key else ""
        
        if name == "openai":
            base_url = conn.base_url if conn and conn.base_url else None
            return OpenAIProvider(api_key=decrypted_key, base_url=base_url)
        elif name == "gemini":
            return GeminiProvider(api_key=decrypted_key)
        elif name == "anthropic":
            return AnthropicProvider(api_key=decrypted_key)
        else:
            # Fallback to Ollama
            return OllamaProvider()
