from typing import Optional
from pydantic import BaseModel, Field
from app.providers.base import ProviderAdapter
from app.sandbox.docker_runner import SandboxResult

class DebuggerResult(BaseModel):
    failure_category: str = Field(description="Category: assertion_failure, syntax_error, timeout, or infrastructure_error")
    is_infra_error: bool = Field(description="True if failure was due to Docker/system environment rather than code")
    why_patch_failed: str = Field(description="Clear explanation of why the proposed patch failed tests")
    recommended_revision: str = Field(description="Specific actionable recommendations for the Coder agent's next attempt")

class DebuggerAgent:
    @classmethod
    async def diagnose_failure(
        cls,
        provider: ProviderAdapter,
        failed_patch: str,
        test_result: SandboxResult,
        model: Optional[str] = None
    ) -> DebuggerResult:
        if test_result.infra_error:
            return DebuggerResult(
                failure_category="infrastructure_error",
                is_infra_error=True,
                why_patch_failed="Sandbox execution environment error (Docker unavailable or timed out).",
                recommended_revision="Fix the sandbox infrastructure before modifying code."
            )
            
        prompt = (
            f"You are the DEBUGGER Agent in an autonomous debugging platform.\n\n"
            f"A proposed patch was applied and tests were executed, but tests FAILED.\n\n"
            f"APPLIED PATCH:\n{failed_patch}\n\n"
            f"TEST RUNNER OUTPUT:\n"
            f"Exit Code: {test_result.exit_code}\n"
            f"Stdout:\n{test_result.stdout[:2000]}\n"
            f"Stderr:\n{test_result.stderr[:2000]}\n\n"
            f"YOUR TASK:\n"
            f"1. Determine why the test failed (assertion error, syntax error, missing import, edge case).\n"
            f"2. Explain why the previous patch was insufficient or incorrect.\n"
            f"3. Provide clear, precise advice for the Coder agent to fix this on the next attempt."
        )
        
        gen_res = await provider.generate_structured(
            prompt=prompt,
            schema=DebuggerResult,
            system_prompt="You are a senior debugging engineer diagnosing pytest test failures.",
            model=model,
            timeout_seconds=45
        )
        
        if gen_res.success and gen_res.structured_data:
            return DebuggerResult.model_validate(gen_res.structured_data)
            
        return DebuggerResult(
            failure_category="assertion_failure",
            is_infra_error=False,
            why_patch_failed=test_result.stderr[:200] or "Tests failed assertion.",
            recommended_revision="Adjust edge case handling in the patch."
        )
