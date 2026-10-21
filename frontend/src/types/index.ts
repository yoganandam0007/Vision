export interface ProviderInfo {
  id: string;
  name: string;
  requires_key: boolean;
  base_url: string;
  masked_key: string;
  status: 'connected' | 'disconnected' | 'error';
  available_models: string[];
  error_message?: string;
  last_tested?: string;
}

export interface AgentRun {
  id: string;
  node_id: string;
  name: string;
  provider: string;
  model: string;
  role: string;
  status: 'waiting' | 'running' | 'completed' | 'failed' | 'skipped';
  duration_ms: number;
  output?: string;
  prompt_tokens: number;
  completion_tokens: number;
  error_message?: string;
}

export interface WorkflowRunDetails {
  id: string;
  task_type: string;
  prompt: string;
  status: 'queued' | 'running' | 'completed' | 'failed' | 'cancelled';
  final_result?: string;
  started_at?: string;
  finished_at?: string;
  total_prompt_tokens: number;
  total_completion_tokens: number;
  estimated_cost_usd: number;
  error_message?: string;
  agents: AgentRun[];
}

export interface WorkflowNode {
  id: string;
  name: string;
  provider: string;
  model: string;
  role: string;
  instructions: string;
  execution_mode: string;
  dependencies: string[];
  timeout_seconds: number;
  max_output_tokens: number;
}

export interface WorkflowEdge {
  id: string;
  source: string;
  target: string;
}

export interface WorkflowTemplate {
  id: string;
  title: string;
  description: string;
  task_type: string;
  nodes: WorkflowNode[];
  edges: WorkflowEdge[];
}

export interface CompareResult {
  prompt: string;
  total_duration_ms: number;
  results: {
    provider: string;
    model: string;
    success: boolean;
    content: string;
    error?: string;
    duration_ms: number;
    prompt_tokens: number;
    completion_tokens: number;
    estimated_cost_usd: number;
  }[];
}

export interface UserMemory {
  id: string;
  title: string;
  content: string;
  category: string;
  version: number;
  created_at?: string;
  updated_at?: string;
}

export interface VerifiedMemory {
  id: string;
  bug_title: string;
  root_cause: string;
  patch_id: string;
  verification_status: string;
  version: number;
  created_at?: string;
}

export interface Project {
  id: string;
  name: string;
  source_type: string;
  file_count: number;
  created_at?: string;
}

export interface Attempt {
  id: string;
  attempt_number: number;
  status: string;
  analysis_summary?: string;
  patch?: {
    id: string;
    diff: string;
    content_hash: string;
    validation_status: string;
    is_applied: boolean;
    is_approved: boolean;
  };
  test_run?: {
    id: string;
    passed: boolean;
    exit_code: number;
    stdout: string;
    stderr: string;
    duration_ms: number;
    infra_error: boolean;
  };
}

export interface JobDetails {
  id: string;
  status: string;
  current_stage: string;
  current_attempt: number;
  max_attempts: number;
  model_name: string;
  failure_reason?: string;
  started_at?: string;
  finished_at?: string;
  attempts: Attempt[];
}

export interface DashboardStats {
  total_jobs: number;
  verified_fixes: number;
  unresolved_issues: number;
  average_patch_attempts: number;
  actual_test_pass_rate: number;
}

export interface ReadinessStatus {
  ready: boolean;
  dependencies: {
    sqlite: { status: string; message: string };
    chromadb: { status: string; message: string };
    ollama: { status: string; message: string; installed_models?: string[] };
    docker: { status: string; message: string };
  };
}
