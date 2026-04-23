import { useState, useRef, useEffect } from "react"
import { useParams, useNavigate } from "react-router-dom"
import { Button, Avatar, Tag, Input, message, Spin } from "antd"
import { ArrowLeftOutlined, SendOutlined, RobotOutlined, UserOutlined, FileTextOutlined } from "@ant-design/icons"
import { useSession } from "@/hooks/useSessions"
import clsx from "clsx"
import { ModeIndicator } from "@/components/business/ModeIndicator"
import { EmotionBanner } from "@/components/business/EmotionBanner"
import { LoadingProgress } from "@/components/business/LoadingProgress"
import { TemplatePicker } from "@/components/business/TemplatePicker"
import { TransferButton } from "@/components/business/TransferButton"

type Message = {
    id: string
    sender: "customer" | "ai" | "agent"
    content: string
    time: string
    confidence?: number
}

type Template = {
    id: string
    name: string
    region: string
    language: string
    content: string
    tags: string[]
}

const MOCK_TEMPLATES: Template[] = [
    { id: "1", name: "物流查询回复", region: "CN", language: "zh", content: "您好！您的包裹正在配送中，预计到达时间为...", tags: ["物流"] },
    { id: "2", name: "退换货流程", region: "CN", language: "zh", content: "您好！关于退换货流程，请提供订单号，我们将为您处理...", tags: ["售后"] },
    { id: "3", name: "产品咨询", region: "US", language: "en", content: "Thank you for your inquiry about {product_name}. Here are the details...", tags: ["咨询"] },
]

