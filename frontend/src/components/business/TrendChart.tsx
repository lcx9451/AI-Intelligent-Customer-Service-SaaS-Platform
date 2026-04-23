import { useRef, useEffect } from "react"
import ReactECharts from "echarts-for-react"

type ChartType = "line" | "bar" | "pie"

interface TrendChartProps {
    data: { name: string; value: number }[]
    type?: ChartType
    title?: string
    height?: number
    color?: string
}

const pieColors = ["#3b82f6", "#10b981", "#f59e0b", "#8b5cf6", "#ef4444", "#ec4899", "#06b6d4", "#84cc16"]

export function TrendChart({ data, type = "line", title, height = 300, color = "#3b82f6" }: TrendChartProps) {
    const chartRef = useRef<ReactECharts>(null)

    useEffect(() => {
        chartRef.current?.getEchartsInstance()?.resize()
    }, [data])

    const getOption = () => {
        const commonOption = {
            grid: {
                left: "12%",
                right: "8%",
                bottom: "12%",
                top: title ? "18%" : "8%",
            },
            tooltip: {
                trigger: "axis" as const,
                backgroundColor: "rgba(255, 255, 255, 0.96)",
                borderColor: "#e5e7eb",
                borderWidth: 1,
                textStyle: { color: "#374151" },
                extraCssText: "box-shadow: 0 4px 12px rgba(0,0,0,0.1); border-radius: 8px;",
            },
        }

        switch (type) {
            case "line":
                return {
                    ...commonOption,
                    title: title ? { text: title, left: "center", textStyle: { fontSize: 15, fontWeight: 600, color: "#1f2937" } } : undefined,
                    xAxis: {
                        type: "category" as const,
                        data: data.map((d) => d.name),
                        axisLine: { lineStyle: { color: "#e5e7eb" } },
                        axisLabel: { color: "#6b7280", fontSize: 11 },
                        axisTick: { show: false },
                    },
                    yAxis: {
                        type: "value" as const,
                        splitLine: { lineStyle: { type: "dashed" as const, color: "#f3f4f6" } },
                        axisLabel: { color: "#9ca3af", fontSize: 11 },
                    },
                    series: [{
                        data: data.map((d) => d.value),
                        type: "line" as const,
                        smooth: true,
                        symbol: "circle",
                        symbolSize: 6,
                        lineStyle: { width: 3 },
                        itemStyle: { color, borderWidth: 2, borderColor: "#fff" },
                        areaStyle: {
                            color: {
                                type: "linear" as const,
                                x: 0, y: 0, x2: 0, y2: 1,
                                colorStops: [
                                    { offset: 0, color: color + "30" },
                                    { offset: 1, color: color + "05" },
                                ],
                            },
                        },
                    }],
                }
            case "bar":
                return {
                    ...commonOption,
                    title: title ? { text: title, left: "center", textStyle: { fontSize: 15, fontWeight: 600, color: "#1f2937" } } : undefined,
                    xAxis: {
                        type: "category" as const,
                        data: data.map((d) => d.name),
                        axisLine: { lineStyle: { color: "#e5e7eb" } },
                        axisLabel: { color: "#6b7280", fontSize: 11 },
                        axisTick: { show: false },
                    },
                    yAxis: {
                        type: "value" as const,
                        splitLine: { lineStyle: { type: "dashed" as const, color: "#f3f4f6" } },
                        axisLabel: { color: "#9ca3af", fontSize: 11 },
                    },
                    series: [{
                        data: data.map((d) => d.value),
                        type: "bar" as const,
                        barWidth: "50%",
                        itemStyle: {
                            color: {
                                type: "linear" as const,
                                x: 0, y: 0, x2: 0, y2: 1,
                                colorStops: [
                                    { offset: 0, color: color },
                                    { offset: 1, color: color + "80" },
                                ],
                            },
                            borderRadius: [6, 6, 0, 0],
                        },
                    }],
                }
            case "pie":
                return {
                    ...commonOption,
                    title: title ? { text: title, left: "center", textStyle: { fontSize: 15, fontWeight: 600, color: "#1f2937" } } : undefined,
                    tooltip: {
                        trigger: "item" as const,
                        backgroundColor: "rgba(255, 255, 255, 0.96)",
                        borderColor: "#e5e7eb",
                        borderWidth: 1,
                        textStyle: { color: "#374151" },
                        extraCssText: "box-shadow: 0 4px 12px rgba(0,0,0,0.1); border-radius: 8px;",
                    },
                    legend: {
                        bottom: "5%",
                        left: "center",
                        textStyle: { color: "#6b7280", fontSize: 11 },
                        itemGap: 16,
                    },
                    series: [{
                        type: "pie" as const,
                        radius: ["42%", "70%"],
                        center: ["50%", "45%"],
                        avoidLabelOverlap: false,
                        itemStyle: {
                            borderRadius: 8,
                            borderColor: "#fff",
                            borderWidth: 3,
                        },
                        label: {
                            show: true,
                            position: "outside",
                            formatter: "{b}\n{d}%",
                            fontSize: 11,
                            color: "#6b7280",
                        },
                        emphasis: {
                            itemStyle: {
                                shadowBlur: 10,
                                shadowOffsetX: 0,
                                shadowColor: "rgba(0, 0, 0, 0.15)",
                            },
                            label: { show: true, fontSize: 12, fontWeight: "bold" },
                        },
                        data: data.map((d, i) => ({
                            ...d,
                            itemStyle: { color: pieColors[i % pieColors.length] },
                        })),
                    }],
                }
            default:
                return {}
        }
    }

    return (
        <div className="bg-white rounded-xl border border-gray-100 p-5 shadow-sm hover:shadow-md transition-all duration-200">
            <ReactECharts
                ref={chartRef}
                option={getOption()}
                style={{ height: `${height}px`, width: "100%" }}
                opts={{ renderer: "canvas" }}
            />
        </div>
    )
}
