import React, { useState, useEffect } from 'react';
import {
  BarChart3,
  Coins,
  Sparkles,
  Zap,
  TrendingUp,
  AlertCircle,
  ShieldAlert,
  ArrowUpRight
} from 'lucide-react';
import { Card } from '../../components/ui/Card';
import { Button } from '../../components/ui/Button';
import { Badge } from '../../components/ui/Badge';
import { api } from '../../services/apiClient';

export const UsageView: React.FC = () => {
  const [usage, setUsage] = useState({
    total_prompt_tokens: 0,
    total_completion_tokens: 0,
    total_tokens: 0,
    total_estimated_cost_usd: 0.0,
    total_requests: 0,
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.getUsage()
      .then((data) => setUsage(data))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="max-w-4xl mx-auto space-y-6 py-4">
      {/* Overview Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <Card className="p-5 space-y-2">
          <div className="flex items-center justify-between text-xs text-google-subtext dark:text-dark-subtext">
            <span>Total AI Tokens</span>
            <Sparkles className="w-4 h-4 text-google-blue dark:text-dark-blue" />
          </div>
          <div className="text-2xl font-bold text-google-text dark:text-dark-text">
            {usage.total_tokens.toLocaleString()}
          </div>
          <div className="text-[11px] text-google-subtext">
            {usage.total_prompt_tokens.toLocaleString()} in / {usage.total_completion_tokens.toLocaleString()} out
          </div>
        </Card>

        <Card className="p-5 space-y-2">
          <div className="flex items-center justify-between text-xs text-google-subtext dark:text-dark-subtext">
            <span>Estimated API Cost</span>
            <Coins className="w-4 h-4 text-google-green" />
          </div>
          <div className="text-2xl font-bold text-google-green">
            ${usage.total_estimated_cost_usd.toFixed(4)}
          </div>
          <div className="text-[11px] text-google-subtext">
            Across {usage.total_requests} model requests
          </div>
        </Card>

        <Card className="p-5 space-y-2">
          <div className="flex items-center justify-between text-xs text-google-subtext dark:text-dark-subtext">
            <span>Ollama Local Cost</span>
            <Zap className="w-4 h-4 text-amber-500" />
          </div>
          <div className="text-2xl font-bold text-google-text dark:text-dark-text">
            $0.00
          </div>
          <div className="text-[11px] text-google-subtext">
            100% Free on your local hardware
          </div>
        </Card>
      </div>

      {/* Transparent Cost & Billing Disclosure */}
      <Card className="p-5 space-y-3 bg-gray-50/50 dark:bg-dark-elevated/40">
        <h3 className="font-semibold text-sm text-google-text dark:text-dark-text flex items-center gap-2">
          <AlertCircle className="w-4 h-4 text-google-blue dark:text-dark-blue" />
          Transparent Cost Accounting Notice
        </h3>
        <p className="text-xs text-google-subtext dark:text-dark-subtext leading-relaxed">
          VISION never invents arbitrary costs. Costs displayed above are calculated based on actual token usage reported by provider APIs multiplied by their published standard per-token pricing tiers (GPT-4o, Gemini 1.5/2.0, Claude 3.5 Sonnet).
        </p>
        <p className="text-xs text-google-subtext dark:text-dark-subtext leading-relaxed">
          Local Ollama models have zero API charges. If you connect external cloud API keys, you will be billed directly by OpenAI, Google, or Anthropic on your personal API console.
        </p>
      </Card>
    </div>
  );
};
