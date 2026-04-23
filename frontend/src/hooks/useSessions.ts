import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { sessionsApi } from "@/api/sessions"
import type { SessionListParams, CreateSessionRequest, UpdateSessionStatusRequest } from "@/api/sessions"

export const sessionKeys = {
  all: ["sessions"] as const,
  list: (params: SessionListParams) => [...sessionKeys.all, "list", params] as const,
  detail: (id: string) => [...sessionKeys.all, "detail", id] as const,
}

export function useSessions(params: SessionListParams) {
  return useQuery({
    queryKey: sessionKeys.list(params),
    queryFn: () => sessionsApi.list(params),
    staleTime: 30_000,
  })
}

export function useSession(id: string) {
  return useQuery({
    queryKey: sessionKeys.detail(id),
    queryFn: () => sessionsApi.get(id),
    staleTime: 30_000,
  })
}

export function useCreateSession() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: CreateSessionRequest) => sessionsApi.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: sessionKeys.all })
    },
  })
}

export function useUpdateSessionStatus() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: UpdateSessionStatusRequest }) =>
      sessionsApi.updateStatus(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: sessionKeys.all })
    },
  })
}
