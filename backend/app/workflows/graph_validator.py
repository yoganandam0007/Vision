from typing import List, Dict, Set
from app.workflows.models import WorkflowDefinition, AgentNode

class WorkflowGraphError(Exception):
    pass

def validate_workflow_graph(workflow: WorkflowDefinition) -> List[List[str]]:
    """
    Validates that a workflow definition forms a valid Directed Acyclic Graph (DAG).
    Returns execution levels: a list of batches of node IDs that can be executed in sequence.
    Raises WorkflowGraphError if cycles, missing nodes, or invalid dependencies are detected.
    """
    nodes = workflow.nodes
    if not nodes:
        raise WorkflowGraphError("Workflow must contain at least one agent node")
    
    if len(nodes) > 12:
        raise WorkflowGraphError("Workflow exceeds maximum limit of 12 agent nodes")
    
    node_map: Dict[str, AgentNode] = {}
    for node in nodes:
        if node.id in node_map:
            raise WorkflowGraphError(f"Duplicate agent node ID detected: {node.id}")
        node_map[node.id] = node
        
    # Build in-degree map and dependency graph
    # Dependencies can come from node.dependencies or workflow.edges
    dependencies: Dict[str, Set[str]] = {n.id: set(n.dependencies) for n in nodes}
    for edge in workflow.edges:
        if edge.target not in node_map:
            raise WorkflowGraphError(f"Edge target node does not exist: {edge.target}")
        if edge.source not in node_map:
            raise WorkflowGraphError(f"Edge source node does not exist: {edge.source}")
        dependencies[edge.target].add(edge.source)
    
    # Check all dependencies exist
    for node_id, deps in dependencies.items():
        for dep in deps:
            if dep not in node_map:
                raise WorkflowGraphError(f"Node '{node_id}' depends on non-existent node '{dep}'")
            if dep == node_id:
                raise WorkflowGraphError(f"Node '{node_id}' cannot depend on itself (self-cycle)")

    # Topological sort (Kahn's algorithm) to detect cycles and determine execution batches
    in_degree: Dict[str, int] = {n.id: len(dependencies[n.id]) for n in nodes}
    levels: List[List[str]] = []
    processed_count = 0
    
    # Graph adjacency: source -> targets
    adj: Dict[str, List[str]] = {n.id: [] for n in nodes}
    for target, deps in dependencies.items():
        for source in deps:
            adj[source].append(target)
            
    current_level = [nid for nid, deg in in_degree.items() if deg == 0]
    
    while current_level:
        levels.append(current_level)
        processed_count += len(current_level)
        next_level = []
        for u in current_level:
            for v in adj[u]:
                in_degree[v] -= 1
                if in_degree[v] == 0:
                    next_level.append(v)
        current_level = next_level

    if processed_count != len(nodes):
        raise WorkflowGraphError("Workflow graph contains a dependency cycle! Cycles are forbidden.")

    return levels
