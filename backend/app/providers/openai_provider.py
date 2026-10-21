import time
import json
import httpx
from typing import Optional, List, Tuple, Type
from pydantic import BaseModel
from app.providers.base import ProviderAdapter, GenerationResult, TokenUsage

OPENAI_PRICING = {
    "gpt-4o": {"prompt": 2.50 / 1_000_000, "completion": 10.00 / 1_000_000},
    "gpt-4o-mini": {"prompt": 0.15 / 1_000_000, "completion": 0.60 / 1_000_000},
    "o1-mini": {"prompt": 3.00 / 1_000_000, "completion": 12.00 / 1_000_000},
    "default": {"prompt": 1.00 / 1_000_000, "completion": 3.00 / 1_000_000}
}

class OpenAIProvider(ProviderAdapter):
    provider_name: str = "openai"

    def __init__(self, api_key: str, base_url: Optional[str] = None):
        self.api_key = api_key.strip() if api_key else ""
        self.base_url = (base_url or "https://api.openai.com/v1").rstrip("/")

    def _get_headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

    def _calculate_cost(self, model: str, prompt_tokens: int, completion_tokens: int) -> float:
        rates = OPENAI_PRICING.get(model.lower(), OPENAI_PRICING["default"])
        return round((prompt_tokens * rates["prompt"]) + (completion_tokens * rates["completion"]), 6)

    async def test_connection(self) -> Tuple[bool, str, List[str]]:
        if not self.api_key:
            return False, "OpenAI API key is missing or not configured.", []
        
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                res = await client.get(f"{self.base_url}/models", headers=self._get_headers())
                if res.status_code == 200:
                    data = res.json()
                    # Filter for chat-compatible models
                    models = [
                        m["id"] for m in data.get("data", [])
                        if any(k in m["id"] for k in ("gpt-4", "gpt-3.5", "o1", "chatgpt"))
                    ]
                    models.sort()
                    return True, f"Connected to OpenAI ({len(models)} models available)", models
                elif res.status_code == 401:
                    return False, "Invalid OpenAI API key. Authentication failed (HTTP 401).", []
                elif res.status_code == 429:
                    return False, "OpenAI rate limit or quota exceeded (HTTP 429). Check billing.", []
                return False, f"OpenAI returned HTTP {res.status_code}: {res.text[:120]}", []
        except Exception as e:
            return False, f"OpenAI connection error: {str(e)}", []

    async def list_models(self) -> List[str]:
        success, _, models = await self.test_connection()
        return models if success else ["gpt-4o", "gpt-4o-mini", "gpt-4-turbo"]

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        model: Optional[str] = None,
        temperature: float = 0.2,
        timeout_seconds: int = 60
    ) -> GenerationResult:
        chosen_model = model or "gpt-4o-mini"
        start_time = time.time()
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        payload = {
            "model": chosen_model,
            "messages": messages,
            "temperature": temperature
        }
        
        try:
            async with httpx.AsyncClient(timeout=float(timeout_seconds)) as client:
                res = await client.post(f"{self.base_url}/chat/completions", headers=self._get_headers(), json=payload)
                duration_ms = int((time.time() - start_time) * 1000)
                
                if res.status_code != 200:
                    return GenerationResult(
                        success=False,
                        error=f"OpenAI error HTTP {res.status_code}: {res.text[:200]}",
                        model=chosen_model,
                        provider=self.provider_name,
                        duration_ms=duration_ms
                    )
                
                data = res.json()
                choice = data.get("choices", [{}])[0]
                content = choice.get("message", {}).get("content", "")
                usage_raw = data.get("usage", {})
                prompt_tokens = usage_raw.get("prompt_tokens", len(prompt) // 4)
                comp_tokens = usage_raw.get("completion_tokens", len(content) // 4)
                cost = self._calculate_cost(chosen_model, prompt_tokens, comp_tokens)
                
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
                        estimated_cost_usd=cost
                    )
                )
        except Exception as e:
            return GenerationResult(
                success=False,
                error=f"OpenAI API call failed: {str(e)}",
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
        chosen_model = model or "gpt-4o-mini"
        start_time = time.time()
        
        schema_json = schema.model_json_schema()
        messages = []
        full_system = (
            f"{system_prompt or ''}\n\n"
            f"You MUST respond ONLY with a valid JSON object matching this schema:\n"
            f"{json.dumps(schema_json, indent=2)}"
        )
        messages.append({"role": "system", "content": full_system})
        messages.append({"role": "user", "content": prompt})
        
        payload = {
            "model": chosen_model,
            "messages": messages,
            "temperature": temperature,
            "response_format": {"type": "json_object"}
        }
        
        try:
            async with httpx.AsyncClient(timeout=float(timeout_seconds)) as client:
                res = await client.post(f"{self.base_url}/chat/completions", headers=self._get_headers(), json=payload)
                duration_ms = int((time.time() - start_time) * 1000)
                
                if res.status_code != 200:
                    return GenerationResult(
                        success=False,
                        error=f"OpenAI error HTTP {res.status_code}: {res.text[:200]}",
                        model=chosen_model,
                        provider=self.provider_name,
                        duration_ms=duration_ms
                    )
                
                data = res.json()
                choice = data.get("choices", [{}])[0]
                content = choice.get("message", {}).get("content", "").strip()
                usage_raw = data.get("usage", {})
                prompt_tokens = usage_raw.get("prompt_tokens", len(prompt) // 4)
                comp_tokens = usage_raw.get("completion_tokens", len(content) // 4)
                cost = self._calculate_cost(chosen_model, prompt_tokens, comp_tokens)
                
                try:
                    parsed_dict = json.loads(content)
                    validated = schema.model_validate(parsed_dict)
                    return GenerationResult(
                        content=content,
                        structured_data=validated.model_dump(),
                        success=True,
                        model=chosen_model,
                        provider=self.provider_name,
                        duration_ms=duration_ms,
                        usage=TokenUsage(
                            prompt_tokens=prompt_tokens,
                            completion_tokens=comp_tokens,
                            total_tokens=prompt_tokens + comp_tokens,
                            estimated_cost_usd=cost
                        )
                    )
                except Exception as parse_err:
                    return GenerationResult(
                        content=content,
                        success=False,
                        error=f"OpenAI structured output failed validation: {str(parse_err)}",
                        model=chosen_model,
                        provider=self.provider_name,
                        duration_ms=duration_ms
                    )
        except Exception as e:
            return GenerationResult(
                success=False,
                error=f"OpenAI call failed: {str(e)}",
                model=chosen_model,
                provider=self.provider_name,
                duration_ms=int((time.time() - start_time) * 1000)
            )
