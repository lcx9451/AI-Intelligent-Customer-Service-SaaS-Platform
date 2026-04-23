import { useState } from "react"
import { Card, Table, Button, Switch, Tag, Space, Modal, Form, Input, message } from "antd"
import { PlusOutlined, EditOutlined, DeleteOutlined } from "@ant-design/icons"

type ComplianceRule = {
    id: string
    name: string
    type: "data_masking" | "retention" | "export" | "audit"
    description: string
    status: "active" | "inactive"
    updated_at: string
}

const MOCK_RULES: ComplianceRule[] = [
    { id: "1", name: "客户手机号脱敏", type: "data_masking", description: "对客户手机号中间4位进行脱敏处理", status: "active", updated_at: "2026-04-15" },
    { id: "2", name: "邮件地址脱敏", type: "data_masking", description: "对客户邮箱地址@前部分进行脱敏", status: "active", updated_at: "2026-04-14" },
    { id: "3", name: "会话记录保留90天", type: "retention", description: "所有会话记录自动保留90天后删除", status: "active", updated_at: "2026-04-10" },
    { id: "4", name: "审计日志保留1年", type: "audit", description: "所有操作日志保留1年", status: "active", updated_at: "2026-04-10" },
    { id: "5", name: "数据导出审批", type: "export", description: "数据导出需要主管审批", status: "inactive", updated_at: "2026-03-20" },
]

const typeLabels: Record<string, string> = {
    data_masking: "数据脱敏",
    retention: "数据保留",
    export: "导出管控",
    audit: "审计日志",
}

const typeColors: Record<string, string> = {
    data_masking: "blue",
    retention: "green",
    export: "orange",
    audit: "purple",
}

