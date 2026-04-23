import { useQuery } from "@tanstack/react-query"
import { dashboardApi } from "@/api/dashboard"

export const dashboardKeys = {
  all: ["dashboard"] as const,
  realtimeMetrics: () => [...dashboardKeys.all, "realtime"] as const,
  roiAnalysis: (period?: string) => [...dashboardKeys.all, "roi", period] as const,
  prediction: (metric?: string) => [...dashboardKeys.all, "prediction", metric] as const,
  abTests: () => [...dashboardKeys.all, "ab-tests"] as const,
  channelCompare: () => [...dashboardKeys.all, "channel-compare"] as const,
}

export function useRealtimeMetrics() {
  return useQuery({
    queryKey: dashboardKeys.realtimeMetrics(),
    queryFn: () => dashboardApi.getRealtime().then(r => r.data),
    refetchInterval: 5_000,
    staleTime: 5_000,
  })
}

export function useROIAnalysis(period?: string) {
  return useQuery({
    queryKey: dashboardKeys.roiAnalysis(period),
    queryFn: () => dashboardApi.getROI(period).then(r => r.data),
    staleTime: 60_000,
  })
}

export function usePrediction(metric?: string) {
  return useQuery({
    queryKey: dashboardKeys.prediction(metric),
    queryFn: () => dashboardApi.getPredictions(metric).then(r => r.data),
    staleTime: 120_000,
  })
}

export function useABTests() {
  return useQuery({
    queryKey: dashboardKeys.abTests(),
    queryFn: () => dashboardApi.getABTests().then(r => r.data),
    staleTime: 60_000,
  })
}

export function useChannelCompare() {
  return useQuery({
    queryKey: dashboardKeys.channelCompare(),
    queryFn: () => dashboardApi.getChannelComparison().then(r => r.data),
    staleTime: 60_000,
  })
}
