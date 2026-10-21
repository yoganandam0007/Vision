from pathlib import Path
from typing import List, Dict, Optional
from pydantic import BaseModel, Field
from app.providers.base import ProviderAdapter
from app.agents.analyzer import AnalyzerResult

class CoderResult(BaseModel):
    diff_content: str = Field(description="Strict unified diff starting with '--- a/...' and '+++ b/...'")
    explanation: str = Field(description="Clear explanation of the changes made and why")
    target_files: List[str] = Field(description="List of files modified by this patch")

class CoderAgent:
    @classmethod
    async def propose_patch(
        cls,
        provider: ProviderAdapter,
        workspace_dir: Path,
        analysis: AnalyzerResult,
        previous_failed_patch: Optional[str] = None,
        debugger_advice: Optional[str] = None,
        model: Optional[str] = None
    ) -> CoderResult:
        # Read the affected file contents
        files_section = []
        for rel in analysis.affected_files:
            file_path = workspace_dir / rel
            if file_path.exists():
                code = file_path.read_text(encoding="utf-8", errors="replace")
                files_section.append(f"--- a/{rel}\n+++ b/{rel}\nCURRENT FILE CONTENT:\n{code}\n")
                
        files_text = "\n".join(files_section)
        
        debug_section = ""
        if previous_failed_patch and debugger_advice:
            debug_section = (
                f"\nPREVIOUS FAILED ATTEMPT INFO:\n"
                f"Failed Patch:\n{previous_failed_patch}\n\n"
                f"Debugger Feedback & Advice:\n{debugger_advice}\n"
                f"IMPORTANT: Do NOT repeat the previous mistake. Adopt the debugger's suggested revision.\n"
            )
        
        prompt = (
            f"You are the CODER Agent in an autonomous debugging platform.\n\n"
            f"ROOT CAUSE DIAGNOSIS:\n{analysis.root_cause}\n"
            f"STRATEGY:\n{analysis.proposed_strategy}\n"
            f"{debug_section}\n"
            f"SOURCE CODE OF AFFECTED FILES:\n{files_text}\n\n"
            f"RULES FOR YOUR PATCH:\n"
            f"1. Generate a valid, clean UNIFIED DIFF.\n"
            f"2. Use standard unified diff format:\n"
            f"   --- a/path/to/file.py\n"
            f"   +++ b/path/to/file.py\n"
            f"   @@ -line,len +line,len @@\n"
            f"3. Make minimal, surgical changes. Do not reformat untouched code.\n"
            f"4. Fix the exact root cause without breaking existing features.\n"
            f"5. Return your patch inside the 'diff_content' field."
        )
        
        gen_res = await provider.generate_structured(
            prompt=prompt,
            schema=CoderResult,
            system_prompt="You are a senior code author producing minimal, precise unified diff patches.",
            model=model,
            timeout_seconds=45
        )
        
        if gen_res.success and gen_res.structured_data:
            return CoderResult.model_validate(gen_res.structured_data)
        
        # If model returned text with diff block
        raw_text = gen_res.content
        diff_extracted = raw_text
        if "--- " in raw_text and "+++ " in raw_text:
            start_idx = raw_text.find("--- ")
            diff_extracted = raw_text[start_idx:]
            if "```" in diff_extracted:
                diff_extracted = diff_extracted.split("```")[0]
                
        return CoderResult(
            diff_content=diff_extracted.strip(),
            explanation="Patch proposed based on root cause analysis.",
            target_files=analysis.affected_files
        )
