import {
  ProviderInfo, WorkflowTemplate, WorkflowRunDetails, CompareResult,
  UserMemory, VerifiedMemory, Project, JobDetails, DashboardStats, ReadinessStatus
} from '../types';

const API_BASE = '/api';

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const headers = new Headers(options?.headers);
  if (!(options?.body instanceof FormData) && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (!res.ok) {
    let errorDetail = `Request failed: ${res.statusText}`;
    try {
      const errJson = await res.json();
      errorDetail = errJson.detail || errJson.message || errorDetail;
    } catch {
      // ignore
    }
    throw new Error(errorDetail);
  }

  return res.json() as Promise<T>;
}

export const api = {
  // Health & Readiness
  getHealth: () => request<{ status: string }>('/health'),
  getReadiness: () => request<ReadinessStatus>('/ready'),

  // AI Providers
  getProviders: () => request<{ providers: ProviderInfo[] }>('/providers'),
  testProvider: (data: { provider: string; api_key?: string; base_url?: string }) =>
    request<{ success: boolean; message: string; models: string[] }>('/providers/test', {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  connectProvider: (data: { provider: string; api_key?: string; base_url?: string; selected_models?: string[] }) =>
    request<{ success: boolean; provider: string; status: string; message: string }>('/providers/connect', {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  disconnectProvider: (provider: string) =>
    request<{ success: boolean; message: string }>(`/providers/${provider}`, { method: 'DELETE' }),

  // Multi-AI Workflows
  getTemplates: () => request<{ templates: WorkflowTemplate[] }>('/workflows/templates'),
  runWorkflow: (data: { prompt: string; task_type?: string; workflow?: any; template_id?: string }) =>
    request<{ run_id: string; status: string; task_type: string }>('/workflows/run', {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  listRuns: () => request<{ runs: any[] }>('/workflows/runs'),
  getRunDetails: (runId: string) => request<WorkflowRunDetails>(`/workflows/runs/${runId}`),
  cancelRun: (runId: string) => request<{ success: boolean }>(`/workflows/runs/${runId}/cancel`, { method: 'POST' }),

  // Compare AIs
  compareModels: (data: { prompt: string; models: { provider: string; model: string }[]; system_prompt?: string }) =>
    request<CompareResult>('/compare', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  // Usage & Metrics
  getUsage: () =>
    request<{
      total_prompt_tokens: number;
      total_completion_tokens: number;
      total_tokens: number;
      total_estimated_cost_usd: number;
      total_requests: number;
    }>('/usage'),

  // Persistent Memory
  getMemories: (category?: string) =>
    request<{ memories: UserMemory[]; verified_coding_fixes: VerifiedMemory[] }>(
      category ? `/memory?category=${encodeURIComponent(category)}` : '/memory'
    ),
  searchMemories: (q: string) => request<{ query: string; user_matches: any[]; coding_matches: any[] }>(`/memory/search?q=${encodeURIComponent(q)}`),
  createMemory: (data: { title: string; content: string; category?: string; tags?: string[] }) =>
    request<{ id: string; title: string; version: number }>('/memory', {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  updateMemory: (id: string, data: { title?: string; content?: string; rationale?: string }) =>
    request<{ id: string; version: number; status: string }>(`/memory/${id}`, {
      method: 'PATCH',
      body: JSON.stringify(data),
    }),
  deleteMemory: (id: string) => request<{ success: boolean }>(`/memory/${id}`, { method: 'DELETE' }),

  // Autonomous Coding & Debugging Projects
  getProjects: () => request<{ projects: Project[] }>('/projects'),
  uploadProject: (name: string, file: File) => {
    const formData = new FormData();
    formData.append('name', name);
    formData.append('file', file);
    return request<Project>('/projects/upload', {
      method: 'POST',
      body: formData,
    });
  },
  importGitProject: (data: { name: string; git_url: string }) =>
    request<Project>('/projects/git-import', {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  loadDemoProject: () => request<Project & { sample_bug?: any }>('/projects/demo', { method: 'POST' }),
  getProjectFiles: (projectId: string) => request<{ files: { path: string; name: string; is_dir: boolean; size: number }[] }>(`/projects/${projectId}/files`),
  getFileContent: (projectId: string, path: string) =>
    request<{ path: string; content: string }>(`/projects/${projectId}/file-content?path=${encodeURIComponent(path)}`),

  // Autonomous Debugging Jobs
  getJobs: () => request<{ stats: DashboardStats; jobs: any[] }>('/jobs'),
  createJob: (data: {
    project_id: string;
    title: string;
    description: string;
    error_traceback?: string;
    expected_behavior?: string;
    actual_behavior?: string;
    affected_file?: string;
    model_name?: string;
    mock_sandbox?: boolean;
  }) => request<{ id: string; status: string; current_stage: string; current_attempt: number; max_attempts: number }>('/jobs', {
    method: 'POST',
    body: JSON.stringify(data),
  }),
  getJobDetails: (jobId: string) => request<JobDetails>(`/jobs/${jobId}`),
  getJobReport: (jobId: string, format = 'markdown') => request<{ report_markdown?: string }>(`/jobs/${jobId}/report?format=${format}`),
  cancelJob: (jobId: string) => request<{ success: boolean }>(`/jobs/${jobId}/cancel`, { method: 'POST' }),

  // Patches & Rollbacks
  getPatch: (patchId: string) => request<any>(`/patches/${patchId}`),
  approvePatch: (patchId: string) => request<{ success: boolean }>(`/patches/${patchId}/approve`, { method: 'POST' }),
  rejectPatch: (patchId: string) => request<{ success: boolean }>(`/patches/${patchId}/reject`, { method: 'POST' }),
  rollbackPatch: (patchId: string) => request<{ success: boolean }>(`/patches/${patchId}/rollback`, { method: 'POST' }),

  // Settings
  getSettings: () => request<any>('/settings'),
  updateSettings: (data: any) => request<{ success: boolean }>('/settings', { method: 'PATCH', body: JSON.stringify(data) }),
};
