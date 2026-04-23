import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { reportApi } from "@/api/reports"

export function useReportData(params: { time_range?: string; start_date?: string; end_date?: string }) {
    return useQuery({
        queryKey: ["reports/data", params],
        queryFn: () => reportApi.getReportData(params),
        staleTime: 30000,
    })
}

export function useReports() {
    return useQuery({
        queryKey: ["reports"],
        queryFn: () => reportApi.listReports({ page: 1, limit: 20 }),
        staleTime: 60000,
    })
}

export function useDownloadReport() {
    return useMutation({
        mutationFn: (reportId: string) => reportApi.downloadReport(reportId),
    })
}
