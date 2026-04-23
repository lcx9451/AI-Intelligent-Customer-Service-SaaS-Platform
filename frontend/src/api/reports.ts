import client from "@/lib/axios"
import type { ApiResponse } from "@/types/api"

export interface ReportDataItem {
    date: string
    sessions: number
    ai_handled: number
    agent_handled: number
}

export interface ReportSummary {
    total_sessions: number
    total_tickets: number
    resolved_tickets: number
    ai_handled: number
    agent_handled: number
    resolution_rate: number
    ai_rate: number
    start_date: string
    end_date: string
}

export interface ReportDataResponse {
    items: ReportDataItem[]
    summary: ReportSummary
}

export const reportApi = {
    getReportData(params: { time_range?: string; start_date?: string; end_date?: string }) {
        return client.get<ApiResponse<ReportDataResponse>>("/dashboard/reports/data", { params })
    },

    listReports(params: { page?: number; limit?: number }) {
        return client.get<ApiResponse<{ items: any[]; total: number }>>("/dashboard/reports", { params })
    },

    downloadReport(reportId: string) {
        return client.get<ApiResponse<{ file_url: string }>>(`/dashboard/reports/${reportId}/download`)
    },
}
