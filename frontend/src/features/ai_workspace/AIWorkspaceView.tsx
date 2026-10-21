import React, { useState, useEffect } from 'react';
import {
  Sparkles,
  ArrowRight,
  Bot,
  BrainCircuit,
  Search,
  CheckCircle,
  Clock,
  Zap,
  SlidersHorizontal,
  Flame,
  ShieldCheck
} from 'lucide-react';
import { Button } from '../../components/ui/Button';
import { Card } from '../../components/ui/Card';
import { Badge } from '../../components/ui/Badge';
import { api } from '../../services/apiClient';
import { DashboardStats, ProviderInfo } from '../../types';

interface AIWorkspaceViewProps {
  onStartJob: (prompt: string, taskType: string) => void;
  onNavigateToCoding: () => void;
  onNavigateToDemo: () => void;
  onNavigateToAccounts: () => void;
}

const TASK_MODES = [
  { id: 'general', label: 'General Assistant', desc: 'Complex reasoning, multi-perspective synthesis' },
  { id: 'research', label: 'Research & Evidence', desc: 'Hypothesis checking, evidence gathering' },
  { id: 'coding', label: 'Coding & Debugging', desc: 'Repository analysis, validated patches, sandbox tests' },
  { id: 'writing', label: 'Writing & Editorial', desc: 'Structured drafting, copy-editing, polish' },
  { id: 'learning', label: 'Learning & Concepts', desc: 'Tiered explanations, quizzes, verification' },
  { id: 'business', label: 'Business Strategy', desc: 'Market analysis, risk assessment, proposals' },
];

