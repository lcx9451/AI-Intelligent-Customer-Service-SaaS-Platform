import { Progress, Button } from "antd"
import { CloseOutlined } from "@ant-design/icons"
import { useState, useEffect, useRef } from "react"
import clsx from "clsx"

const stages = [
    { threshold: 30, text: "AI正在思考..." },
    { threshold: 70, text: "AI正在生成回复..." },
    { threshold: 100, text: "AI即将完成..." },
]

interface LoadingProgressProps {
    visible: boolean
    onCancel?: () => void
    startTime?: number
}

export function LoadingProgress({ visible, onCancel, startTime }: LoadingProgressProps) {
    const [progress, setProgress] = useState(0)
    const [elapsed, setElapsed] = useState(0)
    const prevVisibleRef = useRef(visible)

    useEffect(() => {
        if (prevVisibleRef.current && !visible) {
            setProgress(0)
            setElapsed(0)
        }
        prevVisibleRef.current = visible
    }, [visible])

    useEffect(() => {
        if (!visible) return

        const start = startTime || Date.now()
        const interval = setInterval(() => {
            const now = Date.now()
            const elapsedMs = now - start
            setElapsed(elapsedMs)

            const p90 = 8000
            const estimatedProgress = Math.min(
                100,
                Math.round((elapsedMs / p90) * 100)
            )
            setProgress(estimatedProgress)
        }, 100)

        return () => clearInterval(interval)
    }, [visible, startTime])

    const isSlow = elapsed > 5000
    const isTimeout = elapsed > 30000

    const currentStage = stages.find((s) => progress <= s.threshold) || stages[stages.length - 1]

    if (!visible) return null

    return (
        <div className={clsx(
            "px-4 py-3 border-t transition-colors",
            isTimeout
                ? "bg-red-50 border-red-200"
                : isSlow
                    ? "bg-orange-50 border-orange-200"
                    : "bg-blue-50 border-blue-100"
        )}>
            <div className="flex items-center gap-3 mb-2">
                <Progress
                    percent={Math.min(progress, 100)}
                    size="small"
                    strokeColor="#1890FF"
                    showInfo={false}
                    className="flex-1"
                />
                {onCancel && !isTimeout && (
                    <Button
                        type="text"
                        size="small"
                        icon={<CloseOutlined />}
                        onClick={onCancel}
                    >
                        取消
                    </Button>
                )}
            </div>
            <div className="flex items-center justify-between">
                <span className={clsx(
                    "text-xs font-medium",
                    isTimeout ? "text-red-600" : isSlow ? "text-orange-600" : "text-blue-600"
                )}>
                    {isTimeout
                        ? "响应较慢，请稍候或切换人工"
                        : currentStage.text}
                </span>
                <span className="text-xs text-gray-400">
                    已等待 {(elapsed / 1000).toFixed(1)}s
                </span>
            </div>
        </div>
    )
}
