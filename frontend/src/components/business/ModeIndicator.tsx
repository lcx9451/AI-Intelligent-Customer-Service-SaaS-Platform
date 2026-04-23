import clsx from "clsx"

const modeConfig = {
    ai: {
        label: "🤖 AI正在自动回复",
        bg: "bg-ai-light",
        color: "text-blue-700",
        badge: "bg-blue-500",
    },
    assistant: {
        label: "🤖👤 AI建议中 - 请审核后发送",
        bg: "bg-warning-light",
        color: "text-orange-700",
        badge: "bg-orange-500",
    },
    agent: {
        label: "👤 人工客服回复中",
        bg: "bg-agent-light",
        color: "text-green-700",
        badge: "bg-green-500",
    },
} as const

type Mode = keyof typeof modeConfig

export function ModeIndicator({ mode }: { mode: Mode }) {
    const config = modeConfig[mode]

    return (
        <div
            className={clsx("flex items-center gap-2 px-4 py-2 rounded-md", config.bg)}
        >
            <span className={clsx("text-sm font-medium", config.color)}>
                {config.label}
            </span>
            <span className={clsx("w-2 h-2 rounded-full", config.badge)} />
        </div>
    )
}
