import axiosInstance from "@/lib/axios"
import type {
  ApiResponse,
  PaginatedResponse,
  MarketingStrategy,
  MarketingRule,
  MarketingCalendarEvent,
  MarketingBudget,
} from "@/types/api"

export const marketingApi = {
  listStrategies: (params?: { page?: number; limit?: number; type?: string }) =>
    axiosInstance.get<ApiResponse<PaginatedResponse<MarketingStrategy>>>("/marketing/strategies", { params }),

  createStrategy: (data: Omit<MarketingStrategy, "id" | "created_at" | "updated_at">) =>
    axiosInstance.post<ApiResponse<MarketingStrategy>>("/marketing/strategies", data),

  updateStrategy: (id: string, data: Partial<MarketingStrategy>) =>
    axiosInstance.put<ApiResponse<MarketingStrategy>>(`/marketing/strategies/${id}`, data),

  deleteStrategy: (id: string) =>
    axiosInstance.delete<ApiResponse<null>>(`/marketing/strategies/${id}`),

  listRules: (params?: { page?: number; limit?: number }) =>
    axiosInstance.get<ApiResponse<PaginatedResponse<MarketingRule>>>("/marketing/rules", { params }),

  createRule: (data: Omit<MarketingRule, "id" | "created_at">) =>
    axiosInstance.post<ApiResponse<MarketingRule>>("/marketing/rules", data),

  updateRule: (id: string, data: Partial<MarketingRule>) =>
    axiosInstance.put<ApiResponse<MarketingRule>>(`/marketing/rules/${id}`, data),

  deleteRule: (id: string) =>
    axiosInstance.delete<ApiResponse<null>>(`/marketing/rules/${id}`),

  getCalendar: (start_date: string, end_date: string) =>
    axiosInstance.get<ApiResponse<{ events: MarketingCalendarEvent[]; total_events: number }>>("/marketing/calendar", {
      params: { start_date, end_date },
    }),

  getBudget: () =>
    axiosInstance.get<ApiResponse<MarketingBudget>>("/marketing/budgets"),

  updateBudget: (strategy_id: string, budget_data: Record<string, unknown>) =>
    axiosInstance.put<ApiResponse<unknown>>(`/marketing/budgets/${strategy_id}`, budget_data),
}

export default marketingApi
