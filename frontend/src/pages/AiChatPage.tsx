import { useState, useRef, useEffect, useCallback } from "react"
import { Button, Input, Avatar, Tag, Space, Tooltip, Empty, Spin } from "antd"
const { TextArea } = Input
import {
    SendOutlined,
    RobotOutlined,
    UserOutlined,
    StopOutlined,
    CopyOutlined,
    LikeOutlined,
    DislikeOutlined,
    ThunderboltOutlined,
} from "@ant-design/icons"
import { sendChatMessage, getChatHistory, type ChatMessageResponse, type ChatHistoryItem } from "@/api/chat"
import { message as antMessage } from "antd"

interface ChatMessage {
    id: string
    sender: "user" | "ai"
    content: string
    intent?: string
    confidence?: number
    sentiment?: string
    sources?: string[]
    model_used?: string
    needs_human?: boolean
    timestamp: string
}

const AI_INTENT_MAP: Record<string, string> = {
    product_inquiry: "产品咨询",
    order_query: "订单查询",
    return_exchange: "退换货",
    technical_support: "技术支持",
    complaint: "投诉",
    pre_sales: "售前咨询",
    after_sales: "售后咨询",
    consultation: "一般咨询",
    transfer_to_human: "转人工",
}

const SENTIMENT_MAP: Record<string, { color: string; label: string }> = {
    positive: { color: "green", label: "满意" },
    neutral: { color: "blue", label: "中性" },
    negative: { color: "orange", label: "不满" },
    angry: { color: "red", label: "愤怒" },
    dissatisfied: { color: "red", label: "不满意" },
}

function formatTime(dateStr: string): string {
    try {
        const d = new Date(dateStr)
        return d.toLocaleTimeString("zh-CN", { hour: "2-digit", minute: "2-digit" })
    } catch {
        return ""
    }
}

function ConfidenceBadge({ confidence }: { confidence?: number }) {
    if (!confidence) return null
    let color = "green"
    if (confidence < 50) color = "red"
    else if (confidence < 70) color = "orange"
    else if (confidence < 85) color = "gold"

    return <Tag color={color}>{confidence}% 置信度</Tag>
}

