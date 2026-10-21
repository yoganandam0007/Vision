import time
import json
import httpx
from typing import Optional, List, Tuple, Type
from pydantic import BaseModel
from app.providers.base import ProviderAdapter, GenerationResult, TokenUsage
from app.config import settings

class OllamaProvider(ProviderAdapter):
    provider_name: str = "ollama"

    def __init__(self, base_url: Optional[str] = None):
        self.base_url = (base_url or settings.OLLAMA_BASE_URL).rstrip("/")

    async def test_connection(self) -> Tuple[bool, str, List[str]]:
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                res = await client.get(f"{self.base_url}/api/tags")
                if res.status_code == 200:
                    data = res.json()
                    models = [m.get("name") for m in data.get("models", []) if m.get("name")]
                    msg = f"Connected to Ollama ({len(models)} local models installed)"
                    return True, msg, models
                return False, f"Ollama returned HTTP {res.status_code}", []
        except httpx.ConnectError:
            return False, "Cannot connect to Ollama. Ensure Ollama is running (`ollama serve`).", []
        except Exception as e:
            return False, f"Ollama connection error: {str(e)}", []

    async def list_models(self) -> List[str]:
        success, _, models = await self.test_connection()
        return models if success else []

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        model: Optional[str] = None,
        temperature: float = 0.2,
        timeout_seconds: int = 60
    ) -> GenerationResult:
        chosen_model = model or settings.DEFAULT_OLLAMA_MODEL
        start_time = time.time()
        
        payload = {
            "model": chosen_model,
            "prompt": prompt,
            "system": system_prompt or "",
            "stream": False,
            "options": {"temperature": temperature}
        }
        
        try:
            async with httpx.AsyncClient(timeout=float(timeout_seconds)) as client:
                res = await client.post(f"{self.base_url}/api/generate", json=payload)
                duration_ms = int((time.time() - start_time) * 1000)
                
                if res.status_code != 200:
                    return GenerationResult(
                        success=False,
                        error=f"Ollama error HTTP {res.status_code}: {res.text}",
                        model=chosen_model,
                        provider=self.provider_name,
                        duration_ms=duration_ms
                    )
                
                data = res.json()
                content = data.get("response", "")
                prompt_tokens = data.get("prompt_eval_count", len(prompt) // 4)
                comp_tokens = data.get("eval_count", len(content) // 4)
                
                return GenerationResult(
                    content=content,
                    success=True,
                    model=chosen_model,
                    provider=self.provider_name,
                    duration_ms=duration_ms,
                    usage=TokenUsage(
                        prompt_tokens=prompt_tokens,
                        completion_tokens=comp_tokens,
                        total_tokens=prompt_tokens + comp_tokens,
                        estimated_cost_usd=0.0  # Local models have 0 API cost
                    )
                )
        except Exception as e:
            return GenerationResult(
                success=False,
                error=f"Ollama generation failed: {str(e)}",
                model=chosen_model,
                provider=self.provider_name,
                duration_ms=int((time.time() - start_time) * 1000)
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
        chosen_model = model or settings.DEFAULT_OLLAMA_MODEL
        start_time = time.time()
        
        # Request JSON output
        schema_json = schema.model_json_schema()
        instructed_system = (
            f"{system_prompt or ''}\n\n"
            f"You MUST respond ONLY with a single valid JSON object that strictly adheres to this JSON schema:\n"
            f"{json.dumps(schema_json, indent=2)}\n"
            f"Do not include any markdown fences or additional explanation."
        )
        
        payload = {
            "model": chosen_model,
            "prompt": prompt,
            "system": instructed_system,
            "format": "json",
            "stream": False,
            "options": {"temperature": temperature}
        }
        
        try:
            async with httpx.AsyncClient(timeout=float(timeout_seconds)) as client:
                res = await client.post(f"{self.base_url}/api/generate", json=payload)
                duration_ms = int((time.time() - start_time) * 1000)
                
                if res.status_code != 200:
                    return GenerationResult(
                        success=False,
                        error=f"Ollama error HTTP {res.status_code}: {res.text}",
                        model=chosen_model,
                        provider=self.provider_name,
                        duration_ms=duration_ms
                    )
                
                data = res.json()
                raw_text = data.get("response", "").strip()
                prompt_tokens = data.get("prompt_eval_count", len(prompt) // 4)
                comp_tokens = data.get("eval_count", len(raw_text) // 4)
                
                # Parse JSON and validate against Pydantic schema
                try:
                    parsed_dict = json.loads(raw_text)
                    validated = schema.model_validate(parsed_dict)
                    return GenerationResult(
                        content=raw_text,
                        structured_data=validated.model_dump(),
                        success=True,
                        model=chosen_model,
                        provider=self.provider_name,
                        duration_ms=duration_ms,
                        usage=TokenUsage(
                            prompt_tokens=prompt_tokens,
                            completion_tokens=comp_tokens,
                            total_tokens=prompt_tokens + comp_tokens,
                            estimated_cost_usd=0.0
                        )
                    )
                except Exception as parse_err:
                    return GenerationResult(
                        content=raw_text,
                        success=False,
                        error=f"JSON schema validation failed: {str(parse_err)}",
                        model=chosen_model,
                        provider=self.provider_name,
                        duration_ms=duration_ms
                    )
        except Exception as e:
            return GenerationResult(
                success=False,
                error=f"Ollama generation failed: {str(e)}",
                model=chosen_model,
                provider=self.provider_name,
                duration_ms=int((time.time() - start_time) * 1000)
            )
