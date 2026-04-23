import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { aiApi } from "@/api/ai"
import type { IntentResult, SentimentResult } from "@/types/api"

export const aiKeys = {
  all: ["ai"] as const,
  intent: (text: string) => [...aiKeys.all, "intent", text] as const,
  sentiment: (text: string) => [...aiKeys.all, "sentiment", text] as const,
  prompt: (id: string) => [...aiKeys.all, "prompt", id] as const,
  prompts: () => [...aiKeys.all, "prompts"] as const,
}

export function useIntentRecognition(text: string) {
  return useQuery({
    queryKey: aiKeys.intent(text),
    queryFn: () => aiApi.recognizeIntent(text).then(r => r.data) as Promise<IntentResult>,
    enabled: !!text,
    staleTime: 30_000,
  })
}

export function useSentimentAnalysis(text: string) {
  return useQuery({
    queryKey: aiKeys.sentiment(text),
    queryFn: () => aiApi.analyzeSentiment(text).then(r => r.data) as Promise<SentimentResult>,
    enabled: !!text,
    staleTime: 30_000,
  })
}

export function usePrompts() {
  return useQuery({
    queryKey: aiKeys.prompts(),
    queryFn: () => aiApi.getPrompts().then(r => r.data),
    staleTime: 60_000,
  })
}

export function usePrompt(id: string) {
  return useQuery({
    queryKey: aiKeys.prompt(id),
    queryFn: () => aiApi.getPrompts().then(r => {
      const items = r.data.data?.items ?? []
      return items.find((p: any) => p.id === id) ?? null
    }),
    enabled: !!id,
    staleTime: 60_000,
  })
}

export function useUpdatePrompt() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: Record<string, unknown> }) =>
      aiApi.updatePrompt(id, data as any).then(r => r.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: aiKeys.all })
    },
  })
}

export function useCreatePrompt() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: Record<string, unknown>) => aiApi.createPrompt(data as any).then(r => r.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: aiKeys.all })
    },
  })
}
