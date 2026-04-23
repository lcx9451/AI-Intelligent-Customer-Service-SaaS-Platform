import { useState, useEffect, useMemo } from "react"
import { useParams, useNavigate } from "react-router-dom"
import { Button, Tag, Card, Descriptions, Form, Input, Select, message, Space, Spin, Modal } from "antd"
import { ArrowLeftOutlined, EditOutlined, CheckOutlined, ClockCircleOutlined, SplitCellsOutlined, MergeCellsOutlined } from "@ant-design/icons"
import dayjs from "dayjs"
import { TransferButton } from "@/components/business/TransferButton"
import { useTicket, useUpdateTicket, useRemindTicket, useMergeTicket, useSplitTicket } from "@/hooks/useTickets"

const { TextArea } = Input

const priorityLabels: Record<string, { label: string; color: string }> = {
    p0: { label: "P0 紧急", color: "red" },
    p1: { label: "P1 高", color: "orange" },
    p2: { label: "P2 中", color: "blue" },
    p3: { label: "P3 低", color: "default" },
}

const statusLabels: Record<string, { label: string; color: string }> = {
    open: { label: "待处理", color: "red" },
    in_progress: { label: "处理中", color: "blue" },
    waiting_customer: { label: "等待客户", color: "orange" },
    resolved: { label: "已解决", color: "green" },
    closed: { label: "已关闭", color: "default" },
}

const categoryLabels: Record<string, string> = {
    logistics: "物流",
    product_quality: "产品质量",
    return_exchange: "退换货",
    technical_support: "技术支持",
    account: "账户",
    complaint: "投诉",
    other: "其他",
}

