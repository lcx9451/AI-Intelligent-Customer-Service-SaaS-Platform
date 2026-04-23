import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { ticketsApi } from "@/api/tickets"
import type { TicketCreate, TicketUpdate } from "@/types/api"

export const ticketKeys = {
  all: ["tickets"] as const,
  list: (params?: Record<string, unknown>) => [...ticketKeys.all, "list", params] as const,
  detail: (id: string) => [...ticketKeys.all, "detail", id] as const,
  slaMetrics: (time_range?: string) => [...ticketKeys.all, "sla", time_range] as const,
}

export function useTickets(params?: { page?: number; limit?: number; status?: string; priority?: string; assigned_to?: string }) {
  return useQuery({
    queryKey: ticketKeys.list(params),
    queryFn: () => ticketsApi.list(params).then(r => r.data),
    staleTime: 30_000,
  })
}

export function useTicket(id: string) {
  return useQuery({
    queryKey: ticketKeys.detail(id),
    queryFn: () => ticketsApi.get(id).then(r => r.data),
    staleTime: 30_000,
    enabled: !!id,
  })
}

export function useSLAMetrics(time_range?: string) {
  return useQuery({
    queryKey: ticketKeys.slaMetrics(time_range),
    queryFn: () => ticketsApi.getSLAMetrics(time_range).then(r => r.data),
    staleTime: 60_000,
  })
}

export function useCreateTicket() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: TicketCreate) => ticketsApi.create(data).then(r => r.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ticketKeys.all })
    },
  })
}

export function useUpdateTicket() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: TicketUpdate }) =>
      ticketsApi.update(id, data).then(r => r.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ticketKeys.all })
    },
  })
}

export function useDeleteTicket() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => ticketsApi.delete(id).then(r => r.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ticketKeys.all })
    },
  })
}

export function useRemindTicket() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => ticketsApi.remind(id).then(r => r.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ticketKeys.all })
    },
  })
}

export function useMergeTicket() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, target_ticket_id }: { id: string; target_ticket_id: string }) =>
      ticketsApi.merge(id, target_ticket_id).then(r => r.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ticketKeys.all })
    },
  })
}

export function useSplitTicket() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, descriptions }: { id: string; descriptions: string[] }) =>
      ticketsApi.split(id, descriptions).then(r => r.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ticketKeys.all })
    },
  })
}