export const AIWorkspaceView: React.FC<AIWorkspaceViewProps> = ({
  onStartJob,
  onNavigateToCoding,
  onNavigateToDemo,
  onNavigateToAccounts,
}) => {
  const [prompt, setPrompt] = useState('');
  const [selectedTask, setSelectedTask] = useState('general');
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [providers, setProviders] = useState<ProviderInfo[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [jobsData, provData] = await Promise.all([
        api.getJobs(),
        api.getProviders()
      ]);
      setStats(jobsData.stats);
      setProviders(provData.providers);
    } catch {
      // Fallback
    }
  };

  const handleLaunch = () => {
    if (!prompt.trim()) return;
    if (selectedTask === 'coding') {
      onNavigateToCoding();
    } else {
      onStartJob(prompt, selectedTask);
    }
  };

  const connectedCount = providers.filter(p => p.status === 'connected').length;

  return (
    <div className="max-w-5xl mx-auto space-y-8 py-6">
      {/* Central Google-inspired greeting & prompt bar */}
      <div className="text-center space-y-3 pt-4">
        <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-google-blueSubtle dark:bg-dark-blueSubtle text-google-blue dark:text-dark-blue text-xs font-medium">
          <Sparkles className="w-3.5 h-3.5" />
          Collaborative Multi-AI Orchestration
        </div>
        <h2 className="text-3xl sm:text-4xl font-semibold tracking-tight text-google-text dark:text-dark-text">
          Good to see you. What would you like to solve?
        </h2>
        <p className="text-sm text-google-subtext dark:text-dark-subtext max-w-xl mx-auto">
          One task, multiple specialized AIs, one coordinated result. Analysts plan, Builders implement, Reviewers evaluate, and Synthesizers unify.
        </p>
      </div>

      {/* Main Prompt Card */}
      <Card className="p-3 sm:p-4 shadow-sm border-google-border dark:border-dark-border focus-within:ring-2 focus-within:ring-google-blue/30 focus-within:border-google-blue transition-all">
        {/* Task type pills */}
        <div className="flex gap-1.5 overflow-x-auto pb-3 pt-1 px-1 border-b border-google-border dark:border-dark-border">
          {TASK_MODES.map((t) => (
            <button
              key={t.id}
              onClick={() => setSelectedTask(t.id)}
              className={`px-3 py-1.5 rounded-full text-xs font-medium whitespace-nowrap transition-colors ${
                selectedTask === t.id
                  ? 'bg-google-blue text-white dark:bg-dark-blue dark:text-dark-bg'
                  : 'bg-gray-100 dark:bg-dark-elevated text-google-subtext dark:text-dark-subtext hover:text-google-text dark:hover:text-dark-text'
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>

        {/* Big prompt textarea */}
        <div className="pt-3 px-2">
          <textarea
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder={
              selectedTask === 'coding'
                ? "Describe the Python bug or error traceback to diagnose and patch safely..."
                : selectedTask === 'research'
                ? "What research topic or hypothesis should the multi-AI team investigate and check?"
                : "Ask a complex question, describe a project, or outline what you need done..."
            }
            rows={4}
            className="w-full bg-transparent border-0 resize-none text-base focus:outline-none text-google-text dark:text-dark-text placeholder:text-gray-400 dark:placeholder:text-gray-500"
          />
        </div>

        {/* Bottom action toolbar */}
        <div className="flex flex-wrap items-center justify-between gap-3 pt-3 px-2 border-t border-google-border dark:border-dark-border">
          <div className="flex items-center gap-2 text-xs text-google-subtext dark:text-dark-subtext">
            <span className="flex items-center gap-1.5">
              <span className={`w-2 h-2 rounded-full ${connectedCount > 0 ? 'bg-google-green' : 'bg-google-yellow'}`} />
              {connectedCount > 0 ? `${connectedCount} AI Accounts Active` : 'Using Local Ollama (Free)'}
            </span>
            <span>•</span>
            <span>Template: <strong>Collaborative AI Team</strong></span>
          </div>

          <div className="flex items-center gap-2">
            <Button
              variant="secondary"
              size="sm"
              onClick={onNavigateToDemo}
            >
              Try Sample Project
            </Button>
            <Button
              variant="primary"
              size="sm"
              disabled={!prompt.trim()}
              onClick={handleLaunch}
              icon={<ArrowRight className="w-4 h-4" />}
            >
              Start Task
            </Button>
          </div>
        </div>
      </Card>

      {/* Quick Launch Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card
          className="p-5 hover:border-google-blue dark:hover:border-dark-blue cursor-pointer transition-all"
          onClick={() => {
            setSelectedTask('general');
            setPrompt('Create an evidence-based product roadmap for an AI debugging tool, identifying major technical risks and mitigation steps.');
          }}
        >
          <div className="w-10 h-10 rounded-xl bg-blue-50 dark:bg-blue-950/40 text-google-blue flex items-center justify-center mb-3">
            <BrainCircuit className="w-5 h-5" />
          </div>
          <h3 className="font-semibold text-sm text-google-text dark:text-dark-text">Collaborative AI Team</h3>
          <p className="text-xs text-google-subtext dark:text-dark-subtext mt-1">
            Analyst plans requirements, Builder drafts content, Reviewer evaluates errors, and Synthesizer unifies output.
          </p>
        </Card>

        <Card
          className="p-5 hover:border-google-blue dark:hover:border-dark-blue cursor-pointer transition-all"
          onClick={onNavigateToCoding}
        >
          <div className="w-10 h-10 rounded-xl bg-purple-50 dark:bg-purple-950/40 text-purple-600 dark:text-purple-400 flex items-center justify-center mb-3">
            <ShieldCheck className="w-5 h-5" />
          </div>
          <h3 className="font-semibold text-sm text-google-text dark:text-dark-text">Autonomous Python Debugger</h3>
          <p className="text-xs text-google-subtext dark:text-dark-subtext mt-1">
            Upload repository ZIP, run AST root-cause analysis, generate verified patches, and test in Docker isolation (max 3 attempts).
          </p>
        </Card>

        <Card
          className="p-5 hover:border-google-blue dark:hover:border-dark-blue cursor-pointer transition-all"
          onClick={onNavigateToDemo}
        >
          <div className="w-10 h-10 rounded-xl bg-emerald-50 dark:bg-emerald-950/40 text-emerald-600 dark:text-emerald-400 flex items-center justify-center mb-3">
            <Flame className="w-5 h-5" />
          </div>
          <h3 className="font-semibold text-sm text-google-text dark:text-dark-text">Zero-Division Bug Demo</h3>
          <p className="text-xs text-google-subtext dark:text-dark-subtext mt-1">
            One-click demonstration of a broken calculator project. Watch Analyzer, Coder, and isolated test execution.
          </p>
        </Card>
      </div>

      {/* Actual Database Statistics */}
      {stats && (
        <div className="border-t border-google-border dark:border-dark-border pt-6">
          <div className="text-xs font-semibold uppercase tracking-wider text-google-subtext dark:text-dark-subtext mb-3">
            System Operational Metrics (Verified SQLite Data)
          </div>
          <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
            <div className="p-3 bg-google-surface dark:bg-dark-surface border border-google-border dark:border-dark-border rounded-xl">
              <div className="text-xl font-bold text-google-text dark:text-dark-text">{stats.total_jobs}</div>
              <div className="text-xs text-google-subtext dark:text-dark-subtext mt-0.5">Total Debug Jobs</div>
            </div>
            <div className="p-3 bg-google-surface dark:bg-dark-surface border border-google-border dark:border-dark-border rounded-xl">
              <div className="text-xl font-bold text-google-green">{stats.verified_fixes}</div>
              <div className="text-xs text-google-subtext dark:text-dark-subtext mt-0.5">Verified Fixes</div>
            </div>
            <div className="p-3 bg-google-surface dark:bg-dark-surface border border-google-border dark:border-dark-border rounded-xl">
              <div className="text-xl font-bold text-google-yellow">{stats.unresolved_issues}</div>
              <div className="text-xs text-google-subtext dark:text-dark-subtext mt-0.5">Unresolved Issues</div>
            </div>
            <div className="p-3 bg-google-surface dark:bg-dark-surface border border-google-border dark:border-dark-border rounded-xl">
              <div className="text-xl font-bold text-google-blue dark:text-dark-blue">{stats.average_patch_attempts}</div>
              <div className="text-xs text-google-subtext dark:text-dark-subtext mt-0.5">Avg Patch Attempts</div>
            </div>
            <div className="p-3 bg-google-surface dark:bg-dark-surface border border-google-border dark:border-dark-border rounded-xl">
              <div className="text-xl font-bold text-google-text dark:text-dark-text">{stats.actual_test_pass_rate}%</div>
              <div className="text-xs text-google-subtext dark:text-dark-subtext mt-0.5">Test Pass Rate</div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
