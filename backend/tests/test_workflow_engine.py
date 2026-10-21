import pytest
from app.workflows.models import WorkflowDefinition, AgentNode, Edge
from app.workflows.graph_validator import validate_workflow_graph, WorkflowGraphError
from app.workflows.templates import get_collaborative_team_template
from app.workflows.engine import WorkflowEngine
from app.database import repository

def test_collaborative_team_dag_validation():
    tpl = get_collaborative_team_template(default_provider="mock")
    levels = validate_workflow_graph(tpl)
    assert len(levels) >= 3
    # First level should only have node_analyst
    assert levels[0] == ["node_analyst"]
    # Last level should contain node_synthesizer
    assert "node_synthesizer" in levels[-1]

def test_cycle_detection():
    cyclic_wf = WorkflowDefinition(
        title="Cyclic",
        nodes=[
            AgentNode(id="a", name="A", role="builder", dependencies=["b"]),
            AgentNode(id="b", name="B", role="builder", dependencies=["a"])
        ],
        edges=[Edge(id="e1", source="a", target="b"), Edge(id="e2", source="b", target="a")]
    )
    with pytest.raises(WorkflowGraphError, match="cycle"):
        validate_workflow_graph(cyclic_wf)

@pytest.mark.asyncio
async def test_workflow_engine_execution(db_session):
    user = await repository.get_or_create_user(db_session, "test_user_wf")
    tpl = get_collaborative_team_template(default_provider="mock")
    
    run = await repository.create_workflow_run(
        session=db_session,
        user_id=user.id,
        prompt="Explain quantum computing simply",
        task_type="learning"
    )
    
    engine = WorkflowEngine(session=db_session, user_id=user.id)
    completed_run = await engine.execute_workflow(run, tpl)
    
    assert completed_run.status == "completed"
    assert completed_run.final_result != ""
    assert completed_run.total_prompt_tokens > 0
