import axiosInstance from "@/lib/axios"
import type {
  ApiResponse,
  DashboardMetrics,
  RealtimeMetrics,
  ROIMetrics,
  PredictionResult,
  ABTest,
  ChannelComparison,
} from "@/types/api"

export const dashboardApi = {
  getMetrics: () =>
    axiosInstance.get<ApiResponse<DashboardMetrics>>("/dashboard/metrics"),

  getRealtime: () =>
    axiosInstance.get<ApiResponse<RealtimeMetrics>>("/dashboard/realtime"),

  getROI: (time_range?: string) =>
    axiosInstance.get<ApiResponse<ROIMetrics>>("/dashboard/roi", { params: { time_range } }),

  getPredictions: (prediction_type?: string, horizon?: string) =>
    axiosInstance.get<ApiResponse<PredictionResult>>("/dashboard/predictions", { params: { prediction_type, horizon } }),

  getChannelComparison: (time_range?: string) =>
    axiosInstance.get<ApiResponse<ChannelComparison>>("/dashboard/channel-comparison", { params: { time_range } }),

  getABTests: (params?: { page?: number; limit?: number }) =>
    axiosInstance.get<ApiResponse<{ items: ABTest[]; total: number }>>("/dashboard/ab-tests", { params }),

  createABTest: (test: Omit<ABTest, "id" | "created_at">) =>
    axiosInstance.post<ApiResponse<ABTest>>("/dashboard/ab-tests", test),

  updateABTest: (id: string, test: Partial<ABTest>) =>
    axiosInstance.put<ApiResponse<ABTest>>(`/dashboard/ab-tests/${id}`, test),
}

export default dashboardApi
