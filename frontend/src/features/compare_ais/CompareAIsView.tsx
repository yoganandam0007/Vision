import React, { useState, useEffect } from 'react';
import {
  Scale,
  Play,
  Clock,
  Sparkles,
  Bot,
  Loader2,
  Copy,
  Check
} from 'lucide-react';
import { Button } from '../../components/ui/Button';
import { Card } from '../../components/ui/Card';
import { Badge } from '../../components/ui/Badge';
import { Textarea } from '../../components/ui/Textarea';
import { api } from '../../services/apiClient';
import { CompareResult, ProviderInfo } from '../../types';

export const CompareAIsView: React.FC = () => {
  const [prompt, setPrompt] = useState('Compare the trade-offs between monolithic and microservice architectures for a financial payments system.');
  const [providers, setProviders] = useState<ProviderInfo[]>([]);
  const [modelA, setModelA] = useState({ provider: 'ollama', model: 'default' });
  const [modelB, setModelB] = useState({ provider: 'ollama', model: 'default' });
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<CompareResult | null>(null);

  useEffect(() => {
    loadProviders();
  }, []);

  const loadProviders = async () => {
    try {
      const data = await api.getProviders();
      setProviders(data.providers);
      if (data.providers.length > 0) {
        setModelA({ provider: data.providers[0].id, model: data.providers[0].available_models[0] || 'default' });
        if (data.providers.length > 1) {
          setModelB({ provider: data.providers[1].id, model: data.providers[1].available_models[0] || 'default' });
        }
      }
    } catch {
      // ignore
    }
  };

  const handleRunComparison = async () => {
    if (!prompt.trim()) return;
    setLoading(true);
    setResult(null);
    try {
      const res = await api.compareModels({
        prompt: prompt.trim(),
        models: [modelA, modelB],
      });
      setResult(res);
    } catch (err: any) {
      alert(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto space-y-6 py-4">
      {/* Configuration Header Card */}
      <Card className="p-5 space-y-4">
        <div>
          <h2 className="text-base font-semibold text-google-text dark:text-dark-text flex items-center gap-2">
            <Scale className="w-5 h-5 text-google-blue dark:text-dark-blue" />
            Compare AIs — Multi-Model Independent Evaluation
          </h2>
          <p className="text-xs text-google-subtext dark:text-dark-subtext mt-0.5">
            Submit a single prompt to two or three models concurrently and analyze quality, speed, and reasoning differences side-by-side.
          </p>
        </div>

        <Textarea
          label="Common Evaluation Prompt"
          rows={3}
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          placeholder="Enter the prompt to evaluate across models..."
        />

        {/* Model selection dropdowns */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-2">
          <div className="p-3 bg-gray-50 dark:bg-dark-elevated rounded-xl space-y-2 border border-google-border dark:border-dark-border">
            <label className="text-xs font-semibold text-google-text dark:text-dark-text">Model A</label>
            <div className="flex gap-2">
              <select
                className="flex-1 bg-google-surface dark:bg-dark-surface border border-google-border dark:border-dark-border rounded-lg px-2.5 py-1.5 text-xs text-google-text dark:text-dark-text"
                value={modelA.provider}
                onChange={(e) => setModelA({ ...modelA, provider: e.target.value })}
              >
                {providers.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.name}
                  </option>
                ))}
              </select>
              <input
                type="text"
                className="flex-1 bg-google-surface dark:bg-dark-surface border border-google-border dark:border-dark-border rounded-lg px-2.5 py-1.5 text-xs text-google-text dark:text-dark-text"
                value={modelA.model}
                placeholder="Model name"
                onChange={(e) => setModelA({ ...modelA, model: e.target.value })}
              />
            </div>
          </div>

          <div className="p-3 bg-gray-50 dark:bg-dark-elevated rounded-xl space-y-2 border border-google-border dark:border-dark-border">
            <label className="text-xs font-semibold text-google-text dark:text-dark-text">Model B</label>
            <div className="flex gap-2">
              <select
                className="flex-1 bg-google-surface dark:bg-dark-surface border border-google-border dark:border-dark-border rounded-lg px-2.5 py-1.5 text-xs text-google-text dark:text-dark-text"
                value={modelB.provider}
                onChange={(e) => setModelB({ ...modelB, provider: e.target.value })}
              >
                {providers.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.name}
                  </option>
                ))}
              </select>
              <input
                type="text"
                className="flex-1 bg-google-surface dark:bg-dark-surface border border-google-border dark:border-dark-border rounded-lg px-2.5 py-1.5 text-xs text-google-text dark:text-dark-text"
                value={modelB.model}
                placeholder="Model name"
                onChange={(e) => setModelB({ ...modelB, model: e.target.value })}
              />
            </div>
          </div>
        </div>

        <div className="flex justify-end pt-2">
          <Button
            variant="primary"
            size="md"
            onClick={handleRunComparison}
            loading={loading}
            icon={<Play className="w-4 h-4" />}
          >
            Run Side-by-Side Comparison
          </Button>
        </div>
      </Card>

      {/* Comparison Results */}
      {result && (
        <div className="space-y-4">
          <div className="flex items-center justify-between text-xs text-google-subtext dark:text-dark-subtext px-1">
            <span>Executed concurrently in {result.total_duration_ms}ms</span>
            <span>Independent responses generated without cross-contamination</span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {result.results.map((r, idx) => (
              <Card key={idx} className="p-5 flex flex-col justify-between space-y-4">
                <div>
                  <div className="flex items-center justify-between pb-3 border-b border-google-border dark:border-dark-border">
                    <div>
                      <div className="font-semibold text-sm text-google-text dark:text-dark-text capitalize">
                        {r.provider}
                      </div>
                      <div className="text-xs font-mono text-google-subtext dark:text-dark-subtext">
                        Model: {r.model}
                      </div>
                    </div>
                    <div className="text-right">
                      <Badge variant="blue">{r.duration_ms}ms</Badge>
                      <div className="text-[11px] text-google-subtext dark:text-dark-subtext mt-0.5">
                        Tokens: {r.prompt_tokens + r.completion_tokens}
                      </div>
                    </div>
                  </div>

                  <div className="mt-4 prose dark:prose-invert max-w-none text-xs text-google-text dark:text-dark-text whitespace-pre-wrap leading-relaxed max-h-[500px] overflow-y-auto">
                    {r.content || (r.error && <span className="text-google-red">{r.error}</span>)}
                  </div>
                </div>

                <div className="flex items-center justify-between pt-3 border-t border-google-border dark:border-dark-border text-xs text-google-subtext dark:text-dark-subtext">
                  <span>Est. Cost: ${r.estimated_cost_usd.toFixed(5)}</span>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => navigator.clipboard.writeText(r.content)}
                    icon={<Copy className="w-3.5 h-3.5" />}
                  >
                    Copy Answer
                  </Button>
                </div>
              </Card>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
