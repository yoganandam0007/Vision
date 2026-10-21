import asyncio
import time
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from app.providers.registry import ProviderRegistry
from app.database import repository

class ModelTarget(BaseModel):
    provider: str
    model: str

class CompareResult(BaseModel):
    prompt: str
    results: List[Dict[str, Any]]
    synthesized_best: Optional[str] = None
    total_duration_ms: int = 0

class CompareService:
    @staticmethod
    async def run_comparison(
        session: AsyncSession,
        user_id: str,
        prompt: str,
        targets: List[ModelTarget],
        system_prompt: Optional[str] = None
    ) -> CompareResult:
        """
        Dispatches a single user prompt concurrently to 2 or 3 models.
        Returns the side-by-side responses with duration, token counts, and costs.
        """
        start_time = time.time()
        
        async def _query_single_model(target: ModelTarget) -> Dict[str, Any]:
            m_start = time.time()
            provider = await ProviderRegistry.get_provider(session, user_id, target.provider)
            res = await provider.generate(
                prompt=prompt,
                system_prompt=system_prompt,
                model=target.model,
                timeout_seconds=45
            )
            m_duration = int((time.time() - m_start) * 1000)
            
            # Record usage in database
            if res.success:
                await repository.record_usage(
                    session=session,
                    user_id=user_id,
                    provider=target.provider,
                    model=target.model,
                    prompt_tokens=res.usage.prompt_tokens,
                    completion_tokens=res.usage.completion_tokens,
                    estimated_cost=res.usage.estimated_cost_usd,
                    task_type="compare_ais"
                )
            
            return {
                "provider": target.provider,
                "model": target.model,
                "success": res.success,
                "content": res.content,
                "error": res.error,
                "duration_ms": m_duration,
                "prompt_tokens": res.usage.prompt_tokens,
                "completion_tokens": res.usage.completion_tokens,
                "estimated_cost_usd": res.usage.estimated_cost_usd
            }
        
        # Run all comparisons in parallel
        tasks = [_query_single_model(t) for t in targets]
        model_results = await asyncio.gather(*tasks, return_exceptions=False)
        total_duration = int((time.time() - start_time) * 1000)
        
        return CompareResult(
            prompt=prompt,
            results=model_results,
            total_duration_ms=total_duration
        )
