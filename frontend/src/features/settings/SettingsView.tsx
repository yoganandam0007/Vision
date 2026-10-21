import React, { useState, useEffect } from 'react';
import {
  Settings as SettingsIcon,
  CheckCircle2,
  AlertTriangle,
  RefreshCw,
  Sun,
  Moon,
  ShieldCheck,
  Server,
  Database,
  Cpu,
  Box
} from 'lucide-react';
import { Card } from '../../components/ui/Card';
import { Button } from '../../components/ui/Button';
import { Badge } from '../../components/ui/Badge';
import { Input } from '../../components/ui/Input';
import { api } from '../../services/apiClient';
import { ReadinessStatus } from '../../types';

interface SettingsViewProps {
  isDark: boolean;
  onToggleTheme: () => void;
}

export const SettingsView: React.FC<SettingsViewProps> = ({ isDark, onToggleTheme }) => {
  const [readiness, setReadiness] = useState<ReadinessStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [spendingLimit, setSpendingLimit] = useState(10.0);

  useEffect(() => {
    loadReadiness();
  }, []);

  const loadReadiness = async () => {
    setLoading(true);
    try {
      const data = await api.getReadiness();
      setReadiness(data);
    } catch {
      // ignore
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6 py-4">
      {/* Service Health & Dependency Readiness Probes */}
      <Card className="p-6 space-y-4">
        <div className="flex items-center justify-between pb-3 border-b border-google-border dark:border-dark-border">
          <div>
            <h3 className="font-semibold text-base text-google-text dark:text-dark-text flex items-center gap-2">
              <Server className="w-5 h-5 text-google-blue dark:text-dark-blue" />
              Service Health & Dependency Readiness
            </h3>
            <p className="text-xs text-google-subtext dark:text-dark-subtext mt-0.5">
              Live checks distinguishing process liveness from true operational dependency readiness.
            </p>
          </div>
          <Button variant="secondary" size="sm" onClick={loadReadiness} loading={loading} icon={<RefreshCw className="w-3.5 h-3.5" />}>
            Recheck
          </Button>
        </div>

        {readiness && (
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {/* SQLite */}
            <div className="p-4 bg-gray-50 dark:bg-dark-elevated rounded-xl border border-google-border dark:border-dark-border space-y-1">
              <div className="flex items-center justify-between">
                <span className="font-semibold text-xs text-google-text dark:text-dark-text flex items-center gap-1.5">
                  <Database className="w-4 h-4 text-google-blue" />
                  SQLite Authoritative DB
                </span>
                <Badge variant={readiness.dependencies.sqlite?.status === 'ready' ? 'green' : 'red'}>
                  {readiness.dependencies.sqlite?.status.toUpperCase()}
                </Badge>
              </div>
              <p className="text-[11px] text-google-subtext">{readiness.dependencies.sqlite?.message}</p>
            </div>

            {/* ChromaDB */}
            <div className="p-4 bg-gray-50 dark:bg-dark-elevated rounded-xl border border-google-border dark:border-dark-border space-y-1">
              <div className="flex items-center justify-between">
                <span className="font-semibold text-xs text-google-text dark:text-dark-text flex items-center gap-1.5">
                  <Cpu className="w-4 h-4 text-purple-500" />
                  ChromaDB Semantic Memory
                </span>
                <Badge variant={readiness.dependencies.chromadb?.status === 'ready' ? 'green' : 'red'}>
                  {readiness.dependencies.chromadb?.status.toUpperCase()}
                </Badge>
              </div>
              <p className="text-[11px] text-google-subtext">{readiness.dependencies.chromadb?.message}</p>
            </div>

            {/* Ollama Local AI */}
            <div className="p-4 bg-gray-50 dark:bg-dark-elevated rounded-xl border border-google-border dark:border-dark-border space-y-1">
              <div className="flex items-center justify-between">
                <span className="font-semibold text-xs text-google-text dark:text-dark-text flex items-center gap-1.5">
                  <Cpu className="w-4 h-4 text-amber-500" />
                  Ollama Local Models
                </span>
                <Badge variant={readiness.dependencies.ollama?.status === 'ready' ? 'green' : 'yellow'}>
                  {readiness.dependencies.ollama?.status.toUpperCase()}
                </Badge>
              </div>
              <p className="text-[11px] text-google-subtext">{readiness.dependencies.ollama?.message}</p>
            </div>

            {/* Docker Sandbox */}
            <div className="p-4 bg-gray-50 dark:bg-dark-elevated rounded-xl border border-google-border dark:border-dark-border space-y-1">
              <div className="flex items-center justify-between">
                <span className="font-semibold text-xs text-google-text dark:text-dark-text flex items-center gap-1.5">
                  <Box className="w-4 h-4 text-blue-500" />
                  Docker Test Sandbox
                </span>
                <Badge variant={readiness.dependencies.docker?.status === 'ready' ? 'green' : 'yellow'}>
                  {readiness.dependencies.docker?.status.toUpperCase()}
                </Badge>
              </div>
              <p className="text-[11px] text-google-subtext">{readiness.dependencies.docker?.message}</p>
            </div>
          </div>
        )}
      </Card>

      {/* Appearance Settings */}
      <Card className="p-6 space-y-4">
        <h3 className="font-semibold text-base text-google-text dark:text-dark-text">Appearance & Theme</h3>
        <p className="text-xs text-google-subtext dark:text-dark-subtext">
          Choose between Google-inspired light mode (#F8F9FA) or dark mode (#131314). Preference is persisted in local storage.
        </p>

        <div className="flex items-center gap-3 pt-2">
          <Button
            variant={!isDark ? 'primary' : 'secondary'}
            size="sm"
            onClick={!isDark ? undefined : onToggleTheme}
            icon={<Sun className="w-4 h-4" />}
          >
            Light Theme (Default)
          </Button>
          <Button
            variant={isDark ? 'primary' : 'secondary'}
            size="sm"
            onClick={isDark ? undefined : onToggleTheme}
            icon={<Moon className="w-4 h-4" />}
          >
            Dark Theme
          </Button>
        </div>
      </Card>
    </div>
  );
};
