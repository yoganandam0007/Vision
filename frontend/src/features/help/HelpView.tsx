import React from 'react';
import {
  HelpCircle,
  Terminal,
  Cpu,
  ShieldCheck,
  ExternalLink,
  BookOpen,
  Code
} from 'lucide-react';
import { Card } from '../../components/ui/Card';

export const HelpView: React.FC = () => {
  return (
    <div className="max-w-4xl mx-auto space-y-6 py-4">
      {/* Overview */}
      <Card className="p-6 space-y-3">
        <h2 className="text-lg font-semibold text-google-text dark:text-dark-text flex items-center gap-2">
          <BookOpen className="w-5 h-5 text-google-blue dark:text-dark-blue" />
          VISION — Developer Documentation & Setup Guide
        </h2>
        <p className="text-xs text-google-subtext dark:text-dark-subtext leading-relaxed">
          VISION (Versioned Intelligence Storage with Optimized Navigation) is a personal multi-AI operating workspace and autonomous software debugging platform.
        </p>
      </Card>

      {/* Windows Quickstart Guide */}
      <Card className="p-6 space-y-4">
        <h3 className="font-semibold text-sm text-google-text dark:text-dark-text flex items-center gap-2">
          <Terminal className="w-4 h-4 text-google-green" />
          Windows 10 / 11 Quickstart Instructions
        </h3>

        <div className="space-y-3 text-xs">
          <div>
            <div className="font-medium text-google-text dark:text-dark-text mb-1">1. Start Local Ollama AI (Free)</div>
            <pre className="p-2.5 bg-gray-900 text-gray-100 rounded-lg font-mono text-[11px] overflow-x-auto">
              ollama serve&#10;ollama pull qwen2.5-coder:1.5b
            </pre>
          </div>

          <div>
            <div className="font-medium text-google-text dark:text-dark-text mb-1">2. Run FastAPI Backend (Terminal 1)</div>
            <pre className="p-2.5 bg-gray-900 text-gray-100 rounded-lg font-mono text-[11px] overflow-x-auto">
              cd d:\VisionAi\backend&#10;python -m uvicorn app.main:app --reload --port 8000
            </pre>
          </div>

          <div>
            <div className="font-medium text-google-text dark:text-dark-text mb-1">3. Run React Frontend (Terminal 2)</div>
            <pre className="p-2.5 bg-gray-900 text-gray-100 rounded-lg font-mono text-[11px] overflow-x-auto">
              cd d:\VisionAi\frontend&#10;npm run dev
            </pre>
          </div>
        </div>
      </Card>

      {/* Security Policies */}
      <Card className="p-6 space-y-3">
        <h3 className="font-semibold text-sm text-google-text dark:text-dark-text flex items-center gap-2">
          <ShieldCheck className="w-4 h-4 text-google-blue dark:text-dark-blue" />
          Built-in Security & Safety Controls
        </h3>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs pt-1">
          <div className="p-3 bg-gray-50 dark:bg-dark-elevated rounded-xl space-y-1">
            <span className="font-semibold text-google-text dark:text-dark-text">Zero Host Execution</span>
            <p className="text-[11px] text-google-subtext">Untrusted repository code is strictly tested inside isolated Docker containers. If Docker is not running, execution on the host is refused.</p>
          </div>
          <div className="p-3 bg-gray-50 dark:bg-dark-elevated rounded-xl space-y-1">
            <span className="font-semibold text-google-text dark:text-dark-text">Zip Slip & SSRF Protection</span>
            <p className="text-[11px] text-google-subtext">Archive entries are checked for path escaping (..), symlinks, and zip bombs. Git clone rejects private IPs and localhost addresses.</p>
          </div>
          <div className="p-3 bg-gray-50 dark:bg-dark-elevated rounded-xl space-y-1">
            <span className="font-semibold text-google-text dark:text-dark-text">AES-256 Key Encryption</span>
            <p className="text-[11px] text-google-subtext">User API credentials are encrypted with Fernet AES-256 keys on the server and are never sent back to the browser in full.</p>
          </div>
          <div className="p-3 bg-gray-50 dark:bg-dark-elevated rounded-xl space-y-1">
            <span className="font-semibold text-google-text dark:text-dark-text">Deterministic 3-Attempt Limit</span>
            <p className="text-[11px] text-google-subtext">The debugging controller enforces a strict maximum of 3 patch attempts before stopping and rolling back to pre-attempt snapshots.</p>
          </div>
        </div>
      </Card>
    </div>
  );
};