export default function SessionDetailPage() {
    const { id } = useParams<{ id: string }>()
    const navigate = useNavigate()
    const { data: sessionRes, isLoading } = useSession(id!)
    const session = sessionRes?.data
    const [messages, setMessages] = useState<Message[]>([])
    const [messagesLoading, setMessagesLoading] = useState(true)
    const [inputValue, setInputValue] = useState("")
    const [mode] = useState<"ai" | "assistant" | "agent">("assistant")
    const [showCustomerProfile, setShowCustomerProfile] = useState(true)
    const [showAiProgress, setShowAiProgress] = useState(false)
    const [showTemplatePicker, setShowTemplatePicker] = useState(false)
    const [emotion] = useState<"satisfied" | "neutral" | "dissatisfied" | "angry">("neutral")
    const [previousEmotion] = useState<"satisfied" | "neutral" | "dissatisfied" | "angry">("satisfied")
    const messagesEndRef = useRef<HTMLDivElement>(null)

    useEffect(() => {
        if (id) {
            fetchMessages(id)
        }
    }, [id])

    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
    }, [messages])

    const fetchMessages = async (sessionId: string) => {
        setMessagesLoading(true)
        try {
            const response = await fetch(`/api/v1/sessions/${sessionId}/messages`, {
                headers: {
                    "Authorization": `Bearer ${localStorage.getItem("token")}`,
                },
            })
            if (!response.ok) throw new Error("Failed to fetch messages")
            const result = await response.json()
            const formattedMessages = (result.data?.items ?? result.data ?? []).map((msg: any) => ({
                id: msg.id,
                sender: msg.sender_type === "customer" ? "customer" : msg.sender_type === "ai" ? "ai" : "agent",
                content: msg.content,
                time: new Date(msg.created_at).toLocaleTimeString("zh-CN", { hour: "2-digit", minute: "2-digit" }),
                confidence: msg.confidence ? Math.round(msg.confidence * 100) : undefined,
            }))
            setMessages(formattedMessages.length > 0 ? formattedMessages : [])
        } catch {
            setMessages([])
        } finally {
            setMessagesLoading(false)
        }
    }

    const sendMessage = async (sender: "agent" | "ai", content: string) => {
        if (!id || !content.trim()) return
        try {
            const response = await fetch(`/api/v1/sessions/${id}/messages`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${localStorage.getItem("token")}`,
                },
                body: JSON.stringify({
                    content: content.trim(),
                    sender_type: sender === "agent" ? "agent" : "ai",
                }),
            })
            if (!response.ok) throw new Error("Failed to send message")
            const result = await response.json()
            const newMsg: Message = {
                id: result.data?.id ?? String(Date.now()),
                sender: sender === "agent" ? "agent" : "ai",
                content: content.trim(),
                time: new Date().toLocaleTimeString("zh-CN", { hour: "2-digit", minute: "2-digit" }),
                confidence: sender === "ai" ? Math.round((result.data?.confidence ?? 0.88) * 100) : undefined,
            }
            setMessages((prev) => [...prev, newMsg])
        } catch {
            message.error("发送失败，请重试")
        }
    }

    const handleSend = () => {
        if (!inputValue.trim()) return
        const sender = mode === "agent" ? "agent" : "agent"
        sendMessage(sender, inputValue.trim())
        setInputValue("")
    }

    const handleAiSend = () => {
        if (!inputValue.trim()) return
        setShowAiProgress(true)
        sendMessage("ai", inputValue.trim()).finally(() => {
            setTimeout(() => setShowAiProgress(false), 500)
        })
        setInputValue("")
    }

    const handleKeyDown = (e: React.KeyboardEvent) => {
        if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault()
            handleSend()
        }
    }

    const handleTemplateSelect = (template: { id: string; name: string; content: string }) => {
        setInputValue(template.content)
    }

    const statusColor = (status?: string) => {
        switch (status) {
            case "active": return "green"
            case "waiting": return "orange"
            case "closed": return "default"
            case "transferred": return "blue"
            default: return "default"
        }
    }

    if (isLoading) return <div className="h-full flex items-center justify-center"><Spin size="large" /></div>

    return (
        <div className="flex h-full bg-slate-50">
            <div className="flex-1 flex flex-col min-w-0">
                <div className="h-14 bg-white border-b flex items-center justify-between px-4 shrink-0">
                    <div className="flex items-center gap-3">
                        <Button type="text" icon={<ArrowLeftOutlined />} onClick={() => navigate("/workspace")} />
                        <div>
                            <div className="font-semibold">{session?.customer_id || `会话 ${id?.slice(0, 8)}`}</div>
                            <div className="flex items-center gap-2 text-xs text-gray-500">
                                <Tag color={statusColor(session?.status)}>{session?.status || "active"}</Tag>
                                <span>渠道: {session?.channel || "website"}</span>
                                <span>语言: {session?.language || "zh-CN"}</span>
                            </div>
                        </div>
                    </div>
                    <div className="flex items-center gap-2">
                        <ModeIndicator mode={mode} />
                        <Button
                            type="text"
                            size="small"
                            onClick={() => setShowCustomerProfile(!showCustomerProfile)}
                        >
                            {showCustomerProfile ? "收起画像" : "客户画像"}
                        </Button>
                        <TransferButton sessionId={id} />
                    </div>
                </div>

                <EmotionBanner emotion={emotion} previous={previousEmotion} />

                <div className="flex-1 overflow-y-auto p-4 space-y-4">
                    {messagesLoading ? (
                        <div className="flex justify-center py-8 text-gray-400"><Spin /></div>
                    ) : messages.length === 0 ? (
                        <div className="flex justify-center py-8 text-gray-400">暂无消息</div>
                    ) : (
                        messages.map((msg) => (
                            <div
                                key={msg.id}
                                className={clsx(
                                    "flex gap-2 max-w-[75%]",
                                    msg.sender === "customer" ? "ml-auto flex-row-reverse" : ""
                                )}
                            >
                                <Avatar
                                    size={32}
                                    className={clsx(
                                        msg.sender === "customer" ? "bg-blue-500" : msg.sender === "ai" ? "bg-purple-500" : "bg-green-500"
                                    )}
                                    icon={msg.sender === "customer" ? <UserOutlined /> : <RobotOutlined />}
                                />
                                <div>
                                    <div
                                        className={clsx(
                                            "px-3 py-2 rounded-lg text-sm",
                                            msg.sender === "customer"
                                                ? "bg-blue-500 text-white rounded-tr-none"
                                                : msg.sender === "ai"
                                                    ? "bg-white border text-gray-800 rounded-tl-none"
                                                    : "bg-green-50 border border-green-200 text-gray-800 rounded-tl-none"
                                        )}
                                    >
                                        {msg.content}
                                    </div>
                                    <div className="text-xs text-gray-400 mt-1 flex items-center gap-1">
                                        <span>{msg.time}</span>
                                        {msg.confidence !== undefined && (
                                            <span className="text-purple-500">AI 置信度: {msg.confidence}%</span>
                                        )}
                                    </div>
                                </div>
                            </div>
                        ))
                    )}
                    <div ref={messagesEndRef} />
                </div>

                {mode !== "agent" && messages[messages.length - 1]?.sender === "customer" && (
                    <div className="px-4 py-2 bg-blue-50 border-t border-blue-100">
                        <div className="text-xs text-blue-600 mb-1">💡 AI 建议回复：</div>
                        <div
                            className="text-sm text-blue-800 cursor-pointer hover:bg-blue-100 px-3 py-2 rounded"
                            onClick={() => setInputValue("感谢您的耐心等待，我正在为您查询相关信息，请稍等片刻。")}
                        >
                            感谢您的耐心等待，我正在为您查询相关信息，请稍等片刻。
                        </div>
                    </div>
                )}

                <LoadingProgress
                    visible={showAiProgress}
                    onCancel={() => setShowAiProgress(false)}
                />

                <div className="border-t bg-white px-4 py-3 shrink-0">
                    <div className="flex items-center gap-2 mb-2">
                        <Button
                            type="text"
                            size="small"
                            icon={<FileTextOutlined />}
                            onClick={() => setShowTemplatePicker(true)}
                        >
                            使用模板
                        </Button>
                    </div>
                    <div className="flex items-end gap-2">
                        <Input.TextArea
                            value={inputValue}
                            onChange={(e) => setInputValue(e.target.value)}
                            onKeyDown={handleKeyDown}
                            placeholder={mode === "agent" ? "输入消息（人工模式）..." : "输入消息，按 Enter 发送..."}
                            autoSize={{ minRows: 1, maxRows: 4 }}
                            className="resize-none"
                        />
                        <Button type="primary" icon={<SendOutlined />} onClick={handleSend} disabled={!inputValue.trim()} />
                        {mode === "ai" && (
                            <Button onClick={handleAiSend} disabled={!inputValue.trim()}>
                                AI 发送
                            </Button>
                        )}
                    </div>
                </div>
            </div>

            {showCustomerProfile && (
                <div className="w-72 bg-white border-l overflow-y-auto shrink-0">
                    <div className="p-4 border-b">
                        <h3 className="font-semibold text-gray-700 mb-3">客户画像</h3>
                        <div className="space-y-3">
                            <div>
                                <div className="text-xs text-gray-500">客户 ID</div>
                                <div className="text-sm font-mono">{session?.customer_id || "CUST-001"}</div>
                            </div>
                            <div>
                                <div className="text-xs text-gray-500">语言</div>
                                <div className="text-sm">{session?.language || "中文 (zh-CN)"}</div>
                            </div>
                            <div>
                                <div className="text-xs text-gray-500">渠道</div>
                                <div className="text-sm">{session?.channel || "Website"}</div>
                            </div>
                            <div>
                                <div className="text-xs text-gray-500">历史会话</div>
                                <div className="text-sm">{((session?.metadata as any)?.total_sessions) ?? 12} 次</div>
                            </div>
                            <div>
                                <div className="text-xs text-gray-500">平均满意度</div>
                                <div className="text-sm">⭐ {(((session?.metadata as any)?.satisfaction_score) ?? 4.6).toFixed(1)} / 5.0</div>
                            </div>
                            <div>
                                <div className="text-xs text-gray-500">常用问题</div>
                                <div className="flex flex-wrap gap-1 mt-1">
                                    <Tag>物流查询</Tag>
                                    <Tag>退换货</Tag>
                                    <Tag>产品咨询</Tag>
                                </div>
                            </div>
                            <div>
                                <div className="text-xs text-gray-500">客户标签</div>
                                <div className="flex flex-wrap gap-1 mt-1">
                                    <Tag color="gold">VIP</Tag>
                                    <Tag color="green">高活跃</Tag>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            )}

            {showTemplatePicker && (
                <TemplatePicker
                    templates={MOCK_TEMPLATES}
                    onSelect={handleTemplateSelect}
                    onClose={() => setShowTemplatePicker(false)}
                />
            )}
        </div>
    )
}
