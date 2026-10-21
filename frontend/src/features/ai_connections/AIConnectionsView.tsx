import React, { useState, useEffect } from 'react';
import {
  KeyRound,
  ShieldCheck,
  CheckCircle2,
  XCircle,
  AlertTriangle,
  RefreshCw,
  Trash2,
  ExternalLink,
  Lock,
  Cpu
} from 'lucide-react';
import { Card } from '../../components/ui/Card';
import { Button } from '../../components/ui/Button';
import { Input } from '../../components/ui/Input';
import { Badge } from '../../components/ui/Badge';
import { Modal } from '../../components/ui/Modal';
import { api } from '../../services/apiClient';
import { ProviderInfo } from '../../types';

export const AIConnectionsView: React.FC = () => {
  const [providers, setProviders] = useState<ProviderInfo[]>([]);
  const [loading, setLoading] = useState(true);
  const [connectingProvider, setConnectingProvider] = useState<ProviderInfo | null>(null);
  const [inputKey, setInputKey] = useState('');
  const [inputBaseUrl, setInputBaseUrl] = useState('');
  const [testResult, setTestResult] = useState<{ success: boolean; message: string; models: string[] } | null>(null);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    loadProviders();
  }, []);

  const loadProviders = async () => {
    setLoading(true);
    try {
      const data = await api.getProviders();
      setProviders(data.providers);
    } catch {
      // ignore
    } finally {
      setLoading(false);
    }
  };

  const openConnectModal = (provider: ProviderInfo) => {
    setConnectingProvider(provider);
    setInputKey('');
    setInputBaseUrl(provider.base_url);
    setTestResult(null);
  };

  const handleTestConnection = async () => {
    if (!connectingProvider) return;
    setSubmitting(true);
    try {
      const res = await api.testProvider({
        provider: connectingProvider.id,
        api_key: inputKey.trim() || undefined,
        base_url: inputBaseUrl.trim() || undefined,
      });
      setTestResult(res);
    } catch (err: any) {
      setTestResult({
        success: false,
        message: err.message || 'Connection test failed',
        models: [],
      });
    } finally {
      setSubmitting(false);
    }
  };

  const handleSaveConnection = async () => {
    if (!connectingProvider) return;
    setSubmitting(true);
    try {
      await api.connectProvider({
        provider: connectingProvider.id,
        api_key: inputKey.trim() || undefined,
        base_url: inputBaseUrl.trim() || undefined,
        selected_models: testResult?.models,
      });
      setConnectingProvider(null);
      await loadProviders();
    } catch (err: any) {
      alert(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  const handleDisconnect = async (providerId: string) => {
    if (!confirm(`Are you sure you want to disconnect ${providerId}? Stored encrypted credentials will be purged.`)) return;
    try {
      await api.disconnectProvider(providerId);
      await loadProviders();
    } catch (err: any) {
      alert(err.message);
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6 py-6">
      {/* Security & Consumer Disclaimers banner */}
      <Card className="p-4 bg-blue-50/50 dark:bg-dark-blueSubtle/20 border-blue-200 dark:border-blue-900/40">
        <div className="flex items-start gap-3">
          <div className="p-2 rounded-lg bg-google-blueSubtle dark:bg-dark-blueSubtle text-google-blue dark:text-dark-blue mt-0.5">
            <Lock className="w-5 h-5" />
          </div>
          <div className="space-y-1">
            <h4 className="text-sm font-semibold text-google-text dark:text-dark-text">
              Zero-Knowledge Server-Side Encryption & API Billing Notice
            </h4>
            <p className="text-xs text-google-subtext dark:text-dark-subtext leading-relaxed">
              VISION encrypts all API credentials at rest using AES-256 (Fernet) keys managed on your backend server. Keys are never returned in full to the client after saving.
            </p>
            <p className="text-xs text-google-subtext dark:text-dark-subtext leading-relaxed">
              <strong>Billing Distinction:</strong> Consumer subscriptions (such as ChatGPT Plus, Gemini Advanced, or Claude Pro) are distinct from developer API accounts. API requests are billed directly by your AI provider per your account terms.
            </p>
          </div>
        </div>
      </Card>

      {/* Provider List */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {providers.map((p) => {
          const isConnected = p.status === 'connected';

          return (
            <Card key={p.id} className="p-5 flex flex-col justify-between space-y-4">
              <div>
                <div className="flex items-start justify-between">
                  <div className="flex items-center gap-2.5">
                    <div className="w-9 h-9 rounded-xl bg-gray-100 dark:bg-dark-elevated flex items-center justify-center text-google-subtext dark:text-dark-subtext">
                      {p.id === 'ollama' ? <Cpu className="w-5 h-5" /> : <KeyRound className="w-5 h-5" />}
                    </div>
                    <div>
                      <h3 className="font-semibold text-sm text-google-text dark:text-dark-text">{p.name}</h3>
                      <p className="text-xs text-google-subtext dark:text-dark-subtext font-mono truncate max-w-[200px]">
                        {p.base_url}
                      </p>
                    </div>
                  </div>

                  <Badge variant={isConnected ? 'green' : p.status === 'error' ? 'red' : 'gray'}>
                    {isConnected ? (
                      <>
                        <CheckCircle2 className="w-3 h-3 text-google-green" />
                        Connected
                      </>
                    ) : p.status === 'error' ? (
                      <>
                        <XCircle className="w-3 h-3 text-google-red" />
                        Error
                      </>
                    ) : (
                      'Disconnected'
                    )}
                  </Badge>
                </div>

                {/* Key preview if configured */}
                {p.masked_key && (
                  <div className="mt-3 p-2 bg-gray-50 dark:bg-dark-elevated rounded-lg text-xs font-mono text-google-subtext dark:text-dark-subtext flex items-center justify-between">
                    <span>Key: {p.masked_key}</span>
                    <ShieldCheck className="w-4 h-4 text-google-green" />
                  </div>
                )}

                {/* Available Models list */}
                {p.available_models && p.available_models.length > 0 && (
                  <div className="mt-3">
                    <div className="text-[11px] font-medium text-google-subtext dark:text-dark-subtext uppercase tracking-wider mb-1.5">
                      Available Models ({p.available_models.length})
                    </div>
                    <div className="flex flex-wrap gap-1 max-h-24 overflow-y-auto">
                      {p.available_models.slice(0, 6).map((m) => (
                        <span key={m} className="px-2 py-0.5 rounded-md text-[11px] bg-gray-100 dark:bg-dark-elevated text-google-subtext dark:text-dark-subtext font-mono">
                          {m}
                        </span>
                      ))}
                      {p.available_models.length > 6 && (
                        <span className="px-2 py-0.5 rounded-md text-[11px] bg-gray-50 dark:bg-dark-elevated text-gray-400">
                          +{p.available_models.length - 6} more
                        </span>
                      )}
                    </div>
                  </div>
                )}

                {p.error_message && (
                  <div className="mt-2 text-xs text-google-red flex items-center gap-1.5">
                    <AlertTriangle className="w-3.5 h-3.5 flex-shrink-0" />
                    <span>{p.error_message}</span>
                  </div>
                )}
              </div>

              {/* Action Buttons */}
              <div className="flex items-center justify-end gap-2 pt-2 border-t border-google-border dark:border-dark-border">
                {isConnected && (
                  <Button
                    variant="ghost"
                    size="sm"
                    className="text-google-red hover:bg-red-50 dark:hover:bg-red-950/30"
                    onClick={() => handleDisconnect(p.id)}
                    icon={<Trash2 className="w-3.5 h-3.5" />}
                  >
                    Disconnect
                  </Button>
                )}
                <Button
                  variant={isConnected ? 'secondary' : 'primary'}
                  size="sm"
                  onClick={() => openConnectModal(p)}
                >
                  {isConnected ? 'Reconfigure' : 'Connect Account'}
                </Button>
              </div>
            </Card>
          );
        })}
      </div>

      {/* Connect Modal */}
      {connectingProvider && (
        <Modal
          isOpen={true}
          onClose={() => setConnectingProvider(null)}
          title={`Configure ${connectingProvider.name}`}
          description={
            connectingProvider.requires_key
              ? "Provide your official API key. It will be encrypted at rest on the server."
              : "Verify local server URL and check installed models."
          }
        >
          <div className="space-y-4">
            {connectingProvider.requires_key && (
              <Input
                label="API Key"
                type="password"
                placeholder={connectingProvider.masked_key || "Paste your provider API key (e.g. sk-...)"}
                value={inputKey}
                onChange={(e) => setInputKey(e.target.value)}
              />
            )}

            <Input
              label="API Endpoint / Base URL"
              type="text"
              value={inputBaseUrl}
              onChange={(e) => setInputBaseUrl(e.target.value)}
            />

            {/* Test result feedback */}
            {testResult && (
              <div
                className={`p-3 rounded-xl border text-xs ${
                  testResult.success
                    ? 'bg-green-50 dark:bg-green-950/30 border-green-200 dark:border-green-800 text-google-green'
                    : 'bg-red-50 dark:bg-red-950/30 border-red-200 dark:border-red-800 text-google-red'
                }`}
              >
                <div className="flex items-center gap-2 font-medium">
                  {testResult.success ? <CheckCircle2 className="w-4 h-4" /> : <XCircle className="w-4 h-4" />}
                  <span>{testResult.message}</span>
                </div>
                {testResult.models && testResult.models.length > 0 && (
                  <div className="mt-2 text-google-text dark:text-dark-text">
                    Verified Models: {testResult.models.slice(0, 5).join(', ')}
                    {testResult.models.length > 5 ? ` (+${testResult.models.length - 5} more)` : ''}
                  </div>
                )}
              </div>
            )}

            <div className="flex items-center justify-between pt-4 border-t border-google-border dark:border-dark-border">
              <Button
                variant="secondary"
                size="sm"
                onClick={handleTestConnection}
                loading={submitting}
                icon={<RefreshCw className="w-3.5 h-3.5" />}
              >
                Test Connection
              </Button>

              <div className="flex gap-2">
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => setConnectingProvider(null)}
                >
                  Cancel
                </Button>
                <Button
                  variant="primary"
                  size="sm"
                  onClick={handleSaveConnection}
                  loading={submitting}
                >
                  Save Connection
                </Button>
              </div>
            </div>
          </div>
        </Modal>
      )}
    </div>
  );
};
