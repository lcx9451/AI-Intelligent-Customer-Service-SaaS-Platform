import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { marketingApi } from "@/api/marketing"
import type { MarketingStrategy, MarketingBudget } from "@/types/api"

export const marketingKeys = {
  all: ["marketing"] as const,
  strategies: (params?: Record<string, unknown>) => [...marketingKeys.all, "strategies", params] as const,
  rules: () => [...marketingKeys.all, "rules"] as const,
  calendar: (start_date?: string, end_date?: string) => [...marketingKeys.all, "calendar", start_date, end_date] as const,
  budgets: () => [...marketingKeys.all, "budgets"] as const,
}

export function useMarketingStrategies(params?: { page?: number; limit?: number; status?: string }) {
  return useQuery({
    queryKey: marketingKeys.strategies(params),
    queryFn: () => marketingApi.listStrategies(params).then(r => r.data),
    staleTime: 60_000,
  })
}

export function useMarketingRule(id: string) {
  return useQuery({
    queryKey: marketingKeys.rules(),
    queryFn: () => marketingApi.listRules().then(r => {
      const items = r.data.data?.items || []
      return items.find((rule: any) => rule.id === id) || null
    }),
    enabled: !!id,
    staleTime: 60_000,
  })
}

export function useMarketingCalendar(params?: { start_date?: string; end_date?: string }) {
  return useQuery({
    queryKey: marketingKeys.calendar(params?.start_date, params?.end_date),
    queryFn: () => {
      const startDate = params?.start_date ?? new Date(Date.now() - 30 * 24 * 60 * 60 * 1000).toISOString().split('T')[0]
      const endDate = params?.end_date ?? new Date().toISOString().split('T')[0]
      return marketingApi.getCalendar(startDate, endDate).then(r => r.data)
    },
    staleTime: 120_000,
  })
}

export function useMarketingBudgets() {
  return useQuery({
    queryKey: marketingKeys.budgets(),
    queryFn: () => marketingApi.getBudget().then(r => r.data),
    staleTime: 60_000,
  })
}

export function useCreateMarketingStrategy() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: Omit<MarketingStrategy, "id" | "created_at" | "updated_at">) =>
      marketingApi.createStrategy(data).then(r => r.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: marketingKeys.all })
    },
  })
}

export function useUpdateMarketingStrategy() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: Partial<MarketingStrategy> }) =>
      marketingApi.updateStrategy(id, data).then(r => r.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: marketingKeys.all })
    },
  })
}

export function useDeleteMarketingStrategy() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => marketingApi.deleteStrategy(id).then(r => r.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: marketingKeys.all })
    },
  })
}

export function useUpdateMarketingBudget() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ strategy_id, budget_data }: { strategy_id: string; budget_data: Record<string, unknown> }) =>
      marketingApi.updateBudget(strategy_id, budget_data).then(r => r.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: marketingKeys.all })
    },
  })
}
