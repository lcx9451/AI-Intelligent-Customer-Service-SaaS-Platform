export interface Ticket {
  id: string
  ticket_number: string
  customer_id: string
  session_id: string | null
  title: string
  description: string
  category: "logistics" | "product" | "return" | "technical" | "account" | "complaint" | "other"
  priority: "p0" | "p1" | "p2" | "p3"
  status: "open" | "in_progress" | "resolved" | "closed" | "pending_review"
  assigned_to: string | null
  ai_category_confidence: number
  sla_deadline: string
  created_at: string
  updated_at: string
  tenant_id: string
}

export interface CreateTicketRequest {
  customer_id: string
  session_id?: string
  title: string
  description: string
  category: string
  priority: string
}

export interface AssignTicketRequest {
  assignee_id: string
}

export type TicketCategory = Ticket["category"]
export type TicketPriority = Ticket["priority"]
export type TicketStatus = Ticket["status"]