export default function ComplianceSettingsPage() {
    const [rules, setRules] = useState(MOCK_RULES)
    const [modalOpen, setModalOpen] = useState(false)
    const [editingRule, setEditingRule] = useState<ComplianceRule | null>(null)
    const [form] = Form.useForm()
    const [auditModalOpen, setAuditModalOpen] = useState(false)

    const handleOpenModal = (rule?: ComplianceRule) => {
        setEditingRule(rule || null)
        if (rule) form.setFieldsValue(rule)
        else form.resetFields()
        setModalOpen(true)
    }

    const handleSave = async () => {
        const values = await form.validateFields()
        if (editingRule) {
            setRules((prev) => prev.map((r) => (r.id === editingRule.id ? { ...r, ...values, updated_at: new Date().toISOString().split("T")[0] } : r)))
            message.success("规则已更新")
        } else {
            setRules((prev) => [...prev, { id: String(Date.now()), ...values, status: "inactive", updated_at: new Date().toISOString().split("T")[0] }])
            message.success("规则已添加")
        }
        setModalOpen(false)
    }

    const handleDelete = (id: string) => {
        Modal.confirm({
            title: "确认删除",
            content: "删除后无法恢复，确定要删除该规则吗？",
            onOk: () => {
                setRules((prev) => prev.filter((r) => r.id !== id))
                message.success("规则已删除")
            },
        })
    }

    const handleToggle = (rule: ComplianceRule) => {
        setRules((prev) => prev.map((r) => (r.id === rule.id ? { ...r, status: r.status === "active" ? "inactive" : "active" } : r)))
        message.success(`规则已${rule.status === "active" ? "禁用" : "启用"}`)
    }

    const columns = [
        { title: "规则名称", dataIndex: "name", key: "name", width: 180 },
        {
            title: "类型",
            dataIndex: "type",
            key: "type",
            width: 100,
            render: (t: string) => <Tag color={typeColors[t]}>{typeLabels[t]}</Tag>,
        },
        { title: "描述", dataIndex: "description", key: "description", ellipsis: true },
        {
            title: "状态",
            dataIndex: "status",
            key: "status",
            width: 80,
            render: (s: string, r: ComplianceRule) => (
                <Switch size="small" checked={s === "active"} onChange={() => handleToggle(r)} />
            ),
        },
        { title: "更新时间", dataIndex: "updated_at", key: "updated_at", width: 120 },
        {
            title: "操作",
            key: "actions",
            width: 140,
            render: (_: unknown, r: ComplianceRule) => (
                <Space>
                    <Button type="link" size="small" icon={<EditOutlined />} onClick={() => handleOpenModal(r)}>编辑</Button>
                    <Button type="link" size="small" danger icon={<DeleteOutlined />} onClick={() => handleDelete(r.id)}>删除</Button>
                </Space>
            ),
        },
    ]

    const auditColumns = [
        { title: "操作", dataIndex: "action", key: "action", width: 150 },
        { title: "操作用户", dataIndex: "user", key: "user", width: 180 },
        { title: "IP地址", dataIndex: "ip", key: "ip", width: 150 },
        { title: "时间", dataIndex: "time", key: "time", width: 180 },
    ]

    return (
        <div className="h-full overflow-y-auto bg-slate-50 p-6">
            <div className="mb-6">
                <h1 className="text-xl font-semibold text-gray-900">合规设置</h1>
                <p className="text-sm text-gray-500 mt-1">数据脱敏、审计日志和合规规则管理</p>
            </div>

            <div className="space-y-6">
                <Card
                    title="数据脱敏规则"
                    extra={<Button type="primary" icon={<PlusOutlined />} onClick={() => handleOpenModal()}>添加规则</Button>}
                >
                    <Table
                        columns={columns}
                        dataSource={rules}
                        rowKey="id"
                        pagination={false}
                        scroll={{ x: 900 }}
                    />
                </Card>

                <Card title="审计日志" extra={<Button onClick={() => setAuditModalOpen(true)}>查看全部</Button>}>
                    <Table
                        columns={auditColumns}
                        dataSource={[
                            { id: 1, action: "用户登录", user: "admin@example.com", ip: "192.168.1.100", time: "2026-04-19 10:30" },
                            { id: 2, action: "查看客户数据", user: "agent@example.com", ip: "192.168.1.101", time: "2026-04-19 10:15" },
                            { id: 3, action: "导出报告", user: "admin@example.com", ip: "192.168.1.100", time: "2026-04-19 09:45" },
                            { id: 4, action: "修改AI配置", user: "admin@example.com", ip: "192.168.1.100", time: "2026-04-19 09:00" },
                        ]}
                        rowKey="id"
                        pagination={{ pageSize: 5 }}
                    />
                </Card>
            </div>

            <Modal
                title={editingRule ? "编辑规则" : "添加规则"}
                open={modalOpen}
                onOk={handleSave}
                onCancel={() => setModalOpen(false)}
            >
                <Form form={form} layout="vertical">
                    <Form.Item name="name" label="规则名称" rules={[{ required: true, message: "请输入规则名称" }]}>
                        <Input />
                    </Form.Item>
                    <Form.Item name="type" label="规则类型" rules={[{ required: true }]}>
                        <Input />
                    </Form.Item>
                    <Form.Item name="description" label="描述" rules={[{ required: true }]}>
                        <Input.TextArea rows={3} />
                    </Form.Item>
                </Form>
            </Modal>

            <Modal
                title="审计日志"
                open={auditModalOpen}
                onCancel={() => setAuditModalOpen(false)}
                footer={null}
                width={800}
            >
                <Table
                    columns={auditColumns}
                    dataSource={[
                        { id: 1, action: "用户登录", user: "admin@example.com", ip: "192.168.1.100", time: "2026-04-19 10:30" },
                        { id: 2, action: "查看客户数据", user: "agent@example.com", ip: "192.168.1.101", time: "2026-04-19 10:15" },
                        { id: 3, action: "导出报告", user: "admin@example.com", ip: "192.168.1.100", time: "2026-04-19 09:45" },
                        { id: 4, action: "修改AI配置", user: "admin@example.com", ip: "192.168.1.100", time: "2026-04-19 09:00" },
                    ]}
                    rowKey="id"
                    pagination={{ pageSize: 10 }}
                />
            </Modal>
        </div>
    )
}
