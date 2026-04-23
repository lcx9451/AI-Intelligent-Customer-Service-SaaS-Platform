import { useState } from "react"
import { useNavigate } from "react-router-dom"
import { SessionCard } from "@/components/business/SessionCard"
import { useSessions } from "@/hooks/useSessions"
import { MessageOutlined, FilterOutlined, SearchOutlined } from "@ant-design/icons"

export default function WorkspacePage() {
    const navigate = useNavigate()
    const [filter, setFilter] = useState("")

    const { data: sessionsData, isLoading } = useSessions({
        page: 1,
        limit: 50,
        status: filter || undefined,
    })

    const sessions = sessionsData?.data?.items ?? []

    return (
        <div className="h-full flex flex-col bg-gray-50">
            <div className="bg-white border-b border-gray-100 px-4 py-3 flex items-center justify-between shrink-0">
                <div className="flex items-center gap-2">
                    <MessageOutlined className="text-blue-500 text-lg" />
                    <h2 className="text-base font-bold text-gray-900">会话列表</h2>
                </div>
                <div className="flex items-center gap-2">
                    <select
                        value={filter}
                        onChange={(e) => setFilter(e.target.value)}
                        className="text-sm border border-gray-200 rounded-lg px-3 py-1.5 bg-gray-50 hover:bg-gray-100 transition-colors focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 outline-none"
                    >
                        <option value="">全部状态</option>
                        <option value="active">进行中</option>
                        <option value="closed">已关闭</option>
                        <option value="transferred">已转接</option>
                    </select>
                </div>
            </div>
            <div className="flex-1 overflow-y-auto">
                {isLoading && (
                    <div className="flex flex-col items-center justify-center py-16 text-gray-400">
                        <div className="w-12 h-12 rounded-full bg-gray-100 flex items-center justify-center mb-3">
                            <MessageOutlined className="text-gray-300 text-xl" />
                        </div>
                        <p className="text-sm">加载中...</p>
                    </div>
                )}
                {!isLoading && sessions.length === 0 && (
                    <div className="flex flex-col items-center justify-center py-16 text-gray-400">
                        <div className="w-16 h-16 rounded-full bg-gray-100 flex items-center justify-center mb-3">
                            <MessageOutlined className="text-gray-300 text-2xl" />
                        </div>
                        <p className="text-sm font-medium">暂无会话</p>
                        <p className="text-xs text-gray-300 mt-1">新会话将在这里显示</p>
                    </div>
                )}
                <div className="p-2 space-y-1">
                    {sessions.map((s) => (
                        <div key={s.id} className="animate-slide-in">
                            <SessionCard
                                session={s}
                                selected={false}
                                onClick={() => navigate(`/workspace/sessions/${s.id}`)}
                            />
                        </div>
                    ))}
                </div>
            </div>
        </div>
    )
}
