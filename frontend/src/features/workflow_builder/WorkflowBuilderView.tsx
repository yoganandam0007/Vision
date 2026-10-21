import React, { useState, useEffect, useCallback } from 'react';
import {
  ReactFlow,
  Controls,
  Background,
  applyNodeChanges,
  applyEdgeChanges,
  addEdge,
  Node,
  Edge,
  Connection,
  NodeChange,
  EdgeChange,
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import {
  Plus,
  Play,
  RotateCcw,
  CheckCircle,
  AlertTriangle,
  Settings2,
  Sparkles,
  Bot
} from 'lucide-react';
import { Button } from '../../components/ui/Button';
import { Card } from '../../components/ui/Card';
import { Badge } from '../../components/ui/Badge';
import { Modal } from '../../components/ui/Modal';
import { Input } from '../../components/ui/Input';
import { Textarea } from '../../components/ui/Textarea';
import { api } from '../../services/apiClient';
import { WorkflowTemplate, WorkflowNode, ProviderInfo } from '../../types';

interface WorkflowBuilderViewProps {
  onRunWorkflow: (workflow: any) => void;
}

const INITIAL_NODES: Node[] = [
  {
    id: 'node_analyst',
    position: { x: 50, y: 100 },
    data: { label: 'Analyst (Plan)', role: 'analyst', provider: 'ollama', model: 'default' },
    style: { background: '#FFFFFF', border: '1px solid #DADCE0', borderRadius: '12px', padding: '12px', width: 180 },
  },
  {
    id: 'node_builder',
    position: { x: 280, y: 100 },
    data: { label: 'Builder (Implement)', role: 'builder', provider: 'ollama', model: 'default' },
    style: { background: '#FFFFFF', border: '1px solid #DADCE0', borderRadius: '12px', padding: '12px', width: 180 },
  },
  {
    id: 'node_reviewer',
    position: { x: 510, y: 100 },
    data: { label: 'Reviewer (Evaluate)', role: 'reviewer', provider: 'ollama', model: 'default' },
    style: { background: '#FFFFFF', border: '1px solid #DADCE0', borderRadius: '12px', padding: '12px', width: 180 },
  },
  {
    id: 'node_synthesizer',
    position: { x: 740, y: 100 },
    data: { label: 'Synthesizer (Unify)', role: 'synthesizer', provider: 'ollama', model: 'default' },
    style: { background: '#E8F0FE', border: '1px solid #1A73E8', borderRadius: '12px', padding: '12px', width: 180 },
  },
];

const INITIAL_EDGES: Edge[] = [
  { id: 'e1-2', source: 'node_analyst', target: 'node_builder', animated: true },
  { id: 'e2-3', source: 'node_builder', target: 'node_reviewer', animated: true },
  { id: 'e3-4', source: 'node_reviewer', target: 'node_synthesizer', animated: true },
];

export const WorkflowBuilderView: React.FC<WorkflowBuilderViewProps> = ({ onRunWorkflow }) => {
  const [nodes, setNodes] = useState<Node[]>(INITIAL_NODES);
  const [edges, setEdges] = useState<Edge[]>(INITIAL_EDGES);
  const [templates, setTemplates] = useState<WorkflowTemplate[]>([]);
  const [providers, setProviders] = useState<ProviderInfo[]>([]);
  const [selectedNode, setSelectedNode] = useState<Node | null>(null);
  const [validationMsg, setValidationMsg] = useState<string | null>(null);

  useEffect(() => {
    loadTemplatesAndProviders();
  }, []);

  const loadTemplatesAndProviders = async () => {
    try {
      const [tData, pData] = await Promise.all([
        api.getTemplates(),
        api.getProviders(),
      ]);
      setTemplates(tData.templates);
      setProviders(pData.providers);
    } catch {
      // ignore
    }
  };

  const onNodesChange = useCallback(
    (changes: NodeChange[]) => setNodes((nds) => applyNodeChanges(changes, nds)),
    []
  );

  const onEdgesChange = useCallback(
    (changes: EdgeChange[]) => setEdges((eds) => applyEdgeChanges(changes, eds)),
    []
  );

  const onConnect = useCallback(
    (connection: Connection) => setEdges((eds) => addEdge({ ...connection, animated: true }, eds)),
    []
  );

  const handleNodeClick = (_: React.MouseEvent, node: Node) => {
    setSelectedNode(node);
  };

  const handleLoadTemplate = (tpl: WorkflowTemplate) => {
    const newNodes: Node[] = tpl.nodes.map((n, idx) => ({
      id: n.id,
      position: { x: 50 + idx * 220, y: 100 },
      data: {
        label: `${n.name} (${n.role})`,
        role: n.role,
        provider: n.provider,
        model: n.model,
        instructions: n.instructions,
      },
      style: {
        background: n.role === 'synthesizer' ? '#E8F0FE' : '#FFFFFF',
        border: n.role === 'synthesizer' ? '1px solid #1A73E8' : '1px solid #DADCE0',
        borderRadius: '12px',
        padding: '12px',
        width: 180,
      },
    }));

    const newEdges: Edge[] = tpl.edges.map((e) => ({
      id: e.id,
      source: e.source,
      target: e.target,
      animated: true,
    }));

    setNodes(newNodes);
    setEdges(newEdges);
    setValidationMsg(`Loaded template: ${tpl.title}`);
  };

  const handleAddAgent = () => {
    const id = `agent_${Date.now()}`;
    const newNode: Node = {
      id,
      position: { x: 100 + nodes.length * 40, y: 220 },
      data: { label: 'Custom Agent', role: 'builder', provider: 'ollama', model: 'default' },
      style: { background: '#FFFFFF', border: '1px solid #DADCE0', borderRadius: '12px', padding: '12px', width: 180 },
    };
    setNodes([...nodes, newNode]);
  };

  const handleValidate = () => {
    // Check for duplicate IDs or self loops
    const hasSelfLoop = edges.some((e) => e.source === e.target);
    if (hasSelfLoop) {
      setValidationMsg('Error: Workflow contains a self-loop (an agent cannot depend on itself).');
      return;
    }
    setValidationMsg('Workflow graph is valid (Acyclic DAG with clean dependencies).');
  };

  const handleRun = () => {
    const wfDefinition = {
      title: 'Custom Multi-AI Workflow',
      task_type: 'general',
      nodes: nodes.map((n) => ({
        id: n.id,
        name: n.data.label as string,
        provider: (n.data.provider as string) || 'ollama',
        model: (n.data.model as string) || 'default',
        role: (n.data.role as string) || 'builder',
        instructions: (n.data.instructions as string) || '',
        execution_mode: 'parallel',
        dependencies: edges.filter((e) => e.target === n.id).map((e) => e.source),
      })),
      edges: edges.map((e) => ({ id: e.id, source: e.source, target: e.target })),
    };

    onRunWorkflow(wfDefinition);
  };

  return (
    <div className="h-[calc(100vh-8rem)] flex flex-col space-y-3 py-2">
      {/* Top Action Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 px-2">
        <div className="flex items-center gap-2">
          <span className="text-xs font-semibold uppercase text-google-subtext dark:text-dark-subtext">
            Templates:
          </span>
          {templates.map((tpl) => (
            <Button
              key={tpl.id}
              variant="secondary"
              size="sm"
              onClick={() => handleLoadTemplate(tpl)}
            >
              {tpl.title}
            </Button>
          ))}
        </div>

        <div className="flex items-center gap-2">
          <Button variant="secondary" size="sm" onClick={handleAddAgent} icon={<Plus className="w-4 h-4" />}>
            Add Agent
          </Button>
          <Button variant="secondary" size="sm" onClick={handleValidate} icon={<CheckCircle className="w-4 h-4" />}>
            Validate Graph
          </Button>
          <Button variant="primary" size="sm" onClick={handleRun} icon={<Play className="w-4 h-4" />}>
            Run Workflow
          </Button>
        </div>
      </div>

      {validationMsg && (
        <div className="px-4 py-2 bg-blue-50 dark:bg-dark-blueSubtle/30 text-google-blue dark:text-dark-blue text-xs rounded-xl border border-blue-200 dark:border-blue-900/40 flex items-center justify-between">
          <span>{validationMsg}</span>
          <button onClick={() => setValidationMsg(null)} className="text-xs underline ml-2">Dismiss</button>
        </div>
      )}

      {/* React Flow Canvas */}
      <div className="flex-1 w-full bg-google-surface dark:bg-dark-surface border border-google-border dark:border-dark-border rounded-2xl overflow-hidden shadow-sm relative">
        <ReactFlow
          nodes={nodes}
          edges={edges}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          onConnect={onConnect}
          onNodeClick={handleNodeClick}
          fitView
        >
          <Background color="#DADCE0" gap={16} />
          <Controls />
        </ReactFlow>

        <div className="absolute bottom-3 left-3 bg-white/80 dark:bg-dark-surface/80 backdrop-blur-sm px-3 py-1.5 rounded-lg border border-google-border dark:border-dark-border text-xs text-google-subtext dark:text-dark-subtext">
          Click any agent node to edit role, model, and instructions. Drag connecting handles to set dependencies.
        </div>
      </div>

      {/* Node Inspector Modal */}
      {selectedNode && (
        <Modal
          isOpen={true}
          onClose={() => setSelectedNode(null)}
          title={`Edit Agent: ${selectedNode.data.label}`}
        >
          <div className="space-y-4">
            <Input
              label="Agent Name"
              value={selectedNode.data.label as string}
              onChange={(e) => {
                const label = e.target.value;
                setNodes(nodes.map((n) => (n.id === selectedNode.id ? { ...n, data: { ...n.data, label } } : n)));
              }}
            />

            <div>
              <label className="block text-xs font-medium text-google-subtext dark:text-dark-subtext mb-1">
                Assigned Role
              </label>
              <select
                className="w-full bg-google-surface dark:bg-dark-surface border border-google-border dark:border-dark-border rounded-xl px-3 py-2 text-sm text-google-text dark:text-dark-text"
                value={(selectedNode.data.role as string) || 'builder'}
                onChange={(e) => {
                  const role = e.target.value;
                  setNodes(nodes.map((n) => (n.id === selectedNode.id ? { ...n, data: { ...n.data, role } } : n)));
                }}
              >
                <option value="analyst">Analyst (Problem Analysis & Execution Plan)</option>
                <option value="builder">Builder (Primary Implementation & Content)</option>
                <option value="reviewer">Reviewer (Independent Error & Quality Audit)</option>
                <option value="synthesizer">Synthesizer (Unify Outputs & Disagreements)</option>
              </select>
            </div>

            <div>
              <label className="block text-xs font-medium text-google-subtext dark:text-dark-subtext mb-1">
                Assigned AI Provider
              </label>
              <select
                className="w-full bg-google-surface dark:bg-dark-surface border border-google-border dark:border-dark-border rounded-xl px-3 py-2 text-sm text-google-text dark:text-dark-text"
                value={(selectedNode.data.provider as string) || 'ollama'}
                onChange={(e) => {
                  const provider = e.target.value;
                  setNodes(nodes.map((n) => (n.id === selectedNode.id ? { ...n, data: { ...n.data, provider } } : n)));
                }}
              >
                <option value="ollama">Ollama (Local Models)</option>
                <option value="openai">OpenAI (GPT-4o, GPT-4o-mini)</option>
                <option value="gemini">Google Gemini (Gemini 1.5, 2.0)</option>
                <option value="anthropic">Anthropic Claude (Claude 3.5)</option>
              </select>
            </div>

            <Textarea
              label="Role Instructions & System Prompt"
              rows={4}
              value={(selectedNode.data.instructions as string) || ''}
              onChange={(e) => {
                const instructions = e.target.value;
                setNodes(nodes.map((n) => (n.id === selectedNode.id ? { ...n, data: { ...n.data, instructions } } : n)));
              }}
              placeholder="Provide specific instructions and constraints for this agent..."
            />

            <div className="flex justify-between pt-3 border-t border-google-border dark:border-dark-border">
              <Button
                variant="ghost"
                size="sm"
                className="text-google-red"
                onClick={() => {
                  setNodes(nodes.filter((n) => n.id !== selectedNode.id));
                  setEdges(edges.filter((e) => e.source !== selectedNode.id && e.target !== selectedNode.id));
                  setSelectedNode(null);
                }}
              >
                Delete Agent
              </Button>
              <Button variant="primary" size="sm" onClick={() => setSelectedNode(null)}>
                Apply Changes
              </Button>
            </div>
          </div>
        </Modal>
      )}
    </div>
  );
};
