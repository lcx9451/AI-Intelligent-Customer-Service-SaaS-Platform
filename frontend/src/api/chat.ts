import client from "@/lib/axios"

export interface ChatMessageRequest {
    session_id?: string
    content: string
    language?: string
    channel?: string
}

export interface ChatMessageResponse {
    session_id: string
    message_id: string
    reply: string
    reply_id: string
    intent?: string
    confidence: number
    sentiment?: string
    needs_human: boolean
    sources: string[]
    model_used: string
}

export interface ChatHistoryItem {
    id: string
    sender_type: string
    content: string
    intent?: string
    confidence?: number
    sentiment?: string
    created_at: string
    metadata?: Record<string, any>
}

export function sendChatMessage(data: ChatMessageRequest) {
    return client.post<{ code: string; data: ChatMessageResponse }>("/chat", data)
}

export function getChatHistory(sessionId: string, limit = 50, offset = 0) {
    return client.get<{ code: string; data: { messages: ChatHistoryItem[] } }>(`/chat/${sessionId}/history`, {
        params: { limit, offset },
    })
}
