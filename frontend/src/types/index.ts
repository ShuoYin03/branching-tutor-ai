// Frontend types matching backend Pydantic schemas

export enum TaskStatus {
  NOT_STARTED = 'not_started',
  IN_PROGRESS = 'in_progress',
  COMPLETED = 'completed',
  BLOCKED = 'blocked'
}

export enum NodeStatus {
  NOT_STARTED = 'not_started',
  IN_PROGRESS = 'in_progress',
  COMPLETED = 'completed',
  BLOCKED = 'blocked',
  SKIPPED = 'skipped'
}

export enum ContextType {
  INSTRUCTION = 'instruction',
  REFERENCE = 'reference',
  EXAMPLE = 'example',
  CONSTRAINT = 'constraint'
}

export enum DifficultyLevel {
  BEGINNER = 'beginner',
  INTERMEDIATE = 'intermediate',
  ADVANCED = 'advanced'
}

// Base interfaces
export interface Task {
  id: string;
  title: string;
  description: string;
  status: TaskStatus;
  difficulty: DifficultyLevel;
  estimated_duration: number; // in minutes
  actual_duration?: number; // in minutes
  created_at: string;
  updated_at: string;
  user_id: string;
  root_node_id?: string;
}

export interface TaskNode {
  id: string;
  task_id: string;
  title: string;
  description: string;
  status: NodeStatus;
  parent_id?: string;
  order_index: number;
  is_leaf: boolean;
  estimated_duration: number; // in minutes
  actual_duration?: number; // in minutes
  created_at: string;
  updated_at: string;
}

export interface Context {
  id: string;
  node_id: string;
  type: ContextType;
  content: string;
  source_url?: string;
  relevance_score: number;
  created_at: string;
  updated_at: string;
}

export interface Bookmark {
  id: string;
  user_id: string;
  task_id?: string;
  node_id?: string;
  title: string;
  description?: string;
  url?: string;
  tags: string[];
  created_at: string;
  updated_at: string;
}

export interface User {
  id: string;
  email: string;
  username: string;
  created_at: string;
  updated_at: string;
}

// Request/Response types for API
export interface CreateTaskRequest {
  title: string;
  description: string;
  difficulty: DifficultyLevel;
  estimated_duration: number;
}

export interface UpdateTaskRequest {
  title?: string;
  description?: string;
  status?: TaskStatus;
  difficulty?: DifficultyLevel;
  estimated_duration?: number;
  actual_duration?: number;
}

export interface CreateNodeRequest {
  task_id: string;
  title: string;
  description: string;
  parent_id?: string;
  order_index: number;
  estimated_duration: number;
}

export interface UpdateNodeRequest {
  title?: string;
  description?: string;
  status?: NodeStatus;
  order_index?: number;
  estimated_duration?: number;
  actual_duration?: number;
}

export interface ChatRequest {
  message: string;
  task_id?: string;
  node_id?: string;
  context_type?: ContextType;
}

export interface ChatResponse {
  response: string;
  suggestions?: string[];
  context_updates?: Context[];
}

export interface SearchRequest {
  query: string;
  task_id?: string;
  filters?: {
    status?: TaskStatus;
    difficulty?: DifficultyLevel;
    date_range?: {
      start: string;
      end: string;
    };
  };
}

export interface SearchResult {
  tasks: Task[];
  nodes: TaskNode[];
  contexts: Context[];
  total_count: number;
}

// Auth types
export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  username: string;
  password: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
  user: User;
}

// API Response wrapper
export interface ApiResponse<T> {
  data: T;
  message?: string;
  success: boolean;
}

// Error types
export interface ApiError {
  detail: string;
  code?: string;
}
