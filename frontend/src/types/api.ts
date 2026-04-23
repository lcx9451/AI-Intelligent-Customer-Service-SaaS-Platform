export interface PaginationParams {
  page: number
  limit: number
}

export interface PaginationResponse {
  page: number
  limit: number
  total: number
  has_next: boolean
  has_prev: boolean
}

export interface PaginatedResponse<T> {
  items: T[]
  pagination: PaginationResponse
}

export interface ApiResponse<T = unknown> {
  code: number
  message: string
  data: T
  timestamp: string
  request_id: string
  errors?: Array<{ field: string; message: string; code: string }>
}

export interface User {
  id: string
  email: string
  full_name: string
  role: string
  tenant_id: string
  is_active: boolean
  created_at: string
}

export interface LoginRequest {
  email: string
  password: string
}

export interface LoginResponse {
  access_token: string
  token_type: string
  user: User
}

export interface PasswordChangeRequest {
  old_password: string
  new_password: string
}

export interface PasswordResetRequest {
  email: string
}

export interface PasswordResetConfirmRequest {
  token: string
  new_password: string
}

export interface RefreshTokenRequest {
  refresh_token: string
}

export interface Role {
  name: string
  label: string
  description: string
  permissions: string[]
}

export interface Session {
  id: string
  customer_id: string
  channel: string
  language: string
  status: string
  mode: string
  title?: string
  sentiment: string
  created_at: string
  updated_at: string
  assigned_to?: string
  metadata?: Record<string, unknown>
}

export interface SessionCreate {
  customer_id: string
  channel: string
  language?: string
  title?: string
}

export interface Message {
  id: string
  session_id: string
  role: string
  content: string
  language?: string
  translated_content?: string
  translated_language?: string
  metadata?: Record<string, unknown>
  created_at: string
}

export interface MessageCreate {
  session_id: string
  content: string
  language?: string
}

export interface Ticket {
  id: string
  ticket_number: string
  session_id?: string
  customer_id: string
  title: string
  description: string
  category: string
  priority: string
  status: string
  assigned_to?: string
  ai_category_confidence?: number
  sla_deadline?: string
  metadata?: Record<string, unknown>
  created_at: string
  updated_at: string
}

export interface TicketCreate {
  session_id?: string
  customer_id: string
  title: string
  description: string
  category?: string
  priority?: string
}

export interface TicketUpdate {
  title?: string
  description?: string
  category?: string
  priority?: string
  status?: string
  assigned_to?: string
}

export interface IntentResult {
  intent: string
  confidence: number
  entities: Record<string, unknown>
  language?: string
}

export interface SentimentResult {
  sentiment: string
  score: number
  keywords: string[]
}

export interface SuggestionResult {
  reply: string
  confidence: number
  sources?: string[]
}

export interface VisionResult {
  description: string
  labels: string[]
  confidence: number
  model_used: string
}

export interface SpeechResult {
  text: string
  language: string
  confidence: number
  model_used: string
}

export interface DocumentResult {
  extracted_text: string
  summary: string
  file_type: string
  model_used: string
}

export interface OCRResult {
  text: string
  confidence: number
  language: string
  model_used: string
}

export interface VideoAnalysisResult {
  video_url: string
  analysis_type: string
  frames_analyzed: number
  summary: string
  model_used: string
}

export interface TranslateRequest {
  text: string
  source_lang: string
  target_lang: string
}

export interface TranslateResult {
  translated_text: string
  source_lang: string
  target_lang: string
}

export interface BatchTranslateRequest {
  texts: string[]
  source_lang: string
  target_lang: string
}

export interface BatchTranslateResult {
  results: Array<{
    original: string
    translated: string
    status: string
  }>
  source_lang: string
  target_lang: string
}

export interface LanguageDetectionResult {
  detected_language: string
  confidence: number
}

export interface Customer {
  id: string
  external_id: string
  name?: string
  email?: string
  phone?: string
  country?: string
  language?: string
  value_tier?: string
  tags?: string[]
  metadata?: Record<string, unknown>
  created_at: string
  updated_at: string
}

export interface CustomerCreate {
  external_id: string
  name?: string
  email?: string
  phone?: string
  country?: string
  language?: string
}

export interface CustomerProfile {
  id: string
  name?: string
  email?: string
  interaction_count: number
  total_tickets: number
  avg_sentiment: number
  value_tier: string
  preferred_language: string
  preferred_channels: string[]
  tags: string[]
  sentiment_trend: Array<{ date: string; score: number }>
}

export interface Channel {
  id: string
  name: string
  channel_type: string
  is_active: boolean
  config?: Record<string, unknown>
  created_at: string
  updated_at: string
}

