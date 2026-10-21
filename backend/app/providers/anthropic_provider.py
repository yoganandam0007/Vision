import time
import json
import httpx
from typing import Optional, List, Tuple, Type
from pydantic import BaseModel
from app.providers.base import ProviderAdapter, GenerationResult, TokenUsage

ANTHROPIC_PRICING = {
    "claude-3-5-sonnet": {"prompt": 3.00 / 1_000_000, "completion": 15.00 / 1_000_000},
    "claude-3-5-haiku": {"prompt": 0.80 / 1_000_000, "completion": 4.00 / 1_000_000},
    "default": {"prompt": 3.00 / 1_000_000, "completion": 15.00 / 1_000_000}
}

class AnthropicProvider(ProviderAdapter):
    provider_name: str = "anthropic"

    def __init__(self, api_key: str):
        self.api_key = api_key.strip() if api_key else ""
        self.base_url = "https://api.anthropic.com/v1"

    def _get_headers(self) -> dict:
        return {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json"
        }

    def _calculate_cost(self, model: str, prompt_tokens: int, completion_tokens: int) -> float:
        rates = ANTHROPIC_PRICING["default"]
        for key, rate in ANTHROPIC_PRICING.items():
            if key in model.lower():
                rates = rate
                break
        return round((prompt_tokens * rates["prompt"]) + (completion_tokens * rates["completion"]), 6)

    async def test_connection(self) -> Tuple[bool, str, List[str]]:
        if not self.api_key:
            return False, "Anthropic Claude API key is missing or not configured.", []
        
        try:
            # Query models endpoint
            async with httpx.AsyncClient(timeout=8.0) as client:
                res = await client.get(f"{self.base_url}/models", headers=self._get_headers())
                if res.status_code == 200:
                    data = res.json()
                    models = [m["id"] for m in data.get("data", [])]
                    models.sort()
                    return True, f"Connected to Anthropic ({len(models)} models available)", models
                elif res.status_code == 401:
                    return False, "Invalid Anthropic API key (HTTP 401).", []
                return False, f"Anthropic returned HTTP {res.status_code}: {res.text[:120]}", []
        except Exception as e:
            return False, f"Anthropic connection error: {str(e)}", []

    async def list_models(self) -> List[str]:
        success, _, models = await self.test_connection()
        return models if success else ["claude-3-5-sonnet-20241022", "claude-3-5-haiku-20241022"]

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        model: Optional[str] = None,
        temperature: float = 0.2,
        timeout_seconds: int = 60
    ) -> GenerationResult:
        chosen_model = model or "claude-3-5-sonnet-20241022"
        start_time = time.time()
        
        payload = {
            "model": chosen_model,
            "max_tokens": 4096,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature
        }
        if system_prompt:
            payload["system"] = system_prompt
        
        try:
            async with httpx.AsyncClient(timeout=float(timeout_seconds)) as client:
                res = await client.post(f"{self.base_url}/messages", headers=self._get_headers(), json=payload)
                duration_ms = int((time.time() - start_time) * 1000)
                
                if res.status_code != 200:
                    return GenerationResult(
                        success=False,
                        error=f"Anthropic error HTTP {res.status_code}: {res.text[:200]}",
                        model=chosen_model,
                        provider=self.provider_name,
                        duration_ms=duration_ms
                    )
                
                data = res.json()
                content_blocks = data.get("content", [])
                text = "".join([b.get("text", "") for b in content_blocks if b.get("type") == "text"])
                
                usage_raw = data.get("usage", {})
                prompt_tokens = usage_raw.get("input_tokens", len(prompt) // 4)
                comp_tokens = usage_raw.get("output_tokens", len(text) // 4)
                cost = self._calculate_cost(chosen_model, prompt_tokens, comp_tokens)
                
                return GenerationResult(
                    content=text,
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
                error=f"Anthropic call failed: {str(e)}",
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
        chosen_model = model or "claude-3-5-sonnet-20241022"
        start_time = time.time()
        
        schema_json = schema.model_json_schema()
        instructed_system = (
            f"{system_prompt or ''}\n\n"
            f"You MUST respond ONLY with valid JSON strictly conforming to this schema:\n"
            f"{json.dumps(schema_json, indent=2)}\n"
            f"Do not include any explanation or markdown formatting."
        )
        
        payload = {
            "model": chosen_model,
            "max_tokens": 4096,
            "system": instructed_system,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature
        }
        
        try:
            async with httpx.AsyncClient(timeout=float(timeout_seconds)) as client:
                res = await client.post(f"{self.base_url}/messages", headers=self._get_headers(), json=payload)
                duration_ms = int((time.time() - start_time) * 1000)
                
                if res.status_code != 200:
                    return GenerationResult(
                        success=False,
                        error=f"Anthropic error HTTP {res.status_code}: {res.text[:200]}",
                        model=chosen_model,
                        provider=self.provider_name,
                        duration_ms=duration_ms
                    )
                
                data = res.json()
                content_blocks = data.get("content", [])
                text = "".join([b.get("text", "") for b in content_blocks if b.get("type") == "text"]).strip()
                
                usage_raw = data.get("usage", {})
                prompt_tokens = usage_raw.get("input_tokens", len(prompt) // 4)
                comp_tokens = usage_raw.get("output_tokens", len(text) // 4)
                cost = self._calculate_cost(chosen_model, prompt_tokens, comp_tokens)
                
                try:
                    parsed_dict = json.loads(text)
                    validated = schema.model_validate(parsed_dict)
                    return GenerationResult(
                        content=text,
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
                        content=text,
                        success=False,
                        error=f"Anthropic structured validation failed: {str(parse_err)}",
                        model=chosen_model,
                        provider=self.provider_name,
                        duration_ms=duration_ms
                    )
        except Exception as e:
            return GenerationResult(
                success=False,
                error=f"Anthropic call failed: {str(e)}",
                model=chosen_model,
                provider=self.provider_name,
                duration_ms=int((time.time() - start_time) * 1000)
            )
