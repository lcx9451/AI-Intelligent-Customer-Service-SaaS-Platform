import clsx from "clsx"
import type { Message } from "@/types/session"

const senderConfig = {
    customer: { bg: "bg-white", border: "border-gray-200", align: "justify-start" },
    ai: { bg: "bg-ai-light", border: "border-blue-200", align: "justify-end" },
    agent: { bg: "bg-agent-light", border: "border-green-200", align: "justify-end" },
}

export function MessageBubble({ message }: { message: Message }) {
    const config = senderConfig[message.sender_type]

    return (
        <div className={clsx("flex", config.align, "mb-3")}>
            <div
                className={clsx(
                    "max-w-[70%] px-4 py-2 rounded-lg border shadow-sm",
                    config.bg,
                    config.border
                )}
            >
                <div className="text-xs text-gray-500 mb-1">
                    {message.sender_type === "customer"
                        ? "客户"
                        : message.sender_type === "ai"
                            ? "🤖 AI"
                            : "👤 客服"}
                    {" · "}
                    {new Date(message.created_at).toLocaleTimeString()}
                </div>
                <p className="text-sm text-gray-800 whitespace-pre-wrap">
                    {message.content}
                </p>
            </div>
        </div>
    )
}
