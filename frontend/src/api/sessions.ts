import client from "@/lib/axios"
import type { Session, CreateSessionRequest, UpdateSessionStatusRequest } from "@/types/session"
import type { ApiResponse, PaginatedResponse } from "@/types/api"

export type { CreateSessionRequest, UpdateSessionStatusRequest } from "@/types/session"

export interface SessionListParams {
  page?: number
  limit?: number
  status?: string
  customer_id?: string
  channel?: string
}

export const sessionsApi = {
  list: (params: SessionListParams) =>
    client.get<unknown, ApiResponse<PaginatedResponse<Session>>>("/sessions", { params }),

  create: (data: CreateSessionRequest) =>
    client.post<unknown, ApiResponse<Session>>("/sessions", data),

  get: (id: string) =>
    client.get<unknown, ApiResponse<Session>>(`/sessions/${id}`),

  updateStatus: (id: string, data: UpdateSessionStatusRequest) =>
    client.patch<unknown, ApiResponse<Session>>(`/sessions/${id}/status`, data),
}
