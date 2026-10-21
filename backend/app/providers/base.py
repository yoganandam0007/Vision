import json
import time
from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any, Tuple, Type
from pydantic import BaseModel

class TokenUsage(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    estimated_cost_usd: float = 0.0

class GenerationResult(BaseModel):
    content: str = ""
    structured_data: Optional[Dict[str, Any]] = None
    usage: TokenUsage = TokenUsage()
    model: str = ""
    provider: str = ""
    duration_ms: int = 0
    success: bool = True
    error: Optional[str] = None

class ProviderAdapter(ABC):
    """Abstract base class for all VISION AI providers."""
    
    provider_name: str = "base"

    @abstractmethod
    async def test_connection(self) -> Tuple[bool, str, List[str]]:
        """
        Tests provider connectivity and authentication.
        Returns: (is_healthy, status_message, list_of_available_models)
        """
        pass

    @abstractmethod
    async def list_models(self) -> List[str]:
        """Returns list of models available for this provider account."""
        pass

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        model: Optional[str] = None,
        temperature: float = 0.2,
        timeout_seconds: int = 60
    ) -> GenerationResult:
        """Submits a text generation request to the provider."""
        pass

    @abstractmethod
    async def generate_structured(
        self,
        prompt: str,
        schema: Type[BaseModel],
        system_prompt: Optional[str] = None,
        model: Optional[str] = None,
        temperature: float = 0.1,
        timeout_seconds: int = 60
    ) -> GenerationResult:
        """Generates output strictly conforming to a Pydantic schema."""
        pass
