import React, { useState, useEffect } from 'react';
import {
  Sparkles,
  Clock,
  Coins,
  CheckCircle2,
  XCircle,
  Loader2,
  StopCircle,
  ArrowLeft,
  ChevronDown,
  ChevronUp,
  Copy,
  Check
} from 'lucide-react';
import { Button } from '../../components/ui/Button';
import { Card } from '../../components/ui/Card';
import { Badge } from '../../components/ui/Badge';
import { api } from '../../services/apiClient';
import { WorkflowRunDetails, AgentRun } from '../../types';

interface LiveOrchestrationViewProps {
  runId: string;
  onBack: () => void;
}

export const LiveOrchestrationView: React.FC<LiveOrchestrationViewProps> = ({ runId, onBack }) => {
  const [run, setRun] = useState<WorkflowRunDetails | null>(null);
  const [expandedAgent, setExpandedAgent] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    let interval: any;
    const fetchRun = async () => {
      try {
        const data = await api.getRunDetails(runId);
        setRun(data);
        if (data.status === 'completed' || data.status === 'failed' || data.status === 'cancelled') {
          clearInterval(interval);
        }
      } catch {
        // ignore
      }
    };

    fetchRun();
    interval = setInterval(fetchRun, 1500); // Poll every 1.5s
    return () => clearInterval(interval);
  }, [runId]);

  const handleCancel = async () => {
    if (!confirm('Are you sure you want to cancel this workflow execution?')) return;
    try {
      await api.cancelRun(runId);
      const updated = await api.getRunDetails(runId);
      setRun(updated);
    } catch (err: any) {
      alert(err.message);
    }
  };

  const handleCopyResult = () => {
    if (run?.final_result) {
      navigator.clipboard.writeText(run.final_result);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  if (!run) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="w-8 h-8 animate-spin text-google-blue dark:text-dark-blue" />
      </div>
    );
  }

  const isRunning = run.status === 'running' || run.status === 'queued';

  return (
    <div className="max-w-5xl mx-auto space-y-6 py-4">
      {/* Top Header */}
      <div className="flex flex-wrap items-center justify-between gap-3 pb-3 border-b border-google-border dark:border-dark-border">
        <div className="flex items-center gap-3">
          <Button variant="ghost" size="sm" onClick={onBack} icon={<ArrowLeft className="w-4 h-4" />}>
            Back
          </Button>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-lg font-semibold text-google-text dark:text-dark-text">Workflow Run: {run.id.slice(0, 8)}</h2>
              <Badge
                variant={
                  run.status === 'completed'
                    ? 'green'
                    : run.status === 'failed'
                    ? 'red'
                    : run.status === 'cancelled'
                    ? 'yellow'
                    : 'blue'
                }
              >
                {run.status.toUpperCase()}
              </Badge>
            </div>
            <p className="text-xs text-google-subtext dark:text-dark-subtext truncate max-w-xl mt-0.5">
              Task: {run.prompt}
            </p>
          </div>
        </div>

        {isRunning && (
          <Button
            variant="danger"
            size="sm"
            onClick={handleCancel}
            icon={<StopCircle className="w-4 h-4" />}
          >
            Cancel Run
          </Button>
        )}
      </div>

      {/* Metrics Bar */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        <Card className="p-3">
          <div className="text-xs text-google-subtext dark:text-dark-subtext flex items-center gap-1.5 mb-1">
            <Clock className="w-3.5 h-3.5" />
            Execution Status
          </div>
          <div className="text-base font-semibold text-google-text dark:text-dark-text capitalize">
            {run.status}
          </div>
        </Card>

        <Card className="p-3">
          <div className="text-xs text-google-subtext dark:text-dark-subtext flex items-center gap-1.5 mb-1">
            <Sparkles className="w-3.5 h-3.5" />
            Total Tokens
          </div>
          <div className="text-base font-semibold text-google-text dark:text-dark-text">
            {(run.total_prompt_tokens + run.total_completion_tokens).toLocaleString()}
          </div>
        </Card>

        <Card className="p-3">
          <div className="text-xs text-google-subtext dark:text-dark-subtext flex items-center gap-1.5 mb-1">
            <Coins className="w-3.5 h-3.5" />
            Estimated Cost
          </div>
          <div className="text-base font-semibold text-google-green">
            ${run.estimated_cost_usd.toFixed(4)}
          </div>
        </Card>

        <Card className="p-3">
          <div className="text-xs text-google-subtext dark:text-dark-subtext mb-1">
            Active Agents
          </div>
          <div className="text-base font-semibold text-google-text dark:text-dark-text">
            {run.agents.filter(a => a.status === 'completed').length} / {run.agents.length} Completed
          </div>
        </Card>
      </div>

      {/* Parallel Agents Grid */}
      <div className="space-y-3">
        <h3 className="text-xs font-semibold uppercase tracking-wider text-google-subtext dark:text-dark-subtext">
          Agent Execution Timeline
        </h3>

        <div className="space-y-3">
          {run.agents.map((agent: AgentRun) => {
            const isExpanded = expandedAgent === agent.id;
            return (
              <Card key={agent.id} className="p-4 transition-all">
                <div
                  className="flex items-center justify-between cursor-pointer"
                  onClick={() => setExpandedAgent(isExpanded ? null : agent.id)}
                >
                  <div className="flex items-center gap-3">
                    <div className="w-8 h-8 rounded-full bg-google-blueSubtle dark:bg-dark-blueSubtle text-google-blue dark:text-dark-blue flex items-center justify-center font-bold text-xs">
                      {agent.name.charAt(0)}
                    </div>
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="font-semibold text-sm text-google-text dark:text-dark-text">{agent.name}</span>
                        <span className="text-xs text-google-subtext dark:text-dark-subtext uppercase">({agent.role})</span>
                      </div>
                      <div className="text-xs text-google-subtext dark:text-dark-subtext">
                        Provider: <strong>{agent.provider}</strong> • Model: {agent.model}
                      </div>
                    </div>
                  </div>

                  <div className="flex items-center gap-3">
                    {agent.status === 'running' && (
                      <Badge variant="blue" className="animate-pulse">
                        <Loader2 className="w-3 h-3 animate-spin" />
                        Running
                      </Badge>
                    )}
                    {agent.status === 'completed' && (
                      <Badge variant="green">
                        <CheckCircle2 className="w-3 h-3 text-google-green" />
                        Completed ({agent.duration_ms}ms)
                      </Badge>
                    )}
                    {agent.status === 'waiting' && (
                      <Badge variant="gray">Waiting</Badge>
                    )}
                    {agent.status === 'failed' && (
                      <Badge variant="red">
                        <XCircle className="w-3 h-3 text-google-red" />
                        Failed
                      </Badge>
                    )}

                    {isExpanded ? <ChevronUp className="w-4 h-4 text-google-subtext" /> : <ChevronDown className="w-4 h-4 text-google-subtext" />}
                  </div>
                </div>

                {/* Expanded Output Preview */}
                {isExpanded && agent.output && (
                  <div className="mt-4 pt-4 border-t border-google-border dark:border-dark-border space-y-2">
                    <div className="flex items-center justify-between text-xs text-google-subtext dark:text-dark-subtext">
                      <span>Tokens: {agent.prompt_tokens} in / {agent.completion_tokens} out</span>
                    </div>
                    <div className="p-3 bg-gray-50 dark:bg-dark-elevated rounded-xl font-mono text-xs whitespace-pre-wrap max-h-60 overflow-y-auto text-google-text dark:text-dark-text">
                      {agent.output}
                    </div>
                  </div>
                )}
              </Card>
            );
          })}
        </div>
      </div>

      {/* Final Synthesized Output Card */}
      {run.final_result && (
        <Card className="p-6 border-google-blue dark:border-dark-blue bg-blue-50/20 dark:bg-dark-blueSubtle/10 space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Sparkles className="w-5 h-5 text-google-blue dark:text-dark-blue" />
              <h3 className="font-semibold text-base text-google-text dark:text-dark-text">
                Synthesized Coordinated Result
              </h3>
            </div>
            <Button
              variant="secondary"
              size="sm"
              onClick={handleCopyResult}
              icon={copied ? <Check className="w-4 h-4 text-google-green" /> : <Copy className="w-4 h-4" />}
            >
              {copied ? 'Copied' : 'Copy'}
            </Button>
          </div>

          <div className="prose dark:prose-invert max-w-none text-sm text-google-text dark:text-dark-text whitespace-pre-wrap leading-relaxed">
            {run.final_result}
          </div>
        </Card>
      )}
    </div>
  );
};
