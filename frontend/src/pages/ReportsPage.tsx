import { useState } from "react"
import { Card, Table, Button, DatePicker, Space, message, Tag, Progress, Spin } from "antd"
import {
    FilePdfOutlined,
    FileExcelOutlined,
    RocketOutlined,
    SolutionOutlined,
    SmileOutlined,
    ClockCircleOutlined,
    DownloadOutlined,
    RiseOutlined,
    UserOutlined,
    RobotOutlined,
    TeamOutlined,
} from "@ant-design/icons"
import dayjs from "dayjs"
import { useROIAnalysis } from "@/hooks/useDashboard"
import { useReportData } from "@/hooks/useReports"
import jsPDF from "jspdf"
import autoTable from "jspdf-autotable"

const { RangePicker } = DatePicker

type ReportRow = {
    date: string
    sessions: number
    tickets: number
    resolved: number
    avgResponseTime: string
    satisfaction: number
    aiHandled: number
    agentHandled: number
}

const columns = [
    { title: "日期", dataIndex: "date", key: "date", width: 120 },
    { title: "会话数", dataIndex: "sessions", key: "sessions", sorter: (a: ReportRow, b: ReportRow) => a.sessions - b.sessions },
    { title: "工单数", dataIndex: "tickets", key: "tickets", sorter: (a: ReportRow, b: ReportRow) => a.tickets - b.tickets },
    { title: "已解决", dataIndex: "resolved", key: "resolved", sorter: (a: ReportRow, b: ReportRow) => a.resolved - b.resolved },
    { title: "平均响应时间", dataIndex: "avgResponseTime", key: "avgResponseTime" },
    {
        title: "满意度",
        dataIndex: "satisfaction",
        key: "satisfaction",
        render: (val: number) => (
            <span className={val >= 4.5 ? "text-emerald-600 font-medium" : "text-amber-600 font-medium"}>
                ⭐ {val.toFixed(1)}
            </span>
        ),
        sorter: (a: ReportRow, b: ReportRow) => a.satisfaction - b.satisfaction,
    },
    { title: "AI 处理", dataIndex: "aiHandled", key: "aiHandled" },
    { title: "人工处理", dataIndex: "agentHandled", key: "agentHandled" },
]

function triggerDownload(blob: Blob, filename: string) {
    const url = URL.createObjectURL(blob)
    const a = document.createElement("a")
    a.href = url
    a.download = filename
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
}

function exportToExcel(data: ReportRow[], filename: string) {
    const headers = ["日期", "会话数", "工单数", "已解决", "平均响应时间", "满意度", "AI处理", "人工处理"]
    const csvContent = [
        headers.join(","),
        ...data.map(row =>
            [row.date, row.sessions, row.tickets, row.resolved, row.avgResponseTime, row.satisfaction, row.aiHandled, row.agentHandled].join(",")
        ),
    ].join("\n")

    const blob = new Blob(["\uFEFF" + csvContent], { type: "text/csv;charset=utf-8;" })
    triggerDownload(blob, filename)
}

function exportToPDF(data: ReportRow[], filename: string) {
    const doc = new jsPDF()

    doc.setFontSize(18)
    doc.setTextColor(51, 51, 51)
    doc.text("Effect Report", 105, 20, { align: "center" })

    doc.setFontSize(10)
    doc.setTextColor(128, 128, 128)
    doc.text(`Generated: ${new Date().toLocaleString("zh-CN")}`, 105, 28, { align: "center" })

    autoTable(doc, {
        head: [["Date", "Sessions", "Tickets", "Resolved", "Avg Response", "Satisfaction", "AI Handled", "Agent Handled"]],
        body: data.map(row => [
            row.date,
            String(row.sessions),
            String(row.tickets),
            String(row.resolved),
            row.avgResponseTime,
            String(row.satisfaction),
            String(row.aiHandled),
            String(row.agentHandled),
        ]),
        startY: 35,
        theme: "grid",
        styles: { fontSize: 8, cellPadding: 3 },
        headStyles: { fillColor: [59, 130, 246], textColor: 255, fontStyle: "bold" },
        alternateRowStyles: { fillColor: [245, 245, 245] },
        margin: { top: 35 },
    })

    doc.save(`${filename}.pdf`)
}

