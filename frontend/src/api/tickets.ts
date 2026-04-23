import axiosInstance from "@/lib/axios"
import type {
  ApiResponse,
  PaginatedResponse,
  Ticket,
  TicketCreate,
  TicketUpdate,
  SLAMetrics,
} from "@/types/api"

export const ticketsApi = {
  list: (params?: { page?: number; limit?: number; status?: string; priority?: string; assigned_to?: string }) =>
    axiosInstance.get<ApiResponse<PaginatedResponse<Ticket>>>("/tickets", { params }),

  get: (id: string) =>
    axiosInstance.get<ApiResponse<Ticket>>(`/tickets/${id}`),

  create: (data: TicketCreate) =>
    axiosInstance.post<ApiResponse<Ticket>>("/tickets", data),

  update: (id: string, data: TicketUpdate) =>
    axiosInstance.put<ApiResponse<Ticket>>(`/tickets/${id}`, data),

  delete: (id: string) =>
    axiosInstance.delete<ApiResponse<null>>(`/tickets/${id}`),

  getSLAMetrics: (time_range?: string) =>
    axiosInstance.get<ApiResponse<SLAMetrics>>("/tickets/sla-metrics", { params: { time_range } }),

  remind: (id: string) =>
    axiosInstance.post<ApiResponse<Ticket>>(`/tickets/${id}/reminder`, {}),

  merge: (id: string, target_ticket_id: string) =>
    axiosInstance.post<ApiResponse<Ticket>>(`/tickets/${id}/merge`, { target_ticket_id }),

  split: (id: string, descriptions: string[]) =>
    axiosInstance.post<ApiResponse<Ticket[]>>(`/tickets/${id}/split`, { descriptions }),
}

export default ticketsApi
