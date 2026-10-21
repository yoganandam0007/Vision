import React from 'react';
import {
  Sparkles,
  KeyRound,
  GitFork,
  Scale,
  Terminal,
  Database,
  BarChart3,
  Settings,
  HelpCircle,
  PlayCircle
} from 'lucide-react';

export type NavView =
  | 'workspace'
  | 'accounts'
  | 'builder'
  | 'compare'
  | 'coding'
  | 'memory'
  | 'usage'
  | 'demo'
  | 'settings'
  | 'help';

interface SidebarProps {
  currentView: NavView;
  onNavigate: (view: NavView) => void;
  isOpen: boolean;
  onCloseMobile?: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({
  currentView,
  onNavigate,
  isOpen,
  onCloseMobile,
}) => {
  const navItems: { id: NavView; label: string; icon: React.ReactNode; section?: string }[] = [
    { id: 'workspace', label: 'AI Workspace', icon: <Sparkles className="w-5 h-5" />, section: 'ORCHESTRATION' },
    { id: 'accounts', label: 'AI Accounts', icon: <KeyRound className="w-5 h-5" /> },
    { id: 'builder', label: 'Workflow Builder', icon: <GitFork className="w-5 h-5" /> },
    { id: 'compare', label: 'Compare AIs', icon: <Scale className="w-5 h-5" /> },
    { id: 'coding', label: 'Autonomous Debugger', icon: <Terminal className="w-5 h-5" />, section: 'ENGINEERING' },
    { id: 'demo', label: 'Sample Bug Demo', icon: <PlayCircle className="w-5 h-5" /> },
    { id: 'memory', label: 'Memory Explorer', icon: <Database className="w-5 h-5" />, section: 'KNOWLEDGE & USAGE' },
    { id: 'usage', label: 'Usage & Costs', icon: <BarChart3 className="w-5 h-5" /> },
    { id: 'settings', label: 'Service Health', icon: <Settings className="w-5 h-5" />, section: 'SYSTEM' },
    { id: 'help', label: 'Documentation', icon: <HelpCircle className="w-5 h-5" /> },
  ];

  const handleNav = (id: NavView) => {
    onNavigate(id);
    if (onCloseMobile) onCloseMobile();
  };

  return (
    <>
      {/* Mobile backdrop */}
      {isOpen && (
        <div
          className="fixed inset-0 z-40 bg-black/30 lg:hidden"
          onClick={onCloseMobile}
        />
      )}

      <aside
        className={`fixed top-0 bottom-0 left-0 z-40 w-64 bg-google-surface dark:bg-dark-surface border-r border-google-border dark:border-dark-border flex flex-col transition-transform duration-200 lg:translate-x-0 ${
          isOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        {/* Brand Header */}
        <div className="h-16 flex items-center px-6 gap-3 border-b border-google-border dark:border-dark-border">
          <div className="w-8 h-8 rounded-lg bg-google-blue dark:bg-dark-blue flex items-center justify-center text-white dark:text-dark-bg font-bold shadow-sm">
            V
          </div>
          <div>
            <div className="font-semibold text-base tracking-tight text-google-text dark:text-dark-text leading-none">
              VISION
            </div>
            <div className="text-[10px] text-google-subtext dark:text-dark-subtext tracking-wider uppercase mt-0.5">
              Multi-AI Orchestrator
            </div>
          </div>
        </div>

        {/* Navigation list */}
        <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
          {navItems.map((item, index) => {
            const isActive = currentView === item.id;
            return (
              <React.Fragment key={item.id}>
                {item.section && (
                  <div className={`px-3 pt-4 pb-1 text-[11px] font-semibold text-google-subtext dark:text-dark-subtext tracking-wider uppercase ${index > 0 ? 'border-t border-google-border dark:border-dark-border mt-3' : ''}`}>
                    {item.section}
                  </div>
                )}
                <button
                  onClick={() => handleNav(item.id)}
                  className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-colors select-none ${
                    isActive
                      ? 'bg-google-blueSubtle dark:bg-dark-blueSubtle text-google-blue dark:text-dark-blue'
                      : 'text-google-subtext dark:text-dark-subtext hover:bg-gray-100 dark:hover:bg-dark-elevated hover:text-google-text dark:hover:text-dark-text'
                  }`}
                >
                  <span className={isActive ? 'text-google-blue dark:text-dark-blue' : 'text-google-subtext dark:text-dark-subtext'}>
                    {item.icon}
                  </span>
                  <span>{item.label}</span>
                </button>
              </React.Fragment>
            );
          })}
        </nav>

        {/* Bottom subtle system tag */}
        <div className="p-4 border-t border-google-border dark:border-dark-border text-center">
          <div className="text-xs text-google-subtext dark:text-dark-subtext">
            Version 1.0.0
          </div>
          <div className="text-[11px] text-gray-400 mt-0.5">
            Strict 3-Attempt Isolation
          </div>
        </div>
      </aside>
    </>
  );
};
