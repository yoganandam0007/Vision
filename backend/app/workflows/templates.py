from typing import List, Dict, Any
from app.workflows.models import WorkflowDefinition, AgentNode, Edge

def get_collaborative_team_template(default_provider: str = "ollama", default_model: str = "default") -> WorkflowDefinition:
    """Returns the ready-to-use 4-agent Collaborative AI Team template."""
    return WorkflowDefinition(
        id="tpl_collaborative_team",
        title="Collaborative AI Team",
        description="Analyst plans the task, Builder implements the work, Reviewer evaluates quality, and Synthesizer produces the final result.",
        task_type="general",
        nodes=[
            AgentNode(
                id="node_analyst",
                name="Analyst",
                provider=default_provider,
                model=default_model,
                role="analyst",
                instructions="Analyze the user request, break it down into explicit requirements, subtasks, constraints, and an evidence-based plan.",
                execution_mode="parallel",
                dependencies=[]
            ),
            AgentNode(
                id="node_builder",
                name="Builder",
                provider=default_provider,
                model=default_model,
                role="builder",
                instructions="Execute the main work based on the Analyst's plan. Provide complete, high-quality output and document key decisions.",
                execution_mode="dependency",
                dependencies=["node_analyst"]
            ),
            AgentNode(
                id="node_reviewer",
                name="Reviewer",
                provider=default_provider,
                model=default_model,
                role="reviewer",
                instructions="Independently review the Builder's work against requirements. Detect errors, omissions, and recommend improvements.",
                execution_mode="review",
                dependencies=["node_builder"]
            ),
            AgentNode(
                id="node_synthesizer",
                name="Synthesizer",
                provider=default_provider,
                model=default_model,
                role="synthesizer",
                instructions="Combine findings into a unified, user-facing response. Resolve contradictions, preserve legitimate disagreements, and highlight limitations.",
                execution_mode="synthesis",
                dependencies=["node_analyst", "node_builder", "node_reviewer"]
            )
        ],
        edges=[
            Edge(id="e1", source="node_analyst", target="node_builder"),
            Edge(id="e2", source="node_builder", target="node_reviewer"),
            Edge(id="e3", source="node_reviewer", target="node_synthesizer"),
            Edge(id="e4", source="node_analyst", target="node_synthesizer"),
        ]
    )

def get_research_team_template(default_provider: str = "ollama", default_model: str = "default") -> WorkflowDefinition:
    return WorkflowDefinition(
        id="tpl_research_team",
        title="Research & Evidence Synthesis",
        description="Structured multi-perspective research workflow with claim checking and evidence synthesis.",
        task_type="research",
        nodes=[
            AgentNode(
                id="node_res_lead",
                name="Research Lead",
                provider=default_provider,
                model=default_model,
                role="analyst",
                instructions="Formulate key research questions, identify hypothesis dimensions, and outline criteria for evidence evaluation.",
                execution_mode="parallel",
                dependencies=[]
            ),
            AgentNode(
                id="node_res_gather",
                name="Evidence Gatherer",
                provider=default_provider,
                model=default_model,
                role="builder",
                instructions="Gather arguments, factual data points, and counter-perspectives for each research question.",
                execution_mode="dependency",
                dependencies=["node_res_lead"]
            ),
            AgentNode(
                id="node_res_critic",
                name="Fact & Logic Critic",
                provider=default_provider,
                model=default_model,
                role="reviewer",
                instructions="Verify logical consistency, detect unverified claims or cognitive biases, and rate evidence confidence.",
                execution_mode="review",
                dependencies=["node_res_gather"]
            ),
            AgentNode(
                id="node_res_synth",
                name="Report Synthesizer",
                provider=default_provider,
                model=default_model,
                role="synthesizer",
                instructions="Compile a comprehensive executive research report with clear citations, verified points, and open uncertainties.",
                execution_mode="synthesis",
                dependencies=["node_res_lead", "node_res_gather", "node_res_critic"]
            )
        ],
        edges=[
            Edge(id="re1", source="node_res_lead", target="node_res_gather"),
            Edge(id="re2", source="node_res_gather", target="node_res_critic"),
            Edge(id="re3", source="node_res_critic", target="node_res_synth"),
        ]
    )

def get_writing_team_template(default_provider: str = "ollama", default_model: str = "default") -> WorkflowDefinition:
    return WorkflowDefinition(
        id="tpl_writing_team",
        title="Publication & Writing Studio",
        description="Editorial pipeline with outline planning, drafting, copy-editing, and polish.",
        task_type="writing",
        nodes=[
            AgentNode(
                id="node_write_outline",
                name="Editorial Architect",
                provider=default_provider,
                model=default_model,
                role="analyst",
                instructions="Structure narrative arc, key themes, headings, target audience tone, and core takeaways.",
                execution_mode="parallel",
                dependencies=[]
            ),
            AgentNode(
                id="node_write_draft",
                name="Primary Writer",
                provider=default_provider,
                model=default_model,
                role="builder",
                instructions="Produce a rich, engaging draft following the structure with vivid examples and clear prose.",
                execution_mode="dependency",
                dependencies=["node_write_outline"]
            ),
            AgentNode(
                id="node_write_edit",
                name="Senior Editor",
                provider=default_provider,
                model=default_model,
                role="reviewer",
                instructions="Refine flow, remove fluff, sharpen headlines, and ensure professional polish.",
                execution_mode="review",
                dependencies=["node_write_draft"]
            )
        ],
        edges=[
            Edge(id="we1", source="node_write_outline", target="node_write_draft"),
            Edge(id="we2", source="node_write_draft", target="node_write_edit"),
        ]
    )

def get_all_templates(default_provider: str = "ollama", default_model: str = "default") -> List[WorkflowDefinition]:
    return [
        get_collaborative_team_template(default_provider, default_model),
        get_research_team_template(default_provider, default_model),
        get_writing_team_template(default_provider, default_model),
    ]
