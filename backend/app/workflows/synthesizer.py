import json
from typing import Dict, Any, List
from app.providers.base import ProviderAdapter, GenerationResult
from app.workflows.models import SynthesizerOutput

async def synthesize_workflow_outputs(
    provider: ProviderAdapter,
    model: str,
    original_prompt: str,
    agent_outputs: Dict[str, Dict[str, Any]],
    timeout_seconds: int = 60
) -> GenerationResult:
    """
    Synthesizes outputs from multiple upstream agents into a cohesive result.
    Preserves disagreements, resolves contradictions with evidence, and structures conclusions.
    """
    upstream_summary = []
    for node_id, data in agent_outputs.items():
        agent_name = data.get("name", node_id)
        role = data.get("role", "agent")
        content = data.get("content", "")
        upstream_summary.append(f"### Output from {agent_name} (Role: {role}):\n{content}\n")
    
    combined_context = "\n".join(upstream_summary)
    
    prompt = (
        f"You are the SYNTHESIZER for a collaborative multi-AI team.\n\n"
        f"ORIGINAL USER TASK:\n{original_prompt}\n\n"
        f"UPSTREAM AGENT FINDINGS & CRITIQUES:\n{combined_context}\n\n"
        f"YOUR RESPONSIBILITIES:\n"
        f"1. Synthesize a comprehensive, high-quality final answer that solves the user's objective.\n"
        f"2. Incorporate reviewer critiques and corrections where valid.\n"
        f"3. Note consensus points where models agree.\n"
        f"4. If upstream models disagree or contradictions exist, analyze them rationally or preserve them honestly.\n"
        f"5. Explicitly state limitations and recommended next steps."
    )
    
    # Try structured generation first
    res = await provider.generate_structured(
        prompt=prompt,
        schema=SynthesizerOutput,
        system_prompt="You are a neutral, objective synthesizer AI combining multi-model intelligence.",
        model=model,
        timeout_seconds=timeout_seconds
    )
    
    # If structured generation was successful, extract the final_response field
    if res.success and res.structured_data:
        final_text = res.structured_data.get("final_response", res.content)
        res.content = final_text
        return res
    
    # Fallback to standard text generation if structured validation encountered an error
    return await provider.generate(
        prompt=prompt,
        system_prompt="You are a neutral, objective synthesizer AI combining multi-model intelligence.",
        model=model,
        timeout_seconds=timeout_seconds
    )
