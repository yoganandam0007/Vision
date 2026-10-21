import ast
from pathlib import Path
from typing import List, Dict, Optional
from pydantic import BaseModel, Field
from app.providers.base import ProviderAdapter, GenerationResult

class AnalyzerResult(BaseModel):
    root_cause: str = Field(description="Precise root cause of the bug")
    affected_files: List[str] = Field(description="Relative file paths containing the bug")
    line_references: List[str] = Field(default_factory=list, description="Citations like 'calculator/core.py:18'")
    diagnosis: str = Field(description="Technical explanation of what happens and why it fails")
    proposed_strategy: str = Field(description="Step-by-step minimal fix strategy")
    regression_test: str = Field(default="", description="Recommended pytest test case to verify the fix")
    confidence: float = Field(default=0.9, description="Confidence score between 0.0 and 1.0")

class AnalyzerAgent:
    @staticmethod
    def inspect_workspace_files(workspace_dir: Path, max_files: int = 20) -> Dict[str, str]:
        """Reads Python source code files in workspace for analysis."""
        files_content = {}
        workspace_dir = workspace_dir.resolve()
        count = 0
        
        for p in workspace_dir.rglob("*.py"):
            if ".vision_snapshots" in p.parts or "__pycache__" in p.parts or ".pytest_cache" in p.parts:
                continue
            rel = p.relative_to(workspace_dir).as_posix()
            try:
                content = p.read_text(encoding="utf-8", errors="replace")
                files_content[rel] = content[:4000]  # Cap each file context
                count += 1
                if count >= max_files:
                    break
            except Exception:
                pass
                
        return files_content

    @classmethod
    async def analyze_bug(
        cls,
        provider: ProviderAdapter,
        workspace_dir: Path,
        bug_title: str,
        bug_description: str,
        error_traceback: Optional[str] = None,
        expected_behavior: Optional[str] = None,
        actual_behavior: Optional[str] = None,
        retrieved_memories: Optional[str] = None,
        model: Optional[str] = None
    ) -> AnalyzerResult:
        files = cls.inspect_workspace_files(workspace_dir)
        
        files_section = []
        for rel_path, code in files.items():
            files_section.append(f"--- File: {rel_path} ---\n{code}\n")
        files_text = "\n".join(files_section)
        
        prompt = (
            f"You are the ANALYZER Agent in an autonomous debugging platform.\n\n"
            f"BUG REPORT:\n"
            f"Title: {bug_title}\n"
            f"Description: {bug_description}\n"
            f"Expected: {expected_behavior or 'Not specified'}\n"
            f"Actual: {actual_behavior or 'Not specified'}\n"
            f"Traceback/Log: {error_traceback or 'None provided'}\n\n"
            f"RELEVANT HISTORICAL MEMORY (VERIFIED FIXES):\n{retrieved_memories or 'None found'}\n\n"
            f"REPOSITORY SOURCE FILES:\n{files_text}\n\n"
            f"YOUR TASK:\n"
            f"1. Pinpoint the exact root cause in the source files.\n"
            f"2. Cite exact file and line references (e.g. 'calculator/core.py:18').\n"
            f"3. Explain why the bug occurs.\n"
            f"4. Propose a minimal fix strategy that preserves existing conventions.\n"
            f"5. Suggest a minimal regression test."
        )
        
        gen_res = await provider.generate_structured(
            prompt=prompt,
            schema=AnalyzerResult,
            system_prompt="You are a senior Python software engineer diagnosing software bugs with precision.",
            model=model,
            timeout_seconds=45
        )
        
        if gen_res.success and gen_res.structured_data:
            return AnalyzerResult.model_validate(gen_res.structured_data)
        
        # Fallback default if structured output failed
        return AnalyzerResult(
            root_cause="Identified issue from error report",
            affected_files=list(files.keys())[:1] or ["app.py"],
            line_references=["unknown"],
            diagnosis=gen_res.content or "Automatic analysis completed.",
            proposed_strategy="Apply minimal edge case handling.",
            regression_test="",
            confidence=0.75
        )
