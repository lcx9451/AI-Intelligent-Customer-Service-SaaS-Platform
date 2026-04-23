import { useState } from "react"
import { Card, Table, Button, Tag, Switch, Space, Modal, Form, Input, Select, message, Tabs, Spin } from "antd"
import { PlusOutlined, DeleteOutlined, CopyOutlined } from "@ant-design/icons"
import type { TabsProps } from "antd"

type ApiKey = {
    id: string
    name: string
    key: string
    status: "active" | "inactive"
    created_at: string
    last_used: string
    permissions: string[]
}

type Webhook = {
    id: string
    name: string
    url: string
    events: string[]
    status: "active" | "inactive"
    created_at: string
}

const MOCK_API_KEYS: ApiKey[] = [
    { id: "1", name: "Production Key", key: "sk_live_abc123****xyz", status: "active", created_at: "2026-01-15", last_used: "2026-04-19", permissions: ["chat", "sessions", "tickets"] },
    { id: "2", name: "Staging Key", key: "sk_test_def456****uvw", status: "active", created_at: "2026-02-20", last_used: "2026-04-18", permissions: ["chat"] },
    { id: "3", name: "Legacy Key", key: "sk_live_ghi789****rst", status: "inactive", created_at: "2025-11-10", last_used: "2026-03-01", permissions: ["chat", "sessions"] },
]

const MOCK_WEBHOOKS: Webhook[] = [
    { id: "1", name: "生产环境 Webhook", url: "https://api.example.com/webhook", events: ["session.created", "session.closed", "ticket.created"], status: "active", created_at: "2026-01-20" },
    { id: "2", name: "分析平台 Webhook", url: "https://analytics.example.com/receive", events: ["session.closed", "ticket.resolved"], status: "active", created_at: "2026-02-10" },
]

const permissionLabels: Record<string, string> = {
    chat: "对话",
    sessions: "会话",
    tickets: "工单",
    dashboard: "数据看板",
    settings: "设置",
}

const eventLabels: Record<string, string> = {
    "session.created": "会话创建",
    "session.closed": "会话关闭",
    "ticket.created": "工单创建",
    "ticket.resolved": "工单解决",
    "sentiment.alert": "情绪告警",
}

