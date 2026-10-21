import asyncio
import time
import json
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional, Callable
from sqlalchemy.ext.asyncio import AsyncSession
from app.workflows.models import (
    WorkflowDefinition, AgentNode, AnalystOutput, BuilderOutput, ReviewerOutput, SynthesizerOutput
)
from app.workflows.graph_validator import validate_workflow_graph
from app.workflows.synthesizer import synthesize_workflow_outputs
from app.providers.registry import ProviderRegistry
from app.database import repository, models

ROLE_SCHEMA_MAP = {
    "analyst": AnalystOutput,
    "builder": BuilderOutput,
    "reviewer": ReviewerOutput,
    "synthesizer": SynthesizerOutput
}

class WorkflowEngine:
    def __init__(self, session: AsyncSession, user_id: str):
        self.session = session
        self.user_id = user_id

    async def execute_workflow(
        self,
        workflow_run: models.WorkflowRun,
        workflow_def: WorkflowDefinition,
        progress_callback: Optional[Callable[[str, Dict[str, Any]], None]] = None
    ) -> models.WorkflowRun:
        """
        Executes a multi-AI workflow deterministically level by level.
        Parallel agents within each level run concurrently via asyncio.gather.
        """
        levels = validate_workflow_graph(workflow_def)
        node_map: Dict[str, AgentNode] = {n.id: n for n in workflow_def.nodes}
        
        agent_outputs: Dict[str, Dict[str, Any]] = {}
        total_p_tokens = 0
        total_c_tokens = 0
        total_cost = 0.0

        workflow_run.status = "running"
        await self.session.commit()

        try:
            for level_idx, level_nodes in enumerate(levels):
                # Run all nodes in the current level concurrently
                tasks = [
                    self._execute_agent_node(
                        workflow_run=workflow_run,
                        node=node_map[nid],
                        upstream_outputs=agent_outputs,
                        original_prompt=workflow_run.prompt,
                        progress_callback=progress_callback
                    )
                    for nid in level_nodes
                ]
                
                results = await asyncio.gather(*tasks, return_exceptions=True)
                
                for nid, res in zip(level_nodes, results):
                    if isinstance(res, Exception):
                        # Node failed with exception
                        agent_outputs[nid] = {
                            "name": node_map[nid].name,
                            "role": node_map[nid].role,
                            "content": f"Agent execution failed: {str(res)}",
                            "success": False
                        }
                    else:
                        agent_outputs[nid] = res
                        total_p_tokens += res.get("prompt_tokens", 0)
                        total_c_tokens += res.get("completion_tokens", 0)
                        total_cost += res.get("cost", 0.0)

            # Determine final output: synthesizer output if present, or last completed node
            final_content = ""
            for nid, out in agent_outputs.items():
                if out.get("role") == "synthesizer" and out.get("success"):
                    final_content = out.get("content", "")
                    break
            
            if not final_content and agent_outputs:
                last_nid = list(agent_outputs.keys())[-1]
                final_content = agent_outputs[last_nid].get("content", "")

            workflow_run.status = "completed"
            workflow_run.final_result = final_content
            workflow_run.total_prompt_tokens = total_p_tokens
            workflow_run.total_completion_tokens = total_c_tokens
            workflow_run.estimated_cost = round(total_cost, 6)
            workflow_run.finished_at = datetime.now(timezone.utc)
            await self.session.commit()
            
            return workflow_run

        except Exception as e:
            workflow_run.status = "failed"
            workflow_run.error_message = str(e)
            workflow_run.finished_at = datetime.now(timezone.utc)
            await self.session.commit()
            raise

    async def _execute_agent_node(
        self,
        workflow_run: models.WorkflowRun,
        node: AgentNode,
        upstream_outputs: Dict[str, Dict[str, Any]],
        original_prompt: str,
        progress_callback: Optional[Callable[[str, Dict[str, Any]], None]] = None
    ) -> Dict[str, Any]:
        """Executes a single agent node, calling its configured provider and saving AgentRun record."""
        # Create or fetch AgentRun record
        agent_run = await repository.create_agent_run(
            session=self.session,
            workflow_run_id=workflow_run.id,
            node_id=node.id,
            agent_name=node.name,
            provider=node.provider,
            model=node.model,
            role=node.role
        )
        
        agent_run.status = "running"
        agent_run.started_at = datetime.now(timezone.utc)
        await self.session.commit()

        if progress_callback:
            progress_callback(node.id, {"status": "running", "name": node.name})

        # Resolve provider
        provider = await ProviderRegistry.get_provider(self.session, self.user_id, node.provider)
        
        # Build prompt with upstream context
        context_parts = [f"USER OBJECTIVE: {original_prompt}\n"]
        if node.instructions:
            context_parts.append(f"ROLE INSTRUCTIONS:\n{node.instructions}\n")
            
        relevant_deps = node.dependencies or list(upstream_outputs.keys())
        if relevant_deps and upstream_outputs:
            context_parts.append("UPSTREAM FINDINGS:")
            for dep_id in relevant_deps:
                if dep_id in upstream_outputs:
                    dep_info = upstream_outputs[dep_id]
                    context_parts.append(f"[{dep_info.get('name', dep_id)} - {dep_info.get('role', 'agent')}]:\n{dep_info.get('content', '')}\n")
                    
        full_prompt = "\n".join(context_parts)
        agent_run.prompt_preview = full_prompt[:500]

        start_t = time.time()
        
        # If node is synthesizer, use specialized synthesizer flow
        if node.role == "synthesizer":
            gen_res = await synthesize_workflow_outputs(
                provider=provider,
                model=node.model,
                original_prompt=original_prompt,
                agent_outputs=upstream_outputs,
                timeout_seconds=node.timeout_seconds
            )
        else:
            # Check if role has a structured schema
            schema_cls = ROLE_SCHEMA_MAP.get(node.role)
            if schema_cls:
                gen_res = await provider.generate_structured(
                    prompt=full_prompt,
                    schema=schema_cls,
                    model=node.model,
                    timeout_seconds=node.timeout_seconds
                )
            else:
                gen_res = await provider.generate(
                    prompt=full_prompt,
                    model=node.model,
                    timeout_seconds=node.timeout_seconds
                )

        duration_ms = int((time.time() - start_t) * 1000)
        
        # Update AgentRun in DB
        agent_run.duration_ms = duration_ms
        agent_run.prompt_tokens = gen_res.usage.prompt_tokens
        agent_run.completion_tokens = gen_res.usage.completion_tokens
        agent_run.finished_at = datetime.now(timezone.utc)
        
        if gen_res.success:
            agent_run.status = "completed"
            agent_run.output_content = gen_res.content
            # Record usage
            await repository.record_usage(
                session=self.session,
                user_id=self.user_id,
                provider=node.provider,
                model=node.model,
                prompt_tokens=gen_res.usage.prompt_tokens,
                completion_tokens=gen_res.usage.completion_tokens,
                estimated_cost=gen_res.usage.estimated_cost_usd,
                task_type=workflow_run.task_type
            )
        else:
            agent_run.status = "failed"
            agent_run.error_message = gen_res.error
            agent_run.output_content = f"Error: {gen_res.error}"

        await self.session.commit()

        if progress_callback:
            progress_callback(node.id, {
                "status": agent_run.status,
                "name": node.name,
                "output": agent_run.output_content[:200]
            })

        return {
            "name": node.name,
            "role": node.role,
            "content": agent_run.output_content or "",
            "success": gen_res.success,
            "prompt_tokens": gen_res.usage.prompt_tokens,
            "completion_tokens": gen_res.usage.completion_tokens,
            "cost": gen_res.usage.estimated_cost_usd
        }
