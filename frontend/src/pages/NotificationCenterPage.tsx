import { useState } from "react"
import { Card, Tabs, Table, Tag, Space, Button, Modal, Form, Input, Select, message, Badge, Tooltip } from "antd"
import {
    BellOutlined,
    MailOutlined,
    MobileOutlined,
    GlobalOutlined,
    PlusOutlined,
    SettingOutlined,
} from "@ant-design/icons"

const { TextArea } = Input

interface Notification {
    id: string
    title: string
    content: string
    channel: string
    recipient: string
    priority: string
    status: string
    created_at: string
}

interface NotificationRule {
    id: string
    name: string
    event_type: string
    channels: string[]
    recipients: string[]
    enabled: boolean
    cooldown_seconds: number
}

export default function NotificationCenterPage() {
    const [activeTab, setActiveTab] = useState("notifications")
    const [isRuleModalOpen, setIsRuleModalOpen] = useState(false)
    const [form] = Form.useForm()

    const channelNames: Record<string, string> = {
        email: "邮件",
        sms: "短信",
        push: "推送",
        in_app: "站内通知",
    }

    const mockNotifications: Notification[] = [
        {
            id: "1",
            title: "情绪告警：检测到负面情绪激增",
            content: "过去2小时内客户满意度低于阈值",
            channel: "email",
            recipient: "admin@example.com",
            priority: "high",
            status: "sent",
            created_at: "2024-03-15 10:30",
        },
        {
            id: "2",
            title: "工单升级通知",
            content: "工单 #1234 已升级至主管处理",
            channel: "in_app",
            recipient: "主管",
            priority: "critical",
            status: "delivered",
            created_at: "2024-03-15 09:15",
        },
        {
            id: "3",
            title: "日报已生成",
            content: "您的每日数据分析报告已生成",
            channel: "email",
            recipient: "manager@example.com",
            priority: "low",
            status: "sent",
            created_at: "2024-03-15 08:00",
        },
    ]

    const mockRules: NotificationRule[] = [
        {
            id: "1",
            name: "情绪告警",
            event_type: "sentiment_alert",
            channels: ["email", "in_app"],
            recipients: ["admin", "supervisor"],
            enabled: true,
            cooldown_seconds: 300,
        },
        {
            id: "2",
            name: "工单升级",
            event_type: "ticket_escalation",
            channels: ["email", "sms", "in_app"],
            recipients: ["supervisor", "manager"],
            enabled: true,
            cooldown_seconds: 60,
        },
        {
            id: "3",
            name: "SLA违约警告",
            event_type: "sla_breach",
            channels: ["email"],
            recipients: ["admin"],
            enabled: false,
            cooldown_seconds: 600,
        },
    ]

    const priorityMap: Record<string, { text: string; color: string }> = {
        low: { text: "低", color: "default" },
        medium: { text: "中", color: "blue" },
        high: { text: "高", color: "orange" },
        critical: { text: "紧急", color: "red" },
    }

    const statusMap: Record<string, { text: string; color: string }> = {
        pending: { color: "default", text: "待发送" },
        sent: { color: "blue", text: "已发送" },
        delivered: { color: "green", text: "已送达" },
        failed: { color: "red", text: "发送失败" },
    }

    const eventTypes: Record<string, string> = {
        sentiment_alert: "情绪告警",
        ticket_escalation: "工单升级",
        sla_breach: "SLA违约",
        system_error: "系统错误",
    }

    const notificationColumns = [
        {
            title: "标题",
            dataIndex: "title",
            key: "title",
            render: (text: string, record: Notification) => (
                <div>
                    <span className="font-medium text-gray-900">{text}</span>
                    <div className="text-xs text-gray-500 mt-1 truncate max-w-md">{record.content}</div>
                </div>
            ),
        },
        {
            title: "渠道",
            dataIndex: "channel",
            key: "channel",
            width: 120,
            render: (channel: string) => {
                const icons: Record<string, any> = {
                    email: <MailOutlined className="text-blue-500" />,
                    sms: <MobileOutlined className="text-green-500" />,
                    push: <GlobalOutlined className="text-purple-500" />,
                    in_app: <BellOutlined className="text-orange-500" />,
                }
                return (
                    <Space>
                        {icons[channel]}
                        <span>{channelNames[channel] || channel}</span>
                    </Space>
                )
            },
        },
        {
            title: "优先级",
            dataIndex: "priority",
            key: "priority",
            width: 100,
            render: (priority: string) => {
                const p = priorityMap[priority] || { text: priority, color: "default" }
                return <Tag color={p.color}>{p.text}</Tag>
            },
        },
        {
            title: "状态",
            dataIndex: "status",
            key: "status",
            width: 100,
            render: (status: string) => {
                const s = statusMap[status] || { color: "default", text: status }
                return <Badge color={s.color} text={s.text} />
            },
        },
        {
            title: "时间",
            dataIndex: "created_at",
            key: "created_at",
            width: 150,
        },
    ]

    const ruleColumns = [
        {
            title: "规则名称",
            dataIndex: "name",
            key: "name",
            render: (text: string, record: NotificationRule) => (
                <div className="flex items-center gap-2">
                    <span className="font-medium">{text}</span>
                    {record.enabled ? (
                        <Badge status="success" text="启用" />
                    ) : (
                        <Badge status="default" text="禁用" />
                    )}
                </div>
            ),
        },
        {
            title: "事件类型",
            dataIndex: "event_type",
            key: "event_type",
            width: 150,
            render: (type: string) => <Tag>{eventTypes[type] || type}</Tag>,
        },
        {
            title: "通知渠道",
            dataIndex: "channels",
            key: "channels",
            width: 200,
            render: (channels: string[]) => (
                <Space>
                    {channels.map(ch => (
                        <Tag key={ch} color="blue">{channelNames[ch] || ch}</Tag>
                    ))}
                </Space>
            ),
        },
        {
            title: "接收人",
            dataIndex: "recipients",
            key: "recipients",
            width: 200,
            render: (recipients: string[]) => recipients.join(", "),
        },
        {
            title: "冷却时间",
            dataIndex: "cooldown_seconds",
            key: "cooldown_seconds",
            width: 120,
            render: (seconds: number) => `${seconds / 60} 分钟`,
        },
        {
            title: "操作",
            key: "actions",
            width: 100,
            render: (_: any, record: NotificationRule) => (
                <Space>
                    <Tooltip title="编辑">
                        <Button type="text" size="small">编辑</Button>
                    </Tooltip>
                </Space>
            ),
        },
    ]

    const handleCreateRule = async () => {
        try {
            const values = await form.validateFields()
            message.success("通知规则创建成功！")
            setIsRuleModalOpen(false)
        } catch (err) {
            // Validation error
        }
    }

    return (
        <div className="space-y-6">
            <div className="flex justify-between items-center">
                <div>
                    <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
                        <BellOutlined className="text-orange-500" />
                        通知中心
                    </h1>
                    <p className="text-gray-500 mt-1">多渠道告警和基于规则的通知管理</p>
                </div>
                <Button
                    type="primary"
                    icon={<PlusOutlined />}
                    onClick={() => setIsRuleModalOpen(true)}
                    className="bg-gradient-to-r from-orange-500 to-red-500 border-none shadow-lg shadow-orange-500/30"
                >
                    新建规则
                </Button>
            </div>

            <div className="grid grid-cols-4 gap-4">
                <Card className="rounded-2xl shadow-sm border-gray-100">
                    <div className="text-sm text-gray-500">近30天发送总数</div>
                    <div className="text-3xl font-bold text-blue-600 mt-2">1,234</div>
                </Card>
                <Card className="rounded-2xl shadow-sm border-gray-100">
                    <div className="text-sm text-gray-500">发送成功率</div>
                    <div className="text-3xl font-bold text-green-600 mt-2">98.5%</div>
                </Card>
                <Card className="rounded-2xl shadow-sm border-gray-100">
                    <div className="text-sm text-gray-500">活跃规则数</div>
                    <div className="text-3xl font-bold text-orange-600 mt-2">5</div>
                </Card>
                <Card className="rounded-2xl shadow-sm border-gray-100">
                    <div className="text-sm text-gray-500">24小时失败</div>
                    <div className="text-3xl font-bold text-red-600 mt-2">3</div>
                </Card>
            </div>

            <Card className="rounded-2xl shadow-sm border-gray-100">
                <Tabs
                    activeKey={activeTab}
                    onChange={setActiveTab}
                    items={[
                        {
                            key: "notifications",
                            label: <span><BellOutlined /> 通知列表</span>,
                            children: (
                                <Table
                                    columns={notificationColumns}
                                    dataSource={mockNotifications}
                                    rowKey="id"
                                    pagination={{ pageSize: 10 }}
                                />
                            ),
                        },
                        {
                            key: "rules",
                            label: <span><SettingOutlined /> 通知规则</span>,
                            children: (
                                <Table
                                    columns={ruleColumns}
                                    dataSource={mockRules}
                                    rowKey="id"
                                    pagination={{ pageSize: 10 }}
                                />
                            ),
                        },
                    ]}
                />
            </Card>

            <Modal
                title="创建通知规则"
                open={isRuleModalOpen}
                onOk={handleCreateRule}
                onCancel={() => setIsRuleModalOpen(false)}
                width={600}
                okText="创建"
                cancelText="取消"
            >
                <Form form={form} layout="vertical" className="mt-4">
                    <Form.Item
                        name="name"
                        label="规则名称"
                        rules={[{ required: true, message: "请输入规则名称" }]}
                    >
                        <Input placeholder="例如：情绪告警" />
                    </Form.Item>
                    <Form.Item
                        name="event_type"
                        label="事件类型"
                        rules={[{ required: true, message: "请选择事件类型" }]}
                    >
                        <Select placeholder="请选择事件">
                            <Select.Option value="sentiment_alert">情绪告警</Select.Option>
                            <Select.Option value="ticket_escalation">工单升级</Select.Option>
                            <Select.Option value="sla_breach">SLA违约</Select.Option>
                            <Select.Option value="system_error">系统错误</Select.Option>
                        </Select>
                    </Form.Item>
                    <Form.Item
                        name="channels"
                        label="通知渠道"
                        rules={[{ required: true, message: "请选择通知渠道" }]}
                    >
                        <Select mode="multiple" placeholder="请选择渠道">
                            <Select.Option value="email">邮件</Select.Option>
                            <Select.Option value="sms">短信</Select.Option>
                            <Select.Option value="push">推送通知</Select.Option>
                            <Select.Option value="in_app">站内通知</Select.Option>
                        </Select>
                    </Form.Item>
                    <Form.Item
                        name="recipients"
                        label="接收人"
                        rules={[{ required: true, message: "请输入接收人" }]}
                    >
                        <Select mode="tags" placeholder="输入用户ID或角色" />
                    </Form.Item>
                    <Form.Item
                        name="cooldown_seconds"
                        label="冷却时间（秒）"
                        initialValue={300}
                    >
                        <Input type="number" />
                    </Form.Item>
                </Form>
            </Modal>
        </div>
    )
}
