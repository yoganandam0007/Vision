import React, { useState } from 'react';
import { AppShell } from './components/layout/AppShell';
import { NavView } from './components/layout/Sidebar';
import { AIWorkspaceView } from './features/ai_workspace/AIWorkspaceView';
import { AIConnectionsView } from './features/ai_connections/AIConnectionsView';
import { WorkflowBuilderView } from './features/workflow_builder/WorkflowBuilderView';
import { LiveOrchestrationView } from './features/live_orchestration/LiveOrchestrationView';
import { CompareAIsView } from './features/compare_ais/CompareAIsView';
import { CodingWorkspaceView } from './features/coding_workspace/CodingWorkspaceView';
import { MemoryView } from './features/memory/MemoryView';
import { UsageView } from './features/usage/UsageView';
import { SettingsView } from './features/settings/SettingsView';
import { DemoView } from './features/demo/DemoView';
import { HelpView } from './features/help/HelpView';
import { api } from './services/apiClient';

export const App: React.FC = () => {
  const [currentView, setCurrentView] = useState<NavView>('workspace');
  const [activeWorkflowRunId, setActiveWorkflowRunId] = useState<string | null>(null);

  const handleStartWorkflowJob = async (prompt: string, taskType: string) => {
    try {
      const res = await api.runWorkflow({
        prompt,
        task_type: taskType,
      });
      setActiveWorkflowRunId(res.run_id);
    } catch (err: any) {
      alert(`Error launching workflow: ${err.message}`);
    }
  };

  const handleRunCustomWorkflow = async (workflowDef: any) => {
    try {
      const res = await api.runWorkflow({
        prompt: 'Execute custom configured multi-agent workflow',
        workflow: workflowDef,
      });
      setActiveWorkflowRunId(res.run_id);
    } catch (err: any) {
      alert(`Error launching custom workflow: ${err.message}`);
    }
  };

  return (
    <AppShell currentView={currentView} onNavigate={(v) => {
      setActiveWorkflowRunId(null);
      setCurrentView(v);
    }}>
      {activeWorkflowRunId ? (
        <LiveOrchestrationView
          runId={activeWorkflowRunId}
          onBack={() => setActiveWorkflowRunId(null)}
        />
      ) : currentView === 'workspace' ? (
        <AIWorkspaceView
          onStartJob={handleStartWorkflowJob}
          onNavigateToCoding={() => setCurrentView('coding')}
          onNavigateToDemo={() => setCurrentView('demo')}
          onNavigateToAccounts={() => setCurrentView('accounts')}
        />
      ) : currentView === 'accounts' ? (
        <AIConnectionsView />
      ) : currentView === 'builder' ? (
        <WorkflowBuilderView onRunWorkflow={handleRunCustomWorkflow} />
      ) : currentView === 'compare' ? (
        <CompareAIsView />
      ) : currentView === 'coding' ? (
        <CodingWorkspaceView />
      ) : currentView === 'memory' ? (
        <MemoryView />
      ) : currentView === 'usage' ? (
        <UsageView />
      ) : currentView === 'demo' ? (
        <DemoView onLaunchDemoJob={() => setCurrentView('coding')} />
      ) : currentView === 'settings' ? (
        <SettingsView
          isDark={document.documentElement.classList.contains('dark')}
          onToggleTheme={() => {
            const isDark = document.documentElement.classList.toggle('dark');
            localStorage.setItem('vision_theme', isDark ? 'dark' : 'light');
          }}
        />
      ) : (
        <HelpView />
      )}
    </AppShell>
  );
};

export default App;