export default function ReportsPage() {
    const [timeRange, setTimeRange] = useState<[dayjs.Dayjs, dayjs.Dayjs]>([
        dayjs().subtract(30, "day"),
        dayjs(),
    ])
    const [loading, setLoading] = useState(false)
    const { data: roiData } = useROIAnalysis("month")
    const { data: reportData, isLoading: loadingReport } = useReportData({
        time_range: "month",
        start_date: timeRange[0].toISOString(),
        end_date: timeRange[1].toISOString(),
    })

    const handleExport = (format: "pdf" | "excel") => {
        setLoading(true)
        const dateStr = `${timeRange[0].format("YYYYMMDD")}-${timeRange[1].format("YYYYMMDD")}`

        setTimeout(() => {
            try {
                const data = mockDataFromBackend(reportData)
                if (format === "excel") {
                    exportToExcel(data, `效果报告_${dateStr}.csv`)
                } else {
                    exportToPDF(data, `效果报告_${dateStr}`)
                }
                message.success(`${format === "pdf" ? "PDF" : "Excel"} 导出成功`)
            } catch (error) {
                message.error("导出失败，请重试")
            } finally {
                setLoading(false)
            }
        }, 500)
    }

    const mockData = mockDataFromBackend(reportData)

    const totalSessions = mockData.reduce((sum, r) => sum + r.sessions, 0)
    const totalTickets = mockData.reduce((sum, r) => sum + r.tickets, 0)
    const totalResolved = mockData.reduce((sum, r) => sum + r.resolved, 0)
    const avgSatisfaction = mockData.length
        ? (mockData.reduce((sum, r) => sum + r.satisfaction, 0) / mockData.length).toFixed(1)
        : "-"
    const resolutionRate = totalTickets > 0 ? ((totalResolved / totalTickets) * 100).toFixed(0) : "0"
    const totalAi = mockData.reduce((sum, r) => sum + r.aiHandled, 0)
    const totalAgent = mockData.reduce((sum, r) => sum + r.agentHandled, 0)
    const aiRate = totalSessions > 0 ? ((totalAi / totalSessions) * 100).toFixed(0) : "0"

    return (
        <div className="h-full overflow-y-auto p-6 animate-fade-in" style={{ background: "linear-gradient(135deg, #f0f2f5 0%, #e8ecf1 100%)" }}>
            <div className="flex items-center justify-between mb-6">
                <div>
                    <h1 className="text-2xl font-bold text-gray-900 tracking-tight">效果报告</h1>
                    <p className="text-sm text-gray-500 mt-1">查看和导出详细的效果报告数据</p>
                </div>
                <Space size={8}>
                    <Button
                        icon={<FilePdfOutlined />}
                        loading={loading}
                        onClick={() => handleExport("pdf")}
                        className="!rounded-lg hover:!shadow-md transition-all"
                    >
                        导出 PDF
                    </Button>
                    <Button
                        icon={<FileExcelOutlined />}
                        loading={loading}
                        onClick={() => handleExport("excel")}
                        className="!rounded-lg hover:!shadow-md transition-all"
                    >
                        导出 Excel
                    </Button>
                </Space>
            </div>

            <div className="grid grid-cols-4 gap-5 mb-6">
                <Card
                    size="small"
                    className="!rounded-xl !border-0 shadow-sm hover:shadow-lg transition-all duration-300"
                    style={{ background: "linear-gradient(135deg, #3b82f6 0%, #6366f1 100%)" }}
                >
                    <div className="flex items-center justify-between">
                        <div>
                            <div className="text-sm text-blue-100 font-medium">总会话数</div>
                            <div className="text-3xl font-bold text-white mt-2">{totalSessions.toLocaleString()}</div>
                        </div>
                        <div className="w-12 h-12 rounded-xl bg-white/20 flex items-center justify-center text-white text-2xl">
                            <RocketOutlined />
                        </div>
                    </div>
                </Card>
                <Card
                    size="small"
                    className="!rounded-xl !border-0 shadow-sm hover:shadow-lg transition-all duration-300"
                    style={{ background: "linear-gradient(135deg, #10b981 0%, #059669 100%)" }}
                >
                    <div className="flex items-center justify-between">
                        <div>
                            <div className="text-sm text-emerald-100 font-medium">已解决</div>
                            <div className="text-3xl font-bold text-white mt-2">{totalResolved.toLocaleString()}</div>
                        </div>
                        <div className="w-12 h-12 rounded-xl bg-white/20 flex items-center justify-center text-white text-2xl">
                            <SolutionOutlined />
                        </div>
                    </div>
                </Card>
                <Card
                    size="small"
                    className="!rounded-xl !border-0 shadow-sm hover:shadow-lg transition-all duration-300"
                    style={{ background: "linear-gradient(135deg, #f59e0b 0%, #d97706 100%)" }}
                >
                    <div className="flex items-center justify-between">
                        <div>
                            <div className="text-sm text-amber-100 font-medium">解决率</div>
                            <div className="text-3xl font-bold text-white mt-2">{resolutionRate}%</div>
                        </div>
                        <div className="w-12 h-12 rounded-xl bg-white/20 flex items-center justify-center text-white text-2xl">
                            <RiseOutlined />
                        </div>
                    </div>
                </Card>
                <Card
                    size="small"
                    className="!rounded-xl !border-0 shadow-sm hover:shadow-lg transition-all duration-300"
                    style={{ background: "linear-gradient(135deg, #8b5cf6 0%, #7c3aed 100%)" }}
                >
                    <div className="flex items-center justify-between">
                        <div>
                            <div className="text-sm text-purple-100 font-medium">平均满意度</div>
                            <div className="text-3xl font-bold text-white mt-2">{avgSatisfaction}</div>
                        </div>
                        <div className="w-12 h-12 rounded-xl bg-white/20 flex items-center justify-center text-white text-2xl">
                            <SmileOutlined />
                        </div>
                    </div>
                </Card>
            </div>

            <div className="grid grid-cols-3 gap-5 mb-6">
                <Card
                    size="small"
                    className="!rounded-xl !border border-emerald-200 shadow-sm"
                >
                    <div className="flex items-center gap-4">
                        <div className="w-12 h-12 rounded-xl bg-emerald-100 flex items-center justify-center text-emerald-600 text-xl">
                            <RobotOutlined />
                        </div>
                        <div className="flex-1">
                            <div className="text-sm text-gray-500">AI 处理占比</div>
                            <div className="text-2xl font-bold text-emerald-600 mt-1">{aiRate}%</div>
                            <Progress percent={Number(aiRate)} size="small" strokeColor="#10b981" showInfo={false} className="!mt-1" />
                        </div>
                    </div>
                </Card>
                <Card
                    size="small"
                    className="!rounded-xl !border border-blue-200 shadow-sm"
                >
                    <div className="flex items-center gap-4">
                        <div className="w-12 h-12 rounded-xl bg-blue-100 flex items-center justify-center text-blue-600 text-xl">
                            <TeamOutlined />
                        </div>
                        <div className="flex-1">
                            <div className="text-sm text-gray-500">人工处理数</div>
                            <div className="text-2xl font-bold text-blue-600 mt-1">{totalAgent.toLocaleString()}</div>
                            <Progress percent={Math.round((totalAgent / totalSessions) * 100)} size="small" strokeColor="#3b82f6" showInfo={false} className="!mt-1" />
                        </div>
                    </div>
                </Card>
                <Card
                    size="small"
                    className="!rounded-xl !border border-amber-200 shadow-sm"
                >
                    <div className="flex items-center gap-4">
                        <div className="w-12 h-12 rounded-xl bg-amber-100 flex items-center justify-center text-amber-600 text-xl">
                            <ClockCircleOutlined />
                        </div>
                        <div className="flex-1">
                            <div className="text-sm text-gray-500">总工单数</div>
                            <div className="text-2xl font-bold text-amber-600 mt-1">{totalTickets.toLocaleString()}</div>
                            <div className="text-xs text-gray-400 mt-1">待处理 {totalTickets - totalResolved}</div>
                        </div>
                    </div>
                </Card>
            </div>

            {roiData?.data && (
                <div className="grid grid-cols-3 gap-5 mb-6">
                    <Card size="small" className="!rounded-xl !border-0 shadow-sm bg-gradient-to-r from-emerald-50 to-emerald-100">
                        <div className="text-sm text-emerald-600 font-medium">AI 成本节省</div>
                        <div className="text-3xl font-bold text-emerald-700 mt-2">¥{(roiData.data.ai_cost_saved ?? 0).toLocaleString()}</div>
                    </Card>
                    <Card size="small" className="!rounded-xl !border-0 shadow-sm bg-gradient-to-r from-blue-50 to-blue-100">
                        <div className="text-sm text-blue-600 font-medium">投资回报率</div>
                        <div className="text-3xl font-bold text-blue-700 mt-2">{((roiData.data.roi_percentage ?? 0)).toFixed(0)}%</div>
                    </Card>
                    <Card size="small" className="!rounded-xl !border-0 shadow-sm bg-gradient-to-r from-purple-50 to-purple-100">
                        <div className="text-sm text-purple-600 font-medium">人工工时节省</div>
                        <div className="text-3xl font-bold text-purple-700 mt-2">{(roiData.data.human_hours_saved ?? 0).toFixed(0)}h</div>
                    </Card>
                </div>
            )}

            <Card
                className="!rounded-xl !border border-gray-200 shadow-sm mb-5"
                size="small"
            >
                <div className="flex items-center gap-4">
                    <ClockCircleOutlined className="text-blue-500" />
                    <span className="text-sm font-medium text-gray-700">时间范围：</span>
                    <RangePicker
                        value={timeRange}
                        onChange={(dates) => {
                            if (dates && dates[0] && dates[1]) {
                                setTimeRange([dates[0], dates[1]])
                            }
                        }}
                        className="!rounded-lg"
                    />
                </div>
            </Card>

            <Card
                size="small"
                title={<span className="text-base font-semibold">详细数据报表</span>}
                className="!rounded-xl !border border-gray-200 shadow-sm"
            >
                {loadingReport ? (
                    <div className="flex justify-center py-8"><Spin /></div>
                ) : mockData.length === 0 ? (
                    <div className="text-center py-8 text-gray-400">暂无数据</div>
                ) : (
                    <Table
                        columns={columns}
                        dataSource={mockData}
                        rowKey="date"
                        pagination={{ pageSize: 10, showSizeChanger: true, className: "!mt-4" }}
                        scroll={{ x: 800 }}
                        className="[&_.ant-table-thead_>_tr_>_th]:!bg-gray-50 [&_.ant-table-thead_>_tr_>_th]:!font-semibold [&_.ant-table-thead_>_tr_>_th]:!text-gray-700"
                    />
                )}
            </Card>
        </div>
    )
}

function mockDataFromBackend(reportData: any): ReportRow[] {
    if (!reportData?.data?.items || reportData.data.items.length === 0) {
        return []
    }
    return reportData.data.items.map((item: any) => ({
        date: item.date,
        sessions: item.sessions,
        tickets: item.tickets ?? 0,
        resolved: item.resolved ?? 0,
        avgResponseTime: item.avg_response_time ?? "2m 30s",
        satisfaction: item.satisfaction ?? 4.7,
        aiHandled: item.ai_handled ?? 0,
        agentHandled: item.agent_handled ?? 0,
    }))
}