export default function ApiKeysSettingsPage() {
    const [apiKeys, setApiKeys] = useState(MOCK_API_KEYS)
    const [webhooks, setWebhooks] = useState(MOCK_WEBHOOKS)
    const [keyModalOpen, setKeyModalOpen] = useState(false)
    const [webhookModalOpen, setWebhookModalOpen] = useState(false)
    const [loading, setLoading] = useState(false)
    const [form] = Form.useForm()
    const [webhookForm] = Form.useForm()

    const handleSaveKey = async () => {
        const values = await form.validateFields()
        setLoading(true)
        setTimeout(() => {
            const newKey: ApiKey = {
                id: String(Date.now()),
                name: values.name,
                key: `sk_live_${Math.random().toString(36).slice(2, 8)}****${Math.random().toString(36).slice(2, 6)}`,
                status: "active",
                created_at: new Date().toISOString().split("T")[0],
                last_used: "-",
                permissions: values.permissions || [],
            }
            setApiKeys((prev) => [...prev, newKey])
            setKeyModalOpen(false)
            setLoading(false)
            message.success("API Key 已创建")
        }, 500)
    }

    const handleSaveWebhook = async () => {
        const values = await webhookForm.validateFields()
        setLoading(true)
        setTimeout(() => {
            const newWebhook: Webhook = {
                id: String(Date.now()),
                name: values.name,
                url: values.url,
                events: values.events || [],
                status: "active",
                created_at: new Date().toISOString().split("T")[0],
            }
            setWebhooks((prev) => [...prev, newWebhook])
            setWebhookModalOpen(false)
            setLoading(false)
            message.success("Webhook 已创建")
        }, 500)
    }

    const keyColumns = [
        { title: "名称", dataIndex: "name", key: "name", width: 160 },
        {
            title: "API Key",
            dataIndex: "key",
            key: "key",
            render: (k: string) => (
                <span className="font-mono text-xs flex items-center gap-2">
                    {k}
                    <Button type="text" size="small" icon={<CopyOutlined />} onClick={() => { navigator.clipboard.writeText(k); message.success("已复制") }} />
                </span>
            ),
        },
        {
            title: "权限",
            dataIndex: "permissions",
            key: "permissions",
            width: 180,
            render: (perms: string[]) => (
                <Space wrap>
                    {perms.map((p) => <Tag key={p}>{permissionLabels[p] || p}</Tag>)}
                </Space>
            ),
        },
        {
            title: "状态",
            dataIndex: "status",
            key: "status",
            width: 80,
            render: (s: string, r: ApiKey) => (
                <Switch size="small" checked={s === "active"} onChange={() => setApiKeys((prev) => prev.map((k) => (k.id === r.id ? { ...k, status: k.status === "active" ? "inactive" : "active" } : k)))} />
            ),
        },
        { title: "最后使用", dataIndex: "last_used", key: "last_used", width: 120 },
        {
            title: "操作",
            key: "actions",
            width: 120,
            render: (_: unknown, r: ApiKey) => (
                <Button type="link" size="small" danger icon={<DeleteOutlined />} onClick={() => {
                    Modal.confirm({ title: "确认删除", content: "删除后无法恢复", onOk: () => { setApiKeys((prev) => prev.filter((k) => k.id !== r.id)); message.success("已删除") } })
                }}>
                    删除
                </Button>
            ),
        },
    ]

    const webhookColumns = [
        { title: "名称", dataIndex: "name", key: "name", width: 180 },
        { title: "URL", dataIndex: "url", key: "url", ellipsis: true, render: (u: string) => <span className="font-mono text-xs">{u}</span> },
        {
            title: "事件",
            dataIndex: "events",
            key: "events",
            width: 200,
            render: (events: string[]) => (
                <Space wrap>
                    {events.map((e) => <Tag key={e}>{eventLabels[e] || e}</Tag>)}
                </Space>
            ),
        },
        {
            title: "状态",
            dataIndex: "status",
            key: "status",
            width: 80,
            render: (s: string, r: Webhook) => (
                <Switch size="small" checked={s === "active"} onChange={() => setWebhooks((prev) => prev.map((w) => (w.id === r.id ? { ...w, status: w.status === "active" ? "inactive" : "active" } : w)))} />
            ),
        },
        { title: "创建时间", dataIndex: "created_at", key: "created_at", width: 120 },
        {
            title: "操作",
            key: "actions",
            width: 120,
            render: (_: unknown, r: Webhook) => (
                <Button type="link" size="small" danger icon={<DeleteOutlined />} onClick={() => {
                    Modal.confirm({ title: "确认删除", content: "删除后无法恢复", onOk: () => { setWebhooks((prev) => prev.filter((w) => w.id !== r.id)); message.success("已删除") } })
                }}>
                    删除
                </Button>
            ),
        },
    ]

    const tabsItems: TabsProps["items"] = [
        {
            key: "keys",
            label: "API 密钥",
            children: (
                <Card title="API 密钥管理" extra={<Button type="primary" icon={<PlusOutlined />} onClick={() => setKeyModalOpen(true)} loading={loading}>创建密钥</Button>}>
                    <div className="bg-yellow-50 border border-yellow-200 rounded p-3 mb-4 text-sm text-yellow-700">
                        请妥善保管您的 API 密钥，创建后仅显示一次完整密钥
                    </div>
                    <Table columns={keyColumns} dataSource={apiKeys} rowKey="id" pagination={false} scroll={{ x: 900 }} />
                </Card>
            ),
        },
        {
            key: "webhooks",
            label: "Webhook 配置",
            children: (
                <Card title="Webhook 配置" extra={<Button type="primary" icon={<PlusOutlined />} onClick={() => setWebhookModalOpen(true)} loading={loading}>添加 Webhook</Button>}>
                    <Table columns={webhookColumns} dataSource={webhooks} rowKey="id" pagination={false} scroll={{ x: 900 }} />
                </Card>
            ),
        },
    ]

    return (
        <div className="h-full overflow-y-auto bg-slate-50 p-6">
            <div className="mb-6">
                <h1 className="text-xl font-semibold text-gray-900">开放 API</h1>
                <p className="text-sm text-gray-500 mt-1">管理 API 密钥和 Webhook 配置</p>
            </div>

            <Tabs defaultActiveKey="keys" items={tabsItems} />

            <Modal title="创建 API 密钥" open={keyModalOpen} onOk={handleSaveKey} onCancel={() => setKeyModalOpen(false)} confirmLoading={loading}>
                <Form form={form} layout="vertical">
                    <Form.Item name="name" label="密钥名称" rules={[{ required: true, message: "请输入密钥名称" }]}>
                        <Input placeholder="例如：Production Key" />
                    </Form.Item>
                    <Form.Item name="permissions" label="权限" rules={[{ required: true, message: "请选择权限" }]}>
                        <Select mode="multiple">
                            {Object.entries(permissionLabels).map(([k, v]) => <Select.Option key={k} value={k}>{v}</Select.Option>)}
                        </Select>
                    </Form.Item>
                </Form>
            </Modal>

            <Modal title="添加 Webhook" open={webhookModalOpen} onOk={handleSaveWebhook} onCancel={() => setWebhookModalOpen(false)} confirmLoading={loading}>
                <Form form={webhookForm} layout="vertical">
                    <Form.Item name="name" label="Webhook 名称" rules={[{ required: true, message: "请输入名称" }]}>
                        <Input placeholder="例如：生产环境 Webhook" />
                    </Form.Item>
                    <Form.Item name="url" label="Webhook URL" rules={[{ required: true, message: "请输入 URL" }]}>
                        <Input placeholder="https://example.com/webhook" />
                    </Form.Item>
                    <Form.Item name="events" label="订阅事件" rules={[{ required: true, message: "请选择事件" }]}>
                        <Select mode="multiple">
                            {Object.entries(eventLabels).map(([k, v]) => <Select.Option key={k} value={k}>{v}</Select.Option>)}
                        </Select>
                    </Form.Item>
                </Form>
            </Modal>
        </div>
    )
}
