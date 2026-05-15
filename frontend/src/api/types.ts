export interface User {
  id: string
  email: string
  full_name: string
  is_active: boolean
}

export interface Organization {
  id: string
  name: string
  slug: string
}

export interface AuthResponse {
  access_token: string
  token_type: string
  user: User
  organizations: Organization[]
  active_organization_id: string
}

export interface Project {
  id: string
  organization_id: string
  name: string
  description: string
  created_at: string
}

export interface Requirement {
  id: string
  organization_id: string
  project_id: string
  title: string
  description: string
  priority: string
  status: string
  created_at: string
}

export interface AgentRun {
  id: string
  organization_id: string
  project_id: string
  requirement_id: string
  status: string
  current_agent?: string | null
  summary: string
  error?: string | null
  created_at: string
  updated_at: string
}

export interface Task {
  id: string
  project_id: string
  requirement_id: string
  run_id?: string | null
  title: string
  description: string
  agent_role: string
  status: string
  sort_order: number
}

export interface Artifact {
  id: string
  run_id: string
  kind: string
  name: string
  content: string
  metadata_json: Record<string, unknown>
  created_at: string
}

export interface AgentMessage {
  id: string
  run_id: string
  agent_role: string
  content: string
  metadata_json: Record<string, unknown>
  created_at: string
}

export interface ToolCall {
  id: string
  run_id: string
  tool_name: string
  input_json: Record<string, unknown>
  output_json: Record<string, unknown>
  status: string
  created_at: string
}

export interface Deployment {
  id: string
  run_id: string
  environment: string
  status: string
  plan: string
  logs: string
}

export interface TokenUsage {
  id: string
  run_id?: string | null
  model: string
  prompt_tokens: number
  completion_tokens: number
  total_tokens: number
  cost_cents: number
  created_at: string
}

export interface RunDetail {
  run: AgentRun
  requirement: Requirement
  tasks: Task[]
  messages: AgentMessage[]
  tool_calls: ToolCall[]
  artifacts: Artifact[]
  deployments: Deployment[]
  token_usage: TokenUsage[]
}

export interface KnowledgeDocument {
  id: string
  organization_id: string
  project_id?: string | null
  title: string
  source: string
  created_at: string
}

export interface SystemLog {
  id: string
  level: string
  source: string
  message: string
  analysis: string
  created_at: string
}

export interface PlatformConfig {
  app_name: string
  app_env: string
  ai_provider_mode: string
  openai_model: string
  openai_embedding_model: string
  workflows_inline: boolean
  sandbox_require_docker: boolean
  docker_available: boolean
}

