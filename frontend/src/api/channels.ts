import axiosInstance from "@/lib/axios"
import type {
  ApiResponse,
  PaginatedResponse,
  Channel,
  ChannelHealth,
  ChannelAnalytics,
} from "@/types/api"

export const channelApi = {
  listChannels: (params?: { page?: number; limit?: number }) =>
    axiosInstance.get<ApiResponse<PaginatedResponse<Channel>>>("/channels", { params }),

  createChannel: (data: { name: string; channel_type: string; config?: Record<string, unknown> }) =>
    axiosInstance.post<ApiResponse<Channel>>("/channels", null, { params: data }),

  updateChannel: (id: string, config: Record<string, unknown>) =>
    axiosInstance.put<ApiResponse<Channel>>(`/channels/${id}`, config),

  deleteChannel: (id: string) =>
    axiosInstance.delete<ApiResponse<null>>(`/channels/${id}`),

  getHealth: (id: string) =>
    axiosInstance.get<ApiResponse<ChannelHealth>>(`/channels/${id}/health`),

  getAnalytics: (id: string, time_range?: string) =>
    axiosInstance.get<ApiResponse<ChannelAnalytics>>(`/channels/${id}/analytics`, { params: { time_range } }),

  whatsappWebhook: (data: Record<string, unknown>) =>
    axiosInstance.post<ApiResponse<unknown>>("/channels/whatsapp/webhook", data),

  facebookWebhook: (data: Record<string, unknown>) =>
    axiosInstance.post<ApiResponse<unknown>>("/channels/facebook/webhook", data),

  wecomWebhook: (data: Record<string, unknown>) =>
    axiosInstance.post<ApiResponse<unknown>>("/channels/wecom/webhook", data),

  dingtalkWebhook: (data: Record<string, unknown>) =>
    axiosInstance.post<ApiResponse<unknown>>("/channels/dingtalk/webhook", data),
}

export default channelApi
