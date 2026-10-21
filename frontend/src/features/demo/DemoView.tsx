import React, { useState } from 'react';
import {
  PlayCircle,
  FileCode,
  CheckCircle2,
  AlertTriangle,
  ArrowRight,
  ShieldCheck,
  Terminal,
  Loader2
} from 'lucide-react';
import { Card } from '../../components/ui/Card';
import { Button } from '../../components/ui/Button';
import { Badge } from '../../components/ui/Badge';
import { api } from '../../services/apiClient';

interface DemoViewProps {
  onLaunchDemoJob: (projectId: string) => void;
}

export const DemoView: React.FC<DemoViewProps> = ({ onLaunchDemoJob }) => {
  const [loading, setLoading] = useState(false);

  const handleStartDemo = async () => {
    setLoading(true);
    try {
      const p = await api.loadDemoProject();
      onLaunchDemoJob(p.id);
    } catch (err: any) {
      alert(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6 py-4">
      {/* Header Banner */}
      <Card className="p-6 bg-emerald-50/40 dark:bg-emerald-950/20 border-emerald-200 dark:border-emerald-800 space-y-3">
        <div className="flex items-center gap-2">
          <PlayCircle className="w-5 h-5 text-emerald-600 dark:text-emerald-400" />
          <h2 className="text-base font-semibold text-emerald-900 dark:text-emerald-200">
            Reproducible Bug Demonstration: Broken Python Calculator
          </h2>
        </div>
        <p className="text-xs text-emerald-800/80 dark:text-emerald-300 leading-relaxed">
          This sample project demonstrates VISION's complete 8-point autonomous debugging pipeline using a deliberate unhandled zero-division bug and a failing pytest unit test.
        </p>
        <div className="pt-2">
          <Button
            variant="primary"
            size="md"
            onClick={handleStartDemo}
            loading={loading}
            icon={<ArrowRight className="w-4 h-4" />}
          >
            Launch Live Debugging Demonstration
          </Button>
        </div>
      </Card>

      {/* 8-Stage Demonstration Breakdown */}
      <div className="space-y-3">
        <h3 className="text-xs font-semibold uppercase tracking-wider text-google-subtext dark:text-dark-subtext">
          Demonstration Workflow Stages
        </h3>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <Card className="p-4 space-y-1">
            <div className="flex items-center gap-2">
              <span className="w-5 h-5 rounded-full bg-google-blueSubtle text-google-blue flex items-center justify-center font-bold text-xs">1</span>
              <h4 className="text-xs font-semibold text-google-text dark:text-dark-text">Actual Failing Test</h4>
            </div>
            <p className="text-[11px] text-google-subtext">
              The project initially fails <code>pytest tests/test_core.py</code> with <code>ZeroDivisionError</code> when dividing by zero.
            </p>
          </Card>

          <Card className="p-4 space-y-1">
            <div className="flex items-center gap-2">
              <span className="w-5 h-5 rounded-full bg-google-blueSubtle text-google-blue flex items-center justify-center font-bold text-xs">2</span>
              <h4 className="text-xs font-semibold text-google-text dark:text-dark-text">Source-Grounded Diagnosis</h4>
            </div>
            <p className="text-[11px] text-google-subtext">
              Analyzer inspects AST, isolates <code>calculator/core.py:18</code>, and cites the missing check for zero denominator.
            </p>
          </Card>

          <Card className="p-4 space-y-1">
            <div className="flex items-center gap-2">
              <span className="w-5 h-5 rounded-full bg-google-blueSubtle text-google-blue flex items-center justify-center font-bold text-xs">3</span>
              <h4 className="text-xs font-semibold text-google-text dark:text-dark-text">Validated Unified Diff</h4>
            </div>
            <p className="text-[11px] text-google-subtext">
              Coder generates a minimal unified diff adding <code>if b == 0: raise ValueError(...)</code>. Patch validator checks SHA-256 hash.
            </p>
          </Card>

          <Card className="p-4 space-y-1">
            <div className="flex items-center gap-2">
              <span className="w-5 h-5 rounded-full bg-google-blueSubtle text-google-blue flex items-center justify-center font-bold text-xs">4</span>
              <h4 className="text-xs font-semibold text-google-text dark:text-dark-text">Isolated Sandbox Test</h4>
            </div>
            <p className="text-[11px] text-google-subtext">
              Code is tested inside an isolated container with <code>--network none</code> and memory limits. Untrusted code is never run on host.
            </p>
          </Card>

          <Card className="p-4 space-y-1">
            <div className="flex items-center gap-2">
              <span className="w-5 h-5 rounded-full bg-google-blueSubtle text-google-blue flex items-center justify-center font-bold text-xs">5</span>
              <h4 className="text-xs font-semibold text-google-text dark:text-dark-text">Truthful Execution Reports</h4>
            </div>
            <p className="text-[11px] text-google-subtext">
              Real pytest stdout, stderr, exit code, and attempt counts are captured in SQLite without fabricated metrics.
            </p>
          </Card>

          <Card className="p-4 space-y-1">
            <div className="flex items-center gap-2">
              <span className="w-5 h-5 rounded-full bg-google-blueSubtle text-google-blue flex items-center justify-center font-bold text-xs">6</span>
              <h4 className="text-xs font-semibold text-google-text dark:text-dark-text">Verified-Only Memory</h4>
            </div>
            <p className="text-[11px] text-google-subtext">
              Only once all tests pass in the sandbox is the fix embedded into ChromaDB and stored in SQLite as a verified solution.
            </p>
          </Card>

          <Card className="p-4 space-y-1">
            <div className="flex items-center gap-2">
              <span className="w-5 h-5 rounded-full bg-google-blueSubtle text-google-blue flex items-center justify-center font-bold text-xs">7</span>
              <h4 className="text-xs font-semibold text-google-text dark:text-dark-text">Semantic Memory Retrieval</h4>
            </div>
            <p className="text-[11px] text-google-subtext">
              Subsequent bugs query vector similarity to retrieve the verified solution before the Coder proposes fixes.
            </p>
          </Card>

          <Card className="p-4 space-y-1">
            <div className="flex items-center gap-2">
              <span className="w-5 h-5 rounded-full bg-google-blueSubtle text-google-blue flex items-center justify-center font-bold text-xs">8</span>
              <h4 className="text-xs font-semibold text-google-text dark:text-dark-text">Strict 3-Attempt Hard Limit</h4>
            </div>
            <p className="text-[11px] text-google-subtext">
              If tests fail 3 times, the controller terminates as UNRESOLVED and automatically rolls back changes to the baseline snapshot.
            </p>
          </Card>
        </div>
      </div>
    </div>
  );
};
