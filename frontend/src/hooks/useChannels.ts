import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { channelApi } from "@/api/channels"

export const channelKeys = {
  all: ["channels"] as const,
  list: (params?: { page?: number; limit?: number }) => [...channelKeys.all, "list", params] as const,
  detail: (id: string) => [...channelKeys.all, "detail", id] as const,
  health: (id: string) => [...channelKeys.all, "health", id] as const,
}

export function useChannels(params?: { page?: number; limit?: number }) {
  return useQuery({
    queryKey: channelKeys.list(params),
    queryFn: () => channelApi.listChannels(params).then(r => r.data),
    staleTime: 60_000,
  })
}

export function useChannel(id: string) {
  return useQuery({
    queryKey: channelKeys.detail(id),
    queryFn: () => channelApi.listChannels().then(r => {
      const item = r.data.data?.items?.find((c: any) => c.id === id)
      return item || null
    }),
    staleTime: 60_000,
    enabled: !!id,
  })
}

export function useChannelHealth(id: string) {
  return useQuery({
    queryKey: channelKeys.health(id),
    queryFn: () => channelApi.getHealth(id).then(r => r.data),
    staleTime: 30_000,
    enabled: !!id,
  })
}

export function useCreateChannel() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: { name: string; channel_type: string; config?: Record<string, unknown> }) =>
      channelApi.createChannel(data).then(r => r.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: channelKeys.all })
    },
  })
}

export function useUpdateChannel() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, config }: { id: string; config: Record<string, unknown> }) =>
      channelApi.updateChannel(id, config).then(r => r.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: channelKeys.all })
    },
  })
}

export function useDeleteChannel() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => channelApi.deleteChannel(id).then(r => r.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: channelKeys.all })
    },
  })
}
