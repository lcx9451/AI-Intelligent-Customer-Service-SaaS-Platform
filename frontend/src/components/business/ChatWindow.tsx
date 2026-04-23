import { useRef, useEffect } from "react"
import { MessageBubble } from "./MessageBubble"
import type { Message } from "@/types/session"

export function ChatWindow({ messages }: { messages: Message[] }) {
    const containerRef = useRef<HTMLDivElement>(null)

    useEffect(() => {
        if (containerRef.current) {
            containerRef.current.scrollTop = containerRef.current.scrollHeight
        }
    }, [messages])

    return (
        <div ref={containerRef} className="flex-1 overflow-y-auto p-4">
            {messages.length === 0 ? (
                <div className="flex items-center justify-center h-full text-gray-400">
                    暂无消息
                </div>
            ) : (
                messages.map((msg) => <MessageBubble key={msg.id} message={msg} />)
            )}
        </div>
    )
}
