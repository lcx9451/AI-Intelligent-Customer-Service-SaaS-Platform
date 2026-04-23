export interface Session {
  id: string
  customer_id: string
  status: "active" | "closed" | "transferred" | "pending"
  language: string
  channel: "website" | "whatsapp" | "facebook" | "email" | "app" | "wechat"
  ai_confidence: number
  sentiment: "satisfied" | "neutral" | "dissatisfied" | "angry"
  context_summary: string
  title?: string
  metadata?: Record<string, unknown>
  created_at: string
  updated_at: string
  tenant_id: string
}

export interface CreateSessionRequest {
  customer_id: string
  language?: string
  channel: string
}

export interface UpdateSessionStatusRequest {
  status: string
}

export interface Message {
  id: string
  session_id: string
  sender_type: "customer" | "ai" | "agent"
  content: string
  ai_intent?: string
  sentiment?: string
  created_at: string
}