export default function AiChatPage() {
    const [messages, setMessages] = useState<ChatMessage[]>([])
    const [input, setInput] = useState("")
    const [loading, setLoading] = useState(false)
    const [sessionId, setSessionId] = useState<string | null>(null)
    const [typing, setTyping] = useState("")
    const [aiThinking, setAiThinking] = useState(false)
    const messagesEndRef = useRef<HTMLDivElement>(null)
    const inputRef = useRef<HTMLTextAreaElement>(null)
    const abortRef = useRef<AbortController | null>(null)

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
    }

    useEffect(scrollToBottom, [messages, typing])

    const sendMessage = useCallback(async () => {
        const content = input.trim()
        if (!content || loading) return

        setInput("")
        setLoading(true)
        setAiThinking(true)

        const userMsg: ChatMessage = {
            id: `user_${Date.now()}`,
            sender: "user",
            content,
            timestamp: new Date().toISOString(),
        }
        setMessages(prev => [...prev, userMsg])

        try {
            console.log('🔵 Chat request starting, sessionId:', sessionId, 'content:', content)
            const response = await sendChatMessage({
                session_id: sessionId || undefined,
                content,
                language: "zh-CN",
                channel: "website",
            })
            console.log('🟢 Chat response received:', JSON.stringify(response.data, null, 2))
            const data = response.data.data
            console.log('🟡 Extracted data:', data)

            if (!sessionId && data.session_id) {
                setSessionId(data.session_id)
            }

            const aiMsg: ChatMessage = {
                id: data.reply_id || `ai_${Date.now()}`,
                sender: "ai",
                content: data.reply,
                intent: data.intent,
                confidence: data.confidence,
                sentiment: data.sentiment,
                sources: data.sources,
                model_used: data.model_used,
                needs_human: data.needs_human,
                timestamp: new Date().toISOString(),
            }
            setMessages(prev => [...prev, aiMsg])

            if (data.needs_human) {
                antMessage.info("已为您转接人工客服，请稍候...")
            }
        } catch (err: any) {
            const errorMsg = err?.response?.data?.message || "发送失败，请重试"
            antMessage.error(errorMsg)
        } finally {
            setLoading(false)
            setAiThinking(false)
        }
    }, [input, loading, sessionId])

    const handleKeyDown = (e: React.KeyboardEvent) => {
        if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault()
            sendMessage()
        }
    }

    const copyMessage = (content: string) => {
        navigator.clipboard.writeText(content).then(() => antMessage.success("已复制"))
    }

    return (
        <div className="flex flex-col h-full bg-gradient-to-br from-gray-50 to-blue-50/30">
            {/* Header */}
            <div className="bg-white/80 backdrop-blur-sm border-b border-gray-200 px-6 py-4 shadow-sm">
                <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                        <div className="w-10 h-10 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center shadow-lg">
                            <RobotOutlined className="text-white text-xl" />
                        </div>
                        <div>
                            <h2 className="text-lg font-bold text-gray-800">AI 智能客服</h2>
                            <p className="text-xs text-gray-500 flex items-center gap-1">
                                <span className="w-2 h-2 rounded-full bg-green-500 inline-block animate-pulse" />
                                在线 · 平均响应 &lt; 2 秒
                            </p>
                        </div>
                    </div>
                    <div className="flex items-center gap-2">
                        {sessionId && (
                            <Tag color="blue" className="text-xs">会话 {sessionId.slice(0, 8)}</Tag>
                        )}
                        <Tag color="geekblue">通义千问</Tag>
                    </div>
                </div>
            </div>

            {/* Messages */}
            <div className="flex-1 overflow-y-auto px-6 py-4 space-y-4">
                {messages.length === 0 && (
                    <div className="flex flex-col items-center justify-center h-full text-gray-400">
                        <div className="w-20 h-20 rounded-full bg-gradient-to-br from-blue-100 to-purple-100 flex items-center justify-center mb-4">
                            <RobotOutlined className="text-4xl text-blue-500" />
                        </div>
                        <h3 className="text-lg font-medium text-gray-600 mb-2">您好，我是 AI 智能客服</h3>
                        <p className="text-sm text-gray-400 mb-6">我可以帮您解答产品、订单、售后等问题</p>
                        <div className="grid grid-cols-2 gap-2 max-w-md">
                            {[
                                "有什么产品推荐？",
                                "如何查询我的订单？",
                                "退换货政策是什么？",
                                "转人工客服",
                            ].map((q) => (
                                <Button
                                    key={q}
                                    size="small"
                                    className="border-gray-200 text-gray-600 hover:border-blue-400 hover:text-blue-500"
                                    onClick={() => {
                                        setInput(q)
                                    }}
                                >
                                    {q}
                                </Button>
                            ))}
                        </div>
                    </div>
                )}

                {messages.map((msg) => {
                    const isUser = msg.sender === "user"
                    const sentimentInfo = msg.sentiment ? SENTIMENT_MAP[msg.sentiment] : null

                    return (
                        <div
                            key={msg.id}
                            className={`flex gap-3 ${isUser ? "justify-end" : "justify-start"}`}
                        >
                            {!isUser && (
                                <Avatar
                                    size={36}
                                    className="bg-gradient-to-br from-blue-500 to-purple-600 flex-shrink-0"
                                    icon={<RobotOutlined />}
                                />
                            )}

                            <div className={`max-w-[70%] ${isUser ? "order-1" : ""}`}>
                                <div
                                    className={`px-4 py-3 rounded-2xl text-sm leading-relaxed ${isUser
                                        ? "bg-blue-600 text-white rounded-tr-sm"
                                        : "bg-white text-gray-800 shadow-sm rounded-tl-sm border border-gray-100"
                                        }`}
                                >
                                    {msg.content.split("\n").map((line, i) => (
                                        <p key={i} className={i > 0 ? "mt-2" : ""}>{line}</p>
                                    ))}
                                </div>

                                {/* Meta info for AI messages */}
                                {!isUser && (
                                    <div className="mt-1.5 flex items-center gap-2 flex-wrap">
                                        <span className="text-xs text-gray-400">{formatTime(msg.timestamp)}</span>
                                        <ConfidenceBadge confidence={msg.confidence} />
                                        {msg.intent && (
                                            <Tag className="text-xs m-0">{AI_INTENT_MAP[msg.intent] || msg.intent}</Tag>
                                        )}
                                        {sentimentInfo && (
                                            <Tag color={sentimentInfo.color} className="text-xs m-0">{sentimentInfo.label}</Tag>
                                        )}
                                        {msg.needs_human && (
                                            <Tag color="red" className="text-xs m-0">已转人工</Tag>
                                        )}
                                        {msg.sources && msg.sources.length > 0 && (
                                            <Tag color="purple" className="text-xs m-0">
                                                引用 {msg.sources.length} 篇文档
                                            </Tag>
                                        )}
                                    </div>
                                )}

                                {/* Action buttons for AI messages */}
                                {!isUser && (
                                    <Space size="small" className="mt-1 opacity-0 hover:opacity-100 transition-opacity">
                                        <Tooltip title="复制">
                                            <Button
                                                size="small"
                                                type="text"
                                                icon={<CopyOutlined />}
                                                onClick={() => copyMessage(msg.content)}
                                            />
                                        </Tooltip>
                                        <Tooltip title="有帮助">
                                            <Button size="small" type="text" icon={<LikeOutlined />} />
                                        </Tooltip>
                                        <Tooltip title="无帮助">
                                            <Button size="small" type="text" icon={<DislikeOutlined />} />
                                        </Tooltip>
                                    </Space>
                                )}
                            </div>

                            {isUser && (
                                <Avatar
                                    size={36}
                                    className="bg-gray-300 flex-shrink-0"
                                    icon={<UserOutlined />}
                                />
                            )}
                        </div>
                    )
                })}

                {/* AI Thinking Indicator */}
                {aiThinking && (
                    <div className="flex gap-3 justify-start">
                        <Avatar
                            size={36}
                            className="bg-gradient-to-br from-blue-500 to-purple-600 flex-shrink-0"
                            icon={<RobotOutlined />}
                        />
                        <div className="px-4 py-3 bg-white rounded-2xl rounded-tl-sm shadow-sm border border-gray-100">
                            <div className="flex items-center gap-2">
                                <Spin size="small" />
                                <span className="text-sm text-gray-500">AI 正在思考...</span>
                            </div>
                        </div>
                    </div>
                )}

                {/* Typing indicator */}
                {typing && (
                    <div className="flex gap-3 justify-start">
                        <Avatar
                            size={36}
                            className="bg-gradient-to-br from-blue-500 to-purple-600 flex-shrink-0"
                            icon={<RobotOutlined />}
                        />
                        <div className="max-w-[70%]">
                            <div className="px-4 py-3 bg-white text-gray-800 rounded-2xl rounded-tl-sm shadow-sm border border-gray-100 text-sm">
                                {typing}
                                <span className="inline-block w-0.5 h-4 bg-blue-500 ml-1 animate-pulse" />
                            </div>
                        </div>
                    </div>
                )}

                <div ref={messagesEndRef} />
            </div>

            {/* Input Area */}
            <div className="bg-white/80 backdrop-blur-sm border-t border-gray-200 px-6 py-4">
                <div className="flex gap-3 items-end">
                    <TextArea
                        ref={inputRef}
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        onKeyDown={handleKeyDown}
                        placeholder="输入您的问题... (Enter 发送，Shift+Enter 换行)"
                        autoSize={{ minRows: 1, maxRows: 4 }}
                        className="flex-1 resize-none"
                        disabled={loading}
                    />
                    <Button
                        type="primary"
                        size="large"
                        icon={<SendOutlined />}
                        onClick={sendMessage}
                        disabled={!input.trim() || loading}
                        className="h-10 px-6 rounded-xl bg-gradient-to-r from-blue-600 to-purple-600 border-0"
                    >
                        发送
                    </Button>
                </div>
                <div className="mt-2 text-xs text-gray-400 flex items-center gap-4">
                    <span>AI 生成内容仅供参考</span>
                    {sessionId && (
                        <span className="flex items-center gap-1">
                            <ThunderboltOutlined /> 会话 ID: {sessionId.slice(0, 12)}...
                        </span>
                    )}
                </div>
            </div>
        </div>
    )
}
