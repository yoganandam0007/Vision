import time
import json
import httpx
from typing import Optional, List, Tuple, Type
from pydantic import BaseModel
from app.providers.base import ProviderAdapter, GenerationResult, TokenUsage

GEMINI_PRICING = {
    "gemini-1.5-flash": {"prompt": 0.075 / 1_000_000, "completion": 0.30 / 1_000_000},
    "gemini-2.0-flash": {"prompt": 0.10 / 1_000_000, "completion": 0.40 / 1_000_000},
    "gemini-1.5-pro": {"prompt": 1.25 / 1_000_000, "completion": 5.00 / 1_000_000},
    "default": {"prompt": 0.10 / 1_000_000, "completion": 0.40 / 1_000_000}
}

class GeminiProvider(ProviderAdapter):
    provider_name: str = "gemini"

    def __init__(self, api_key: str):
        self.api_key = api_key.strip() if api_key else ""
        self.base_url = "https://generativelanguage.googleapis.com/v1beta"

    def _calculate_cost(self, model: str, prompt_tokens: int, completion_tokens: int) -> float:
        # Match model family
        rates = GEMINI_PRICING["default"]
        for key, rate in GEMINI_PRICING.items():
            if key in model.lower():
                rates = rate
                break
        return round((prompt_tokens * rates["prompt"]) + (completion_tokens * rates["completion"]), 6)

    async def test_connection(self) -> Tuple[bool, str, List[str]]:
        if not self.api_key:
            return False, "Google Gemini API key is missing or not configured.", []
        
        try:
            url = f"{self.base_url}/models?key={self.api_key}"
            async with httpx.AsyncClient(timeout=8.0) as client:
                res = await client.get(url)
                if res.status_code == 200:
                    data = res.json()
                    raw_models = [m.get("name", "").replace("models/", "") for m in data.get("models", [])]
                    models = [m for m in raw_models if "gemini" in m.lower() and "vision" not in m.lower()]
                    models.sort()
                    return True, f"Connected to Google Gemini ({len(models)} models available)", models
                elif res.status_code == 400 or res.status_code == 403:
                    return False, f"Invalid Gemini API key (HTTP {res.status_code}). Check Google AI Studio credentials.", []
                return False, f"Gemini returned HTTP {res.status_code}: {res.text[:120]}", []
        except Exception as e:
            return False, f"Gemini connection error: {str(e)}", []

    async def list_models(self) -> List[str]:
        success, _, models = await self.test_connection()
        return models if success else ["gemini-1.5-flash", "gemini-2.0-flash", "gemini-1.5-pro"]

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        model: Optional[str] = None,
        temperature: float = 0.2,
        timeout_seconds: int = 60
    ) -> GenerationResult:
        chosen_model = model or "gemini-1.5-flash"
        start_time = time.time()
        
        url = f"{self.base_url}/models/{chosen_model}:generateContent?key={self.api_key}"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": temperature}
        }
        if system_prompt:
            payload["systemInstruction"] = {"parts": [{"text": system_prompt}]}
        
        try:
            async with httpx.AsyncClient(timeout=float(timeout_seconds)) as client:
                res = await client.post(url, json=payload)
                duration_ms = int((time.time() - start_time) * 1000)
                
                if res.status_code != 200:
                    return GenerationResult(
                        success=False,
                        error=f"Gemini error HTTP {res.status_code}: {res.text[:200]}",
                        model=chosen_model,
                        provider=self.provider_name,
                        duration_ms=duration_ms
                    )
                
                data = res.json()
                candidates = data.get("candidates", [])
                if not candidates:
                    return GenerationResult(
                        success=False,
                        error="No generation candidates returned from Gemini",
                        model=chosen_model,
                        provider=self.provider_name,
                        duration_ms=duration_ms
                    )
                
                parts = candidates[0].get("content", {}).get("parts", [])
                content = "".join([p.get("text", "") for p in parts])
                
                meta = data.get("usageMetadata", {})
                prompt_tokens = meta.get("promptTokenCount", len(prompt) // 4)
                comp_tokens = meta.get("candidatesTokenCount", len(content) // 4)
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
                error=f"Gemini request failed: {str(e)}",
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
        chosen_model = model or "gemini-1.5-flash"
        start_time = time.time()
        
        schema_json = schema.model_json_schema()
        url = f"{self.base_url}/models/{chosen_model}:generateContent?key={self.api_key}"
        
        instructed_system = (
            f"{system_prompt or ''}\n\n"
            f"You MUST output valid JSON matching this schema:\n"
            f"{json.dumps(schema_json, indent=2)}\n"
            f"Respond with JSON only, without markdown fences."
        )
        
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "systemInstruction": {"parts": [{"text": instructed_system}]},
            "generationConfig": {
                "temperature": temperature,
                "responseMimeType": "application/json"
            }
        }
        
        try:
            async with httpx.AsyncClient(timeout=float(timeout_seconds)) as client:
                res = await client.post(url, json=payload)
                duration_ms = int((time.time() - start_time) * 1000)
                
                if res.status_code != 200:
                    return GenerationResult(
                        success=False,
                        error=f"Gemini error HTTP {res.status_code}: {res.text[:200]}",
                        model=chosen_model,
                        provider=self.provider_name,
                        duration_ms=duration_ms
                    )
                
                data = res.json()
                candidates = data.get("candidates", [])
                if not candidates:
                    return GenerationResult(
                        success=False,
                        error="No output candidates from Gemini",
                        model=chosen_model,
                        provider=self.provider_name,
                        duration_ms=duration_ms
                    )
                
                parts = candidates[0].get("content", {}).get("parts", [])
                raw_content = "".join([p.get("text", "") for p in parts]).strip()
                
                meta = data.get("usageMetadata", {})
                prompt_tokens = meta.get("promptTokenCount", len(prompt) // 4)
                comp_tokens = meta.get("candidatesTokenCount", len(raw_content) // 4)
                cost = self._calculate_cost(chosen_model, prompt_tokens, comp_tokens)
                
                try:
                    parsed_dict = json.loads(raw_content)
                    validated = schema.model_validate(parsed_dict)
                    return GenerationResult(
                        content=raw_content,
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
                        content=raw_content,
                        success=False,
                        error=f"Gemini structured output failed schema validation: {str(parse_err)}",
                        model=chosen_model,
                        provider=self.provider_name,
                        duration_ms=duration_ms
                    )
        except Exception as e:
            return GenerationResult(
                success=False,
                error=f"Gemini call failed: {str(e)}",
                model=chosen_model,
                provider=self.provider_name,
                duration_ms=int((time.time() - start_time) * 1000)
            )
