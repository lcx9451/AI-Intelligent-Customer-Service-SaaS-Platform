import { useState } from "react"
import { Card, Table, Button, Tag, Switch, Space, Modal, Form, Input, Select, message, Spin } from "antd"
import { PlusOutlined, EditOutlined, DeleteOutlined } from "@ant-design/icons"
import { useMarketingStrategies, useCreateMarketingStrategy, useUpdateMarketingStrategy, useDeleteMarketingStrategy } from "@/hooks/useMarketing"
import type { MarketingStrategy } from "@/types/api"

const typeLabels: Record<string, string> = {
    cross_sell: "交叉销售",
    up_sell: "升级销售",
    retention: "客户留存",
    feedback: "反馈收集",
}

const typeColors: Record<string, string> = {
    cross_sell: "blue",
    up_sell: "green",
    retention: "orange",
    feedback: "purple",
}

export default function MarketingSettingsPage() {
    const [modalOpen, setModalOpen] = useState(false)
    const [editingId, setEditingId] = useState<string | null>(null)
    const [form] = Form.useForm()

    const { data: strategiesRes, isLoading } = useMarketingStrategies({ page: 1, limit: 100 })
    const createMutation = useCreateMarketingStrategy()
    const updateMutation = useUpdateMarketingStrategy()
    const deleteMutation = useDeleteMarketingStrategy()

    const strategies = strategiesRes?.data?.items ?? []

    const handleOpenModal = (strategy?: any) => {
        setEditingId(strategy?.id ?? null)
        if (strategy) form.setFieldsValue(strategy)
        else form.resetFields()
        setModalOpen(true)
    }

    const handleSave = async () => {
        const values = await form.validateFields()
        if (editingId) {
            updateMutation.mutate(
                { id: editingId, data: values as Partial<MarketingStrategy> },
                { onSuccess: () => { setModalOpen(false); message.success("策略已更新") } }
            )
        } else {
            createMutation.mutate(
                values as Omit<MarketingStrategy, "id" | "created_at" | "updated_at">,
                { onSuccess: () => { setModalOpen(false); message.success("策略已添加") } }
            )
        }
    }

    const handleDelete = (id: string) => {
        Modal.confirm({
            title: "确认删除",
            content: "删除后无法恢复",
            onOk: () => deleteMutation.mutate(id, { onSuccess: () => message.success("已删除") }),
        })
    }

    const handleToggle = (id: string, currentStatus: string) => {
        updateMutation.mutate(
            { id, data: { status: currentStatus === "active" ? "inactive" : "active" } as Partial<MarketingStrategy> },
            { onSuccess: () => message.success("状态已更新") }
        )
    }

    const columns = [
        { title: "策略名称", dataIndex: "name", key: "name", width: 160 },
        {
            title: "类型",
            dataIndex: "strategy_type",
            key: "strategy_type",
            width: 100,
            render: (t: string) => <Tag color={typeColors[t]}>{typeLabels[t] || t}</Tag>,
        },
        { title: "触发条件", dataIndex: "trigger_condition", key: "trigger_condition", ellipsis: true, width: 180 },
        { title: "内容", dataIndex: "content", key: "content", ellipsis: true },
        {
            title: "状态",
            dataIndex: "status",
            key: "status",
            width: 80,
            render: (s: string, r: any) => <Switch size="small" checked={s === "active"} onChange={() => handleToggle(r.id, s)} />,
        },
        { title: "更新时间", dataIndex: "updated_at", key: "updated_at", width: 120, render: (d: string) => new Date(d).toLocaleDateString() },
        {
            title: "操作",
            key: "actions",
            width: 140,
            render: (_: unknown, r: any) => (
                <Space>
                    <Button type="link" size="small" icon={<EditOutlined />} onClick={() => handleOpenModal(r)}>编辑</Button>
                    <Button type="link" size="small" danger icon={<DeleteOutlined />} onClick={() => handleDelete(r.id)}>删除</Button>
                </Space>
            ),
        },
    ]

    return (
        <div className="h-full overflow-y-auto bg-slate-50 p-6">
            <div className="flex items-center justify-between mb-6">
                <div>
                    <h1 className="text-xl font-semibold text-gray-900">营销策略</h1>
                    <p className="text-sm text-gray-500 mt-1">管理主动营销策略，交叉销售、升级销售、客户留存等</p>
                </div>
                <Button type="primary" icon={<PlusOutlined />} onClick={() => handleOpenModal()}>添加策略</Button>
            </div>

            <div className="grid grid-cols-4 gap-4 mb-6">
                <Card size="small">
                    <div className="text-sm text-gray-500">总策略数</div>
                    <div className="text-2xl font-bold">{isLoading ? "--" : strategies.length}</div>
                </Card>
                <Card size="small">
                    <div className="text-sm text-gray-500">已启用</div>
                    <div className="text-2xl font-bold text-green-600">{isLoading ? "--" : strategies.filter((s: any) => s.status === "active").length}</div>
                </Card>
                <Card size="small">
                    <div className="text-sm text-gray-500">交叉销售</div>
                    <div className="text-2xl font-bold text-blue-600">{isLoading ? "--" : strategies.filter((s: any) => s.strategy_type === "cross_sell").length}</div>
                </Card>
                <Card size="small">
                    <div className="text-sm text-gray-500">升级销售</div>
                    <div className="text-2xl font-bold text-purple-600">{isLoading ? "--" : strategies.filter((s: any) => s.strategy_type === "up_sell").length}</div>
                </Card>
            </div>

            <Card title="策略列表">
                {isLoading ? <div className="flex justify-center py-8"><Spin /></div> : (
                    <Table columns={columns} dataSource={strategies} rowKey="id" pagination={false} scroll={{ x: 900 }} />
                )}
            </Card>

            <Modal title={editingId ? "编辑策略" : "添加策略"} open={modalOpen} onOk={handleSave} onCancel={() => setModalOpen(false)}>
                <Form form={form} layout="vertical">
                    <Form.Item name="name" label="策略名称" rules={[{ required: true }]}>
                        <Input />
                    </Form.Item>
                    <Form.Item name="strategy_type" label="策略类型" rules={[{ required: true }]}>
                        <Select>
                            {Object.entries(typeLabels).map(([k, v]) => <Select.Option key={k} value={k}>{v}</Select.Option>)}
                        </Select>
                    </Form.Item>
                    <Form.Item name="trigger_condition" label="触发条件" rules={[{ required: true }]}>
                        <Input placeholder="例如：客户咨询产品后" />
                    </Form.Item>
                    <Form.Item name="content" label="策略内容" rules={[{ required: true }]}>
                        <Input.TextArea rows={4} placeholder="输入营销话术内容..." />
                    </Form.Item>
                </Form>
            </Modal>
        </div>
    )
}
