import type { Session } from "@/types/session"
import clsx from "clsx"
import { MessageOutlined, CheckCircleOutlined, SwapOutlined, ClockCircleOutlined } from "@ant-design/icons"

const statusColors: Record<string, string> = {
    active: "bg-emerald-50 text-emerald-700 border border-emerald-200",
    closed: "bg-gray-50 text-gray-500 border border-gray-200",
    transferred: "bg-blue-50 text-blue-700 border border-blue-200",
    pending: "bg-amber-50 text-amber-700 border border-amber-200",
}

const statusIcons: Record<string, React.ReactNode> = {
    active: <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse-soft" />,
    closed: <CheckCircleOutlined className="text-gray-400 text-xs" />,
    transferred: <SwapOutlined className="text-blue-500 text-xs" />,
    pending: <ClockCircleOutlined className="text-amber-500 text-xs" />,
}

const statusLabels: Record<string, string> = {
    active: "进行中",
    closed: "已关闭",
    transferred: "已转接",
    pending: "等待中",
}

export function SessionCard({
    session,
    selected,
    onClick,
}: {
    session: Session
    selected: boolean
    onClick: () => void
}) {
    const displayName = session.title || `客户 ${session.customer_id?.slice(0, 8)}...` || "未命名会话"

    return (
        <div
            className={clsx(
                "p-3 rounded-lg cursor-pointer transition-all duration-200",
                selected
                    ? "bg-blue-50 border border-blue-200 shadow-sm"
                    : "bg-white border border-gray-100 hover:border-gray-200 hover:shadow-sm"
            )}
            onClick={onClick}
            role="button"
            tabIndex={0}
            onKeyDown={(e) => {
                if (e.key === "Enter" || e.key === " ") {
                    e.preventDefault()
                    onClick()
                }
            }}
        >
            <div className="flex items-center justify-between mb-1.5">
                <div className="flex items-center gap-2 min-w-0 flex-1">
                    <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-500 to-indigo-600 flex items-center justify-center shrink-0">
                        <MessageOutlined className="text-white text-xs" />
                    </div>
                    <span className="text-sm font-semibold text-gray-900 truncate">
                        {displayName}
                    </span>
                </div>
                <span
                    className={clsx(
                        "text-xs px-2 py-0.5 rounded-full flex items-center gap-1 shrink-0 ml-2",
                        statusColors[session.status] || "bg-gray-50 text-gray-600 border border-gray-200"
                    )}
                >
                    {statusIcons[session.status]}
                    {statusLabels[session.status] || session.status}
                </span>
            </div>
            <div className="flex items-center gap-2 text-xs text-gray-400 ml-10">
                <span>{session.channel || "—"}</span>
                <span>·</span>
                <span>{session.language || "—"}</span>
                <span>·</span>
                <span>{session.updated_at ? new Date(session.updated_at).toLocaleTimeString() : "—"}</span>
            </div>
            {session.context_summary && (
                <p className="text-xs text-gray-400 mt-1.5 ml-10 truncate">
                    {session.context_summary}
                </p>
            )}
        </div>
    )
}