export interface ChannelHealth {
  channel_type: string
  status: string
  last_check?: string
  latency_ms: number
  is_healthy: boolean
}

export interface ChannelAnalytics {
  channel_type: string
  total_messages: number
  active_sessions: number
  avg_response_time_ms: number
  error_rate: number
  time_range: string
}

export interface MarketingStrategy {
  id: string
  name: string
  strategy_type: string
  status: string
  message_template?: string
  trigger_rules?: Record<string, unknown>
  budget?: { allocated: number; spent: number }
  created_at: string
  updated_at: string
}

export interface MarketingRule {
  id: string
  name: string
  rule_type: string
  conditions: Record<string, unknown>
  actions: Record<string, unknown>
  is_active: boolean
  created_at: string
}

export interface MarketingCalendarEvent {
  id: string
  title: string
  type: string
  status: string
  scheduled_date?: string
}

export interface MarketingBudget {
  total_budget: number
  spent_budget: number
  remaining_budget: number
  utilization_rate: number
  budget_by_type: Record<string, { allocated: number; spent: number }>
}

export interface ComplianceReport {
  id: string
  report_type: string
  status: string
  findings: Record<string, unknown>
  created_at: string
}

export interface MaskingConfig {
  enabled: boolean
  patterns: string[]
  replacement: string
}

export interface Consent {
  id: string
  user_id: string
  consent_type: string
  granted: boolean
  granted_at?: string
  revoked_at?: string
}

export interface DashboardMetrics {
  total_sessions: number
  active_sessions: number
  total_tickets: number
  open_tickets: number
  ai_auto_resolve_rate: number
  avg_response_time_ms: number
  customer_satisfaction: number
  sentiment_distribution: Record<string, number>
  channel_distribution: Record<string, number>
}

export interface RealtimeMetrics {
  active_sessions: number
  agents_online: number
  avg_response_time_ms: number
  current_queue_length: number
  messages_per_minute: number
  ai_resolution_rate: number
  sentiment_distribution: Record<string, number>
}

export interface ROIMetrics {
  time_range: string
  ai_cost_saved: number
  human_hours_saved: number
  resolution_rate_improvement: number
  customer_satisfaction_delta: number
  roi_percentage: number
  payback_months: number
}

export interface PredictionResult {
  prediction_type: string
  horizon: string
  predictions: {
    volume: number[]
    confidence: number
    trend: string
  }
  recommendations: string[]
}

export interface ABTest {
  id: string
  name: string
  status: string
  variant_a: string
  variant_b: string
  conversion_rate_a: number
  conversion_rate_b: number
  sample_size: number
  created_at: string
}

export interface PromptTemplate {
  id: string
  name: string
  type: string
  content: string
  version: number
  is_active: boolean
  variables?: string[]
  created_at: string
}

export interface IntentConfig {
  enabled: boolean
  threshold: number
  intents: Array<{ name: string; keywords: string[] }>
}

export interface SentimentWarningRule {
  id: string
  name: string
  condition: string
  threshold: number
  action: string
  is_active: boolean
  created_at: string
}

export interface ApiKey {
  id: string
  name: string
  key_prefix: string
  permissions: string[]
  is_active: boolean
  last_used_at?: string
  expires_at?: string
  created_at: string
}

export interface WebhookConfig {
  id: string
  url: string
  events: string[]
  is_active: boolean
  secret?: string
  created_at: string
}

export interface SDKInfo {
  name: string
  version: string
  language: string
  description: string
  install_command: string
  docs_url: string
}

export interface SystemConfig {
  key: string
  value: string
  description: string
  updated_at: string
}

export interface AuditLog {
  id: string
  user_id: string
  action: string
  resource_type: string
  resource_id?: string
  ip_address?: string
  created_at: string
}

export interface SystemMonitoring {
  status: string
  uptime_hours: number
  cpu_usage_percent: number
  memory_usage_percent: number
  disk_usage_percent: number
  active_connections: number
  requests_per_second: number
  avg_response_time_ms: number
}

export interface FileUpload {
  file_id: string
  file_name: string
  file_url: string
  download_url: string
  file_type: string
  size: number
}

export interface SLAMetrics {
  total_tickets: number
  resolved_tickets: number
  breached_tickets: number
  sla_compliance: number
  resolution_rate: number
  time_range: string
}

export interface ChannelComparison {
  channels: Array<{
    name: string
    sessions: number
    avg_response_time: number
    satisfaction: number
    ai_resolution_rate: number
  }>
}

export interface SandboxEndpoints {
  endpoints: Record<string, {
    methods: string[]
    description: string
    required_params?: Record<string, string[]>
  }>
}
