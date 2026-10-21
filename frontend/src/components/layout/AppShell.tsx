import React, { useState, useEffect } from 'react';
import { Sidebar, NavView } from './Sidebar';
import { Header } from './Header';
import { api } from '../../services/apiClient';

interface AppShellProps {
  currentView: NavView;
  onNavigate: (view: NavView) => void;
  children: React.ReactNode;
}

export const AppShell: React.FC<AppShellProps> = ({ currentView, onNavigate, children }) => {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [isDark, setIsDark] = useState(() => {
    return localStorage.getItem('vision_theme') === 'dark';
  });
  const [isReady, setIsReady] = useState(true);

  useEffect(() => {
    if (isDark) {
      document.documentElement.classList.add('dark');
      localStorage.setItem('vision_theme', 'dark');
    } else {
      document.documentElement.classList.remove('dark');
      localStorage.setItem('vision_theme', 'light');
    }
  }, [isDark]);

  useEffect(() => {
    // Check readiness on load and every 30s
    const checkReady = () => {
      api.getReadiness()
        .then(res => setIsReady(res.ready))
        .catch(() => setIsReady(false));
    };
    checkReady();
    const interval = setInterval(checkReady, 30000);
    return () => clearInterval(interval);
  }, []);

  const handleToggleTheme = () => {
    setIsDark(!isDark);
  };

  return (
    <div className="min-h-screen bg-google-bg dark:bg-dark-bg text-google-text dark:text-dark-text flex">
      {/* Sidebar */}
      <Sidebar
        currentView={currentView}
        onNavigate={onNavigate}
        isOpen={sidebarOpen}
        onCloseMobile={() => setSidebarOpen(false)}
      />

      {/* Main Content Container */}
      <div className="flex-1 flex flex-col lg:pl-64 min-w-0">
        <Header
          currentView={currentView}
          onToggleSidebar={() => setSidebarOpen(!sidebarOpen)}
          isDark={isDark}
          onToggleTheme={handleToggleTheme}
          isReady={isReady}
          onOpenSettings={() => onNavigate('settings')}
        />

        <main className="flex-1 p-4 lg:p-8 overflow-y-auto">
          {children}
        </main>
      </div>
    </div>
  );
};
