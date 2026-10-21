from typing import Optional, List, Dict, Any, Literal
from pydantic import BaseModel, Field

ExecutionMode = Literal[
    "parallel",
    "sequential",
    "dependency",
    "review",
    "synthesis",
    "human_approval"
]

class AgentNode(BaseModel):
    id: str
    name: str
    provider: str = "ollama"  # openai, gemini, anthropic, ollama, mock
    model: str = "default"
    role: str = "builder"      # analyst, builder, reviewer, synthesizer, custom
    instructions: str = ""
    execution_mode: ExecutionMode = "parallel"
    dependencies: List[str] = Field(default_factory=list)
    timeout_seconds: int = 60
    max_output_tokens: int = 4096

class Edge(BaseModel):
    id: str
    source: str
    target: str

class WorkflowDefinition(BaseModel):
    id: Optional[str] = None
    title: str
    description: Optional[str] = None
    task_type: str = "general"
    nodes: List[AgentNode]
    edges: List[Edge] = Field(default_factory=list)

# Structured Output Schemas for Multi-AI Team
class AnalystOutput(BaseModel):
    task_summary: str = Field(description="Clear summary of the user's objective")
    requirements: List[str] = Field(default_factory=list, description="Explicit and implicit requirements")
    constraints: List[str] = Field(default_factory=list, description="Constraints, boundaries, and limitations")
    subtasks: List[str] = Field(default_factory=list, description="Logical decomposition into subtasks")
    execution_plan: List[str] = Field(default_factory=list, description="Step-by-step implementation strategy")
    uncertainties: List[str] = Field(default_factory=list, description="Uncertainties or assumptions to verify")

class BuilderOutput(BaseModel):
    work_content: str = Field(description="The primary work completed (code, essay, report, analysis)")
    key_decisions: List[str] = Field(default_factory=list, description="Key design or technical decisions made")
    assumptions: List[str] = Field(default_factory=list, description="Assumptions made during implementation")
    supporting_evidence: List[str] = Field(default_factory=list, description="Supporting citations or facts")

class ReviewerOutput(BaseModel):
    overall_assessment: str = Field(description="Concise evaluation of the Builder's work")
    strengths: List[str] = Field(default_factory=list, description="Strong points of the work")
    errors_detected: List[str] = Field(default_factory=list, description="Logical, factual, or code errors")
    missing_requirements: List[str] = Field(default_factory=list, description="Requirements from Analyst plan not satisfied")
    recommended_corrections: List[str] = Field(default_factory=list, description="Actionable corrections recommended")
    severity: str = Field(default="minor", description="Severity: none, minor, moderate, critical")

class SynthesizerOutput(BaseModel):
    final_response: str = Field(description="Comprehensive final response incorporating all contributions")
    consensus_points: List[str] = Field(default_factory=list, description="Agreed facts across all models")
    resolved_contradictions: List[str] = Field(default_factory=list, description="Disagreements analyzed and resolved")
    unresolved_disagreements: List[str] = Field(default_factory=list, description="Important remaining disagreements preserved")
    limitations: List[str] = Field(default_factory=list, description="Limitations and recommended next steps")
