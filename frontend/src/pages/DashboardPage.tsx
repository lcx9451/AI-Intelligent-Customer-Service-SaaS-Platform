import { useState } from "react"
import { useNavigate } from "react-router-dom"
import { MetricCard } from "@/components/business/MetricCard"
import { TrendChart } from "@/components/business/TrendChart"
import { Tabs, Select, Spin, Card, Progress, Tag } from "antd"
import { useRealtimeMetrics, useROIAnalysis, usePrediction, useABTests, useChannelCompare } from "@/hooks/useDashboard"
import { useSLAMetrics } from "@/hooks/useTickets"

export default function DashboardPage() {
    const [timeRange, setTimeRange] = useState("today")
    const navigate = useNavigate()
    const { data: realtimeMetrics, isLoading: loadingMetrics } = useRealtimeMetrics()
    const { data: slaData, isLoading: loadingSLA } = useSLAMetrics(timeRange)
    const { data: roiData } = useROIAnalysis(timeRange)
    const { data: predictions } = usePrediction()
    const { data: abTests } = useABTests()
    const { data: channelCompare } = useChannelCompare()

    const metrics = realtimeMetrics?.data ? [
        {
            title: "活跃会话",
            value: String(realtimeMetrics.data.active_sessions ?? 0),
            change: { value: 12, positive: true },
            icon: "💬",
        },
        {
            title: "AI解决率",
            value: `${((realtimeMetrics.data.ai_resolution_rate ?? 0) * 100).toFixed(1)}%`,
            change: { value: 5, positive: true },
            icon: "🤖",
        },
        {
            title: "平均响应时间",
            value: `${(realtimeMetrics.data.avg_response_time_ms ?? 0).toFixed(0)}ms`,
            change: { value: 15, positive: true },
            icon: "⚡",
        },
        {
            title: "当前排队数",
            value: String(realtimeMetrics.data.current_queue_length ?? 0),
            change: { value: 8, positive: false },
            icon: "📋",
        },
        {
            title: "在线Agent",
            value: String(realtimeMetrics.data.agents_online ?? 0),
            change: { value: 0, positive: true },
            icon: "👥",
        },
        {
            title: "消息/分钟",
            value: String(realtimeMetrics.data.messages_per_minute ?? 0),
            change: { value: 5, positive: true },
            icon: "⚡",
        },
    ] : [
        { title: "活跃会话", value: "0", change: { value: 0, positive: true }, icon: "💬" },
        { title: "AI解决率", value: "0.0%", change: { value: 0, positive: true }, icon: "🤖" },
        { title: "平均响应时间", value: "0ms", change: { value: 0, positive: true }, icon: "⚡" },
        { title: "当前排队数", value: "0", change: { value: 0, positive: true }, icon: "📋" },
        { title: "在线Agent", value: "0", change: { value: 0, positive: true }, icon: "👥" },
        { title: "消息/分钟", value: "0", change: { value: 0, positive: true }, icon: "⚡" },
    ]

    const slaMetrics = slaData?.data
    const channelData = channelCompare?.data?.channels?.map((ch: any) => ({
        name: ch.name,
        value: ch.sessions ?? 0,
    })) ?? []

    const aiVsAgentData = realtimeMetrics?.data ? [
        { name: "AI处理", value: Math.round(((realtimeMetrics.data.ai_resolution_rate ?? 0) * 100)) },
        { name: "人工处理", value: Math.round((1 - (realtimeMetrics.data.ai_resolution_rate ?? 0)) * 100) },
    ] : []

    const sessionTrendData = predictions?.data?.predictions?.volume?.map((v: number, i: number) => ({
        name: `Day ${i + 1}`,
        value: v,
    })) ?? []

    const sentimentDist = realtimeMetrics?.data?.sentiment_distribution
    const satisfactionData = sentimentDist ? [
        { name: "😊 正面", value: sentimentDist.positive ?? 0 },
        { name: "😐 中性", value: sentimentDist.neutral ?? 0 },
        { name: "😟 负面", value: sentimentDist.negative ?? 0 },
    ] : []

    const roiMetrics = roiData?.data ? [
        {
            title: "AI成本节省",
            value: `¥${(roiData.data.ai_cost_saved ?? 0).toLocaleString()}`,
            change: { value: 10, positive: true },
            icon: "📈",
        },
        {
            title: "人工工时节省",
            value: `${(roiData.data.human_hours_saved ?? 0).toFixed(0)}h`,
            change: { value: 15, positive: true },
            icon: "💰",
        },
        {
            title: "ROI",
            value: `${(roiData.data.roi_percentage ?? 0).toFixed(0)}%`,
            change: { value: 5, positive: true },
            icon: "💸",
        },
    ] : [
        { title: "AI成本节省", value: "¥0", change: { value: 0, positive: true }, icon: "📈" },
        { title: "人工工时节省", value: "0h", change: { value: 0, positive: true }, icon: "💰" },
        { title: "ROI", value: "0%", change: { value: 0, positive: true }, icon: "💸" },
    ]

    const isLoading = loadingMetrics || loadingSLA

    const dashboardTab = {
        key: "dashboard",
        label: "实时看板",
        children: isLoading ? (
            <div className="flex justify-center py-20"><Spin size="large" /></div>
        ) : (
            <div className="animate-fade-in space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
                    {metrics.map((m) => (
                        <MetricCard key={m.title} {...m} />
                    ))}
                </div>

                {roiData?.data && roiData.data.ai_cost_saved > 0 && (
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
                        {roiMetrics.map((m) => (
                            <MetricCard key={m.title} {...m} />
                        ))}
                    </div>
                )}

                <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
                    {sessionTrendData.length > 0 && (
                        <TrendChart
                            data={sessionTrendData}
                            type="line"
                            title="会话趋势"
                            height={300}
                        />
                    )}
                    {aiVsAgentData.length > 0 && aiVsAgentData.some(d => d.value > 0) && (
                        <TrendChart
                            data={aiVsAgentData}
                            type="pie"
                            title="AI vs 人工处理分布"
                            height={300}
                        />
                    )}
                </div>

                {satisfactionData.length > 0 && satisfactionData.some(d => d.value > 0) && (
                    <TrendChart
                        data={satisfactionData}
                        type="pie"
                        title="情绪分布"
                        height={300}
                    />
                )}

                {channelData.length > 0 && (
                    <TrendChart
                        data={channelData}
                        type="bar"
                        title="渠道会话分布"
                        height={300}
                        color="#52c41a"
                    />
                )}

                {(abTests?.data?.items?.length ?? 0) > 0 && (
                    <div>
                        <h3 className="text-lg font-bold text-gray-900 mb-4">🧪 A/B 测试</h3>
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
                            {(abTests?.data?.items ?? []).map((test: any) => (
                                <div key={test.id} className="bg-white rounded-xl border border-gray-100 p-5 shadow-sm hover:shadow-lg transition-all duration-300">
                                    <div className="flex justify-between items-center">
                                        <div>
                                            <p className="font-semibold text-gray-900">{test.name}</p>
                                        </div>
                                        <Tag className={`!rounded-full !text-xs !px-3 !py-0.5 ${test.status === "running" ? "!bg-emerald-100 !text-emerald-700 !border-emerald-200" : "!bg-gray-100 !text-gray-600 !border-gray-200"}`}>
                                            {test.status === "running" ? "● 运行中" : "● 已结束"}
                                        </Tag>
                                    </div>
                                    <div className="mt-4 grid grid-cols-2 gap-4">
                                        <div className="bg-blue-50 rounded-lg p-3">
                                            <p className="text-xs text-blue-500 font-medium">A组转化率</p>
                                            <p className="text-xl font-bold text-blue-700 mt-1">{((test.conversion_rate_a ?? 0) * 100).toFixed(1)}%</p>
                                        </div>
                                        <div className="bg-purple-50 rounded-lg p-3">
                                            <p className="text-xs text-purple-500 font-medium">B组转化率</p>
                                            <p className="text-xl font-bold text-purple-700 mt-1">{((test.conversion_rate_b ?? 0) * 100).toFixed(1)}%</p>
                                        </div>
                                    </div>
                                </div>
                            ))}
                        </div>
                    </div>
                )}
            </div>
        ),
    }

    const slaTab = {
        key: "sla",
        label: "SLA 指标",
        children: slaMetrics ? (
            <div className="animate-fade-in grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">
                <MetricCard
                    title="总工单"
                    value={String(slaMetrics.total_tickets ?? 0)}
                    change={{ value: 5, positive: true }}
                    icon="📋"
                />
                <MetricCard
                    title="已解决"
                    value={String(slaMetrics.resolved_tickets ?? 0)}
                    change={{ value: 8, positive: true }}
                    icon="✅"
                />
                <MetricCard
                    title="SLA达标率"
                    value={`${((slaMetrics.sla_compliance ?? 0) * 100).toFixed(1)}%`}
                    change={{ value: 3, positive: true }}
                    icon="🎯"
                />
                <MetricCard
                    title="超时工单"
                    value={String(slaMetrics.breached_tickets ?? 0)}
                    change={{ value: 2, positive: false }}
                    icon="⚠️"
                />
            </div>
        ) : (
            <div className="text-center py-12">
                <p className="text-gray-500">暂无SLA数据</p>
            </div>
        ),
    }

    return (
        <div className="h-full overflow-y-auto p-6" style={{ background: "linear-gradient(135deg, #f0f2f5 0%, #e8ecf1 100%)" }}>
            <div className="flex items-center justify-between mb-6">
                <div>
                    <h2 className="text-2xl font-bold text-gray-900 tracking-tight">数据看板</h2>
                    <p className="text-sm text-gray-500 mt-1">实时监控客服表现指标</p>
                </div>
                <Select
                    value={timeRange}
                    onChange={setTimeRange}
                    className="!rounded-lg !w-36"
                    options={[
                        { label: "今日", value: "today" },
                        { label: "本周", value: "week" },
                        { label: "本月", value: "month" },
                        { label: "自定义", value: "custom" },
                    ]}
                />
            </div>

            <Tabs defaultActiveKey="dashboard" items={[dashboardTab, slaTab]} className="[&_.ant-tabs-nav]:!mb-4 [&_.ant-tabs-tab]:!text-sm [&_.ant-tabs-tab-active]:!text-blue-600 [&_.ant-tabs-ink-bar]:!bg-blue-600 [&_.ant-tabs-tab]:!font-medium" />
        </div>
    )
}
