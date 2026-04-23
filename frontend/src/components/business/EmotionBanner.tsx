import { useState, useEffect } from "react"
import clsx from "clsx"

const emotionConfig = {
    satisfied: { emoji: "😊", label: "满意", color: "text-green-600" },
    neutral: { emoji: "😐", label: "中性", color: "text-gray-600" },
    dissatisfied: { emoji: "😟", label: "不满", color: "text-orange-600" },
    angry: { emoji: "😠", label: "愤怒", color: "text-red-600" },
}

type Emotion = keyof typeof emotionConfig

export function EmotionBanner({
    emotion,
    previous,
}: {
    emotion: Emotion
    previous?: Emotion
}) {
    const [flashing, setFlashing] = useState(false)
    const current = emotionConfig[emotion]
    const prev = previous ? emotionConfig[previous] : null

    const isAlert = emotion === "angry" || emotion === "dissatisfied"

    useEffect(() => {
        if (isAlert) {
            // eslint-disable-next-line react-hooks/set-state-in-effect
            setFlashing(true)
            const t = setTimeout(() => setFlashing(false), 3000)
            return () => clearTimeout(t)
        }
    }, [emotion, isAlert])

    return (
        <div
            className={clsx(
                "px-4 py-3 rounded-lg border",
                isAlert
                    ? flashing
                        ? "bg-red-50 border-red-300 animate-pulse"
                        : "bg-orange-50 border-orange-300"
                    : "bg-gray-50 border-gray-200"
            )}
        >
            <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                    {prev && (
                        <span className="text-lg">
                            {prev.emoji} → {current.emoji}
                        </span>
                    )}
                    {!prev && <span className="text-lg">{current.emoji}</span>}
                    <span className={clsx("text-sm font-medium", current.color)}>
                        {current.label}
                    </span>
                </div>
                {isAlert && (
                    <div className="flex gap-2">
                        <button className="px-3 py-1 text-xs bg-red-600 text-white rounded hover:bg-red-700">
                            立即介入
                        </button>
                        <button className="px-3 py-1 text-xs bg-gray-200 text-gray-700 rounded hover:bg-gray-300">
                            查看AI建议
                        </button>
                    </div>
                )}
            </div>
        </div>
    )
}
