import React from 'react';
import { Menu, Sun, Moon, CheckCircle2, AlertCircle } from 'lucide-react';
import { NavView } from './Sidebar';

interface HeaderProps {
  currentView: NavView;
  onToggleSidebar: () => void;
  isDark: boolean;
  onToggleTheme: () => void;
  isReady: boolean;
  onOpenSettings: () => void;
}

const VIEW_TITLES: Record<NavView, { title: string; subtitle: string }> = {
  workspace: { title: 'AI Workspace', subtitle: 'One task, multiple specialized AIs, one coordinated result' },
  accounts: { title: 'AI Accounts & Credentials', subtitle: 'Connect OpenAI, Gemini, Claude, and local Ollama' },
  builder: { title: 'Workflow Builder', subtitle: 'Visual DAG editor for multi-agent workflows' },
  compare: { title: 'Compare AIs', subtitle: 'Side-by-side prompt evaluation and synthesis' },
  coding: { title: 'Autonomous Python Debugger', subtitle: 'Root-cause analysis, validated diffs, and sandboxed test execution' },
  demo: { title: 'Sample Bug Demonstration', subtitle: 'One-click reproducible calculator zero-division bug' },
  memory: { title: 'Memory Explorer', subtitle: 'Persistent versioned knowledge and verified fixes' },
  usage: { title: 'Usage & Costs', subtitle: 'Transparent token consumption and estimated API costs' },
  settings: { title: 'Service Health & Settings', subtitle: 'Readiness probes and resource limits' },
  help: { title: 'Documentation & Setup', subtitle: 'Architecture guides and Windows quickstart' },
};

export const Header: React.FC<HeaderProps> = ({
  currentView,
  onToggleSidebar,
  isDark,
  onToggleTheme,
  isReady,
  onOpenSettings,
}) => {
  const currentInfo = VIEW_TITLES[currentView] || { title: 'VISION', subtitle: '' };

  return (
    <header className="h-16 bg-google-surface dark:bg-dark-surface border-b border-google-border dark:border-dark-border px-4 lg:px-8 flex items-center justify-between sticky top-0 z-30">
      <div className="flex items-center gap-3">
        <button
          onClick={onToggleSidebar}
          className="p-2 rounded-xl text-google-subtext dark:text-dark-subtext hover:bg-gray-100 dark:hover:bg-dark-elevated lg:hidden"
        >
          <Menu className="w-5 h-5" />
        </button>
        <div>
          <h1 className="text-base font-semibold text-google-text dark:text-dark-text leading-tight">
            {currentInfo.title}
          </h1>
          <p className="text-xs text-google-subtext dark:text-dark-subtext hidden sm:block">
            {currentInfo.subtitle}
          </p>
        </div>
      </div>

      <div className="flex items-center gap-3">
        {/* Service Health indicator */}
        <button
          onClick={onOpenSettings}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-medium border border-google-border dark:border-dark-border hover:bg-gray-50 dark:hover:bg-dark-elevated transition-colors"
          title="Click to view dependency readiness"
        >
          {isReady ? (
            <>
              <span className="w-2 h-2 rounded-full bg-google-green animate-pulse" />
              <span className="text-google-subtext dark:text-dark-subtext hidden md:inline">Core Ready</span>
            </>
          ) : (
            <>
              <span className="w-2 h-2 rounded-full bg-google-yellow" />
              <span className="text-google-subtext dark:text-dark-subtext hidden md:inline">Setup Incomplete</span>
            </>
          )}
        </button>

        {/* Theme Toggle */}
        <button
          onClick={onToggleTheme}
          className="p-2 rounded-full text-google-subtext dark:text-dark-subtext hover:bg-gray-100 dark:hover:bg-dark-elevated transition-colors"
          title={isDark ? 'Switch to Light theme' : 'Switch to Dark theme'}
        >
          {isDark ? <Sun className="w-5 h-5 text-amber-400" /> : <Moon className="w-5 h-5 text-gray-600" />}
        </button>

        {/* User Profile Avatar */}
        <div className="flex items-center gap-2 pl-2 border-l border-google-border dark:border-dark-border">
          <div className="w-8 h-8 rounded-full bg-google-blueSubtle dark:bg-dark-blueSubtle text-google-blue dark:text-dark-blue flex items-center justify-center font-medium text-xs select-none">
            LD
          </div>
        </div>
      </div>
    </header>
  );
};