export default function TicketDetailPage() {
    const { id } = useParams<{ id: string }>()
    const navigate = useNavigate()
    const [editing, setEditing] = useState(false)
    const [form] = Form.useForm()
    const [slaCountdown, setSlaCountdown] = useState("")
    const [mergeModalOpen, setMergeModalOpen] = useState(false)
    const [splitModalOpen, setSplitModalOpen] = useState(false)
    const [mergeTargetId, setMergeTargetId] = useState("")
    const [splitDescriptions, setSplitDescriptions] = useState(["", ""])

    const { data: ticketRes, isLoading } = useTicket(id ?? "")
    const updateMutation = useUpdateTicket()
    const remindMutation = useRemindTicket()
    const mergeMutation = useMergeTicket()
    const splitMutation = useSplitTicket()

    const ticket = ticketRes?.data

    useEffect(() => {
        if (ticket) {
            form.setFieldsValue(ticket)
        }
    }, [ticket])

    useEffect(() => {
        if (!ticket?.sla_deadline) return
        const updateCountdown = () => {
            const diff = dayjs(ticket.sla_deadline).diff(dayjs(), "second")
            if (diff <= 0) {
                setSlaCountdown("已超时")
                return
            }
            const h = Math.floor(diff / 3600)
            const m = Math.floor((diff % 3600) / 60)
            const s = diff % 60
            setSlaCountdown(`${h.toString().padStart(2, "0")}:${m.toString().padStart(2, "0")}:${s.toString().padStart(2, "0")}`)
        }
        updateCountdown()
        const timer = setInterval(updateCountdown, 1000)
        return () => clearInterval(timer)
    }, [ticket?.sla_deadline])

    const handleSave = async () => {
        const values = await form.validateFields()
        if (!ticket?.id) return
        updateMutation.mutate(
            { id: ticket.id, data: values },
            { onSuccess: () => { setEditing(false); message.success("保存成功") } }
        )
    }

    const handleStatusChange = async (newStatus: string) => {
        if (!ticket?.id) return
        updateMutation.mutate(
            { id: ticket.id, data: { status: newStatus } },
            { onSuccess: () => message.success("状态已更新") }
        )
    }

    const handleRemind = () => {
        if (!ticket?.id) return
        remindMutation.mutate(ticket.id, { onSuccess: () => message.success("已发送催办通知") })
    }

    const handleMerge = () => {
        if (!ticket?.id || !mergeTargetId) return
        mergeMutation.mutate(
            { id: ticket.id, target_ticket_id: mergeTargetId },
            { onSuccess: () => { setMergeModalOpen(false); message.success("工单已合并") } }
        )
    }

    const handleSplit = () => {
        if (!ticket?.id) return
        const filtered = splitDescriptions.filter(d => d.trim())
        if (filtered.length < 2) {
            message.warning("至少需要2个描述")
            return
        }
        splitMutation.mutate(
            { id: ticket.id, descriptions: filtered },
            { onSuccess: () => { setSplitModalOpen(false); message.success("工单已拆分") } }
        )
    }

    const priority = ticket ? priorityLabels[ticket.priority] : null
    const status = ticket ? statusLabels[ticket.status] : null
    const isOverdue = ticket?.sla_deadline && new Date(ticket.sla_deadline) < new Date()

    const loadingState = useMemo(() => (
        <div className="h-full flex items-center justify-center">
            <Spin size="large" tip="加载中..." />
        </div>
    ), [])

    const notFoundState = useMemo(() => (
        <div className="h-full flex items-center justify-center">
            <div className="text-gray-400">工单不存在</div>
        </div>
    ), [])

    if (isLoading) return loadingState
    if (!ticket) return notFoundState

    return (
        <div className="h-full overflow-y-auto bg-slate-50">
            <div className="bg-white border-b px-6 py-4">
                <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                        <Button type="text" icon={<ArrowLeftOutlined />} onClick={() => navigate("/workspace/tickets")} />
                        <div>
                            <h1 className="text-lg font-semibold text-gray-900">{ticket.ticket_number || ticket.id}</h1>
                            <div className="flex items-center gap-2 mt-1">
                                <Tag color={priority?.color}>{priority?.label}</Tag>
                                <Tag color={status?.color}>{status?.label}</Tag>
                                {isOverdue && <Tag color="red">已超 SLA</Tag>}
                                {ticket.sla_deadline && !isOverdue && (
                                    <Tag icon={<ClockCircleOutlined />} color="orange">
                                        SLA 倒计时: {slaCountdown}
                                    </Tag>
                                )}
                            </div>
                        </div>
                    </div>
                    <div className="flex items-center gap-2">
                        <Select
                            value={ticket.status}
                            onChange={handleStatusChange}
                            style={{ width: 140 }}
                            options={[
                                { value: "open", label: "待处理" },
                                { value: "in_progress", label: "处理中" },
                                { value: "waiting_customer", label: "等待客户" },
                                { value: "resolved", label: "已解决" },
                                { value: "closed", label: "已关闭" },
                            ]}
                        />
                        <Button icon={<MergeCellsOutlined />} onClick={() => setMergeModalOpen(true)} size="small">合并</Button>
                        <Button icon={<SplitCellsOutlined />} onClick={() => setSplitModalOpen(true)} size="small">拆分</Button>
                        <Button onClick={handleRemind} size="small">催办</Button>
                        <TransferButton sessionId={ticket.session_id} />
                        <Button
                            icon={editing ? <CheckOutlined /> : <EditOutlined />}
                            onClick={() => {
                                if (editing) handleSave()
                                else setEditing(true)
                            }}
                            type={editing ? "primary" : "default"}
                        >
                            {editing ? "保存" : "编辑"}
                        </Button>
                    </div>
                </div>
            </div>

            <div className="p-6 space-y-4">
                <Card title="关键信息" size="small">
                    <Descriptions column={2} size="small" bordered>
                        <Descriptions.Item label="工单号">{ticket.ticket_number || ticket.id}</Descriptions.Item>
                        <Descriptions.Item label="客户 ID">{ticket.customer_id}</Descriptions.Item>
                        <Descriptions.Item label="关联会话">{ticket.session_id || "-"}</Descriptions.Item>
                        <Descriptions.Item label="负责人">{ticket.assigned_to || "未分配"}</Descriptions.Item>
                        <Descriptions.Item label="创建时间">{dayjs(ticket.created_at).format("YYYY-MM-DD HH:mm")}</Descriptions.Item>
                        <Descriptions.Item label="更新时间">{dayjs(ticket.updated_at).format("YYYY-MM-DD HH:mm")}</Descriptions.Item>
                        <Descriptions.Item label="SLA 截止时间" span={2}>
                            <span className={isOverdue ? "text-red-500 font-medium" : ""}>
                                {ticket.sla_deadline ? dayjs(ticket.sla_deadline).format("YYYY-MM-DD HH:mm") : "无"}
                            </span>
                        </Descriptions.Item>
                    </Descriptions>
                </Card>

                <Card title="详细信息" size="small">
                    {editing ? (
                        <Form form={form} layout="vertical" className="space-y-4">
                            <Form.Item name="title" label="标题" rules={[{ required: true }]}>
                                <Input />
                            </Form.Item>
                            <Form.Item name="category" label="分类">
                                <Select allowClear>
                                    <Select.Option value="logistics">物流</Select.Option>
                                    <Select.Option value="product_quality">产品质量</Select.Option>
                                    <Select.Option value="return_exchange">退换货</Select.Option>
                                    <Select.Option value="technical_support">技术支持</Select.Option>
                                    <Select.Option value="account">账户</Select.Option>
                                    <Select.Option value="complaint">投诉</Select.Option>
                                    <Select.Option value="other">其他</Select.Option>
                                </Select>
                            </Form.Item>
                            <Form.Item name="priority" label="优先级" rules={[{ required: true }]}>
                                <Select>
                                    <Select.Option value="p0">P0 紧急</Select.Option>
                                    <Select.Option value="p1">P1 高</Select.Option>
                                    <Select.Option value="p2">P2 中</Select.Option>
                                    <Select.Option value="p3">P3 低</Select.Option>
                                </Select>
                            </Form.Item>
                            <Form.Item name="assigned_to" label="负责人">
                                <Input />
                            </Form.Item>
                            <Form.Item name="description" label="描述">
                                <TextArea rows={4} />
                            </Form.Item>
                        </Form>
                    ) : (
                        <div className="space-y-3">
                            <div>
                                <span className="text-sm text-gray-500">标题</span>
                                <p className="text-base font-medium text-gray-900 mt-1">{ticket.title}</p>
                            </div>
                            <div>
                                <span className="text-sm text-gray-500">分类</span>
                                <p className="mt-1">
                                    <Tag>{categoryLabels[ticket.category || "other"] || "未分类"}</Tag>
                                </p>
                            </div>
                            <div>
                                <span className="text-sm text-gray-500">描述</span>
                                <p className="text-gray-700 mt-1 whitespace-pre-wrap">{ticket.description}</p>
                            </div>
                        </div>
                    )}
                </Card>

                <Card title="处理记录" size="small">
                    <div className="space-y-3">
                        <div className="flex gap-3">
                            <div className="w-2 h-2 rounded-full bg-blue-500 mt-2 shrink-0" />
                            <div>
                                <p className="text-sm text-gray-700">工单创建</p>
                                <p className="text-xs text-gray-400">{dayjs(ticket.created_at).format("YYYY-MM-DD HH:mm")}</p>
                            </div>
                        </div>
                        {ticket.assigned_to && (
                            <div className="flex gap-3">
                                <div className="w-2 h-2 rounded-full bg-green-500 mt-2 shrink-0" />
                                <div>
                                    <p className="text-sm text-gray-700">工单已分配给 {ticket.assigned_to}</p>
                                    <p className="text-xs text-gray-400">{dayjs(ticket.updated_at).format("YYYY-MM-DD HH:mm")}</p>
                                </div>
                            </div>
                        )}
                    </div>
                </Card>

                <Card title="回复" size="small">
                    <Space direction="vertical" className="w-full">
                        <TextArea rows={3} placeholder="输入回复内容..." />
                        <div className="flex justify-end gap-2">
                            <Button>添加内部备注</Button>
                            <Button type="primary">发送回复</Button>
                        </div>
                    </Space>
                </Card>
            </div>

            <Modal
                title="合并工单"
                open={mergeModalOpen}
                onOk={handleMerge}
                onCancel={() => setMergeModalOpen(false)}
            >
                <Input placeholder="输入目标工单号" value={mergeTargetId} onChange={e => setMergeTargetId(e.target.value)} />
            </Modal>

            <Modal
                title="拆分工单"
                open={splitModalOpen}
                onOk={handleSplit}
                onCancel={() => setSplitModalOpen(false)}
            >
                <div className="space-y-3">
                    <TextArea
                        rows={2}
                        placeholder="子工单1描述"
                        value={splitDescriptions[0]}
                        onChange={e => setSplitDescriptions([e.target.value, splitDescriptions[1]])}
                    />
                    <TextArea
                        rows={2}
                        placeholder="子工单2描述"
                        value={splitDescriptions[1]}
                        onChange={e => setSplitDescriptions([splitDescriptions[0], e.target.value])}
                    />
                </div>
            </Modal>
        </div>
    )
}
