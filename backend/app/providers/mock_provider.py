import time
import json
from typing import Optional, List, Tuple, Type
from pydantic import BaseModel
from app.providers.base import ProviderAdapter, GenerationResult, TokenUsage

class MockProvider(ProviderAdapter):
    """Deterministic Mock AI Provider for automated testing and offline demos."""
    provider_name: str = "mock"

    def __init__(self, fixed_response: Optional[str] = None):
        self.fixed_response = fixed_response

    async def test_connection(self) -> Tuple[bool, str, List[str]]:
        return True, "Mock Provider Connected (Offline Testing Mode)", ["mock-fast", "mock-analyst", "mock-coder"]

    async def list_models(self) -> List[str]:
        return ["mock-fast", "mock-analyst", "mock-coder"]

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        model: Optional[str] = None,
        temperature: float = 0.2,
        timeout_seconds: int = 60
    ) -> GenerationResult:
        content = self.fixed_response or (
            f"Mock AI Response to: '{prompt[:50]}...'\n\n"
            f"- Analyzed requirements thoroughly.\n"
            f"- Findings: Verified logic and constraints.\n"
            f"- Conclusion: Synthesized result ready."
        )
        p_tokens = len(prompt) // 4
        c_tokens = len(content) // 4
        return GenerationResult(
            content=content,
            success=True,
            model=model or "mock-fast",
            provider=self.provider_name,
            duration_ms=45,
            usage=TokenUsage(
                prompt_tokens=p_tokens,
                completion_tokens=c_tokens,
                total_tokens=p_tokens + c_tokens,
                estimated_cost_usd=0.0
            )
        )

    async def generate_structured(
        self,
        prompt: str,
        schema: Type[BaseModel],
        system_prompt: Optional[str] = None,
        model: Optional[str] = None,
        temperature: float = 0.1,
        timeout_seconds: int = 60
    ) -> GenerationResult:
        # Build a valid default mock dictionary matching schema field types
        mock_data = {}
        for field_name, field_info in schema.model_fields.items():
            field_type = field_info.annotation
            origin = getattr(field_type, "__origin__", None)
            
            if origin is list or "list" in str(field_type).lower():
                mock_data[field_name] = [f"Item 1 for {field_name}", f"Item 2 for {field_name}"]
            elif origin is dict or "dict" in str(field_type).lower():
                mock_data[field_name] = {"key": "mock_value"}
            elif field_type is bool or str(field_type) == "bool":
                mock_data[field_name] = True
            elif field_type is int or str(field_type) == "int":
                mock_data[field_name] = 1
            elif field_type is float or str(field_type) == "float":
                mock_data[field_name] = 0.95
            elif field_type is str or "str" in str(field_type):
                mock_data[field_name] = f"Mock {field_name} value"
            else:
                mock_data[field_name] = f"Mock {field_name} value"
        
        # If fixed_response is provided and is valid JSON, use it
        if self.fixed_response:
            try:
                mock_data = json.loads(self.fixed_response)
            except Exception:
                pass
        
        validated = schema.model_validate(mock_data)
        raw_json = json.dumps(validated.model_dump(), indent=2)
        
        p_tokens = max(10, len(prompt) // 4)
        c_tokens = max(10, len(raw_json) // 4)
        return GenerationResult(
            content=raw_json,
            structured_data=validated.model_dump(),
            success=True,
            model=model or "mock-fast",
            provider=self.provider_name,
            duration_ms=50,
            usage=TokenUsage(
                prompt_tokens=p_tokens,
                completion_tokens=c_tokens,
                total_tokens=p_tokens + c_tokens,
                estimated_cost_usd=0.0
            )
        )
