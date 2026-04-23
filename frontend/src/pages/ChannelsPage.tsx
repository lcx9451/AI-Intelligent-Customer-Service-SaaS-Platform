import { useState } from "react"
import { Card, Table, Button, Switch, Tag, Space, Modal, Form, Input, Select, message } from "antd"
import { PlusOutlined, EditOutlined, DeleteOutlined, CheckCircleOutlined, StopOutlined } from "@ant-design/icons"
import { useChannels, useCreateChannel, useUpdateChannel, useDeleteChannel } from "@/hooks/useChannels"

const typeLabels: Record<string, string> = {
    website: "网站",
    whatsapp: "WhatsApp",
    facebook: "Facebook",
    email: "邮件",
    app: "App",
    wechat: "微信",
}

const typeColors: Record<string, string> = {
    website: "blue",
    whatsapp: "green",
    facebook: "geekblue",
    email: "orange",
    app: "purple",
    wechat: "green",
}

export default function ChannelsPage() {
    const [modalOpen, setModalOpen] = useState(false)
    const [editingChannel, setEditingChannel] = useState<any | null>(null)
    const [form] = Form.useForm()

    const { data: channelsData, isLoading } = useChannels({ page: 1, limit: 100 })
    const createMutation = useCreateChannel()
    const updateMutation = useUpdateChannel()
    const deleteMutation = useDeleteChannel()

    const channels = channelsData?.data?.items ?? []
    const activeCount = channels.filter((c: any) => c.is_active).length
    const inactiveCount = channels.filter((c: any) => !c.is_active).length

    const handleOpenModal = (channel?: any) => {
        setEditingChannel(channel || null)
        if (channel) {
            form.setFieldsValue({
                name: channel.name,
                type: channel.channel_type,
                webhook_url: channel.config?.webhook_url || "",
            })
        } else {
            form.resetFields()
        }
        setModalOpen(true)
    }

    const handleSave = async () => {
        const values = await form.validateFields()
        const config = values.webhook_url ? { webhook_url: values.webhook_url } : {}

        if (editingChannel) {
            updateMutation.mutate(
                { id: editingChannel.id, config },
                {
                    onSuccess: () => {
                        message.success("渠道已更新")
                        setModalOpen(false)
                    },
                    onError: () => message.error("更新失败"),
                }
            )
        } else {
            createMutation.mutate(
                { name: values.name, channel_type: values.type, config },
                {
                    onSuccess: () => {
                        message.success("渠道已添加")
                        setModalOpen(false)
                    },
                    onError: () => message.error("添加失败"),
                }
            )
        }
    }

    const handleDelete = (id: string) => {
        Modal.confirm({
            title: "确认删除",
            content: "删除后将无法恢复，确定要删除该渠道吗？",
            onOk: () => {
                deleteMutation.mutate(id, {
                    onSuccess: () => message.success("渠道已删除"),
                    onError: () => message.error("删除失败"),
                })
            },
        })
    }

    const handleToggleStatus = (channel: any) => {
        const newStatus = !channel.is_active
        updateMutation.mutate(
            { id: channel.id, config: { is_active: newStatus } },
            {
                onSuccess: () => message.success(`渠道已${newStatus ? "启用" : "禁用"}`),
                onError: () => message.error("操作失败"),
            }
        )
    }

    const columns = [
        {
            title: "渠道名称",
            dataIndex: "name",
            key: "name",
        },
        {
            title: "类型",
            dataIndex: "channel_type",
            key: "channel_type",
            render: (type: string) => (
                <Tag color={typeColors[type] || "default"}>{typeLabels[type] || type}</Tag>
            ),
        },
        {
            title: "状态",
            dataIndex: "is_active",
            key: "is_active",
            render: (active: boolean, record: any) => (
                <Switch
                    checked={active}
                    checkedChildren={<CheckCircleOutlined />}
                    unCheckedChildren={<StopOutlined />}
                    onChange={() => handleToggleStatus(record)}
                    loading={updateMutation.isPending}
                />
            ),
        },
        {
            title: "Webhook / 地址",
            key: "webhook_url",
            render: (record: any) => record.config?.webhook_url || "-",
        },
        {
            title: "创建时间",
            dataIndex: "created_at",
            key: "created_at",
            render: (val: string) => val ? new Date(val).toLocaleDateString() : "-",
        },
        {
            title: "操作",
            key: "actions",
            render: (_: unknown, record: any) => (
                <Space>
                    <Button
                        type="link"
                        size="small"
                        icon={<EditOutlined />}
                        onClick={() => handleOpenModal(record)}
                    >
                        编辑
                    </Button>
                    <Button
                        type="link"
                        size="small"
                        danger
                        icon={<DeleteOutlined />}
                        onClick={() => handleDelete(record.id)}
                        loading={deleteMutation.isPending}
                    >
                        删除
                    </Button>
                </Space>
            ),
        },
    ]

    return (
        <div className="h-full overflow-y-auto bg-slate-50 p-6">
            {/* Header */}
            <div className="flex items-center justify-between mb-6">
                <div>
                    <h1 className="text-xl font-semibold text-gray-900">渠道配置</h1>
                    <p className="text-sm text-gray-500 mt-1">管理客服渠道接入，支持多渠道统一接入</p>
                </div>
                <Button type="primary" icon={<PlusOutlined />} onClick={() => handleOpenModal()}>
                    添加渠道
                </Button>
            </div>

            {/* Summary */}
            <div className="grid grid-cols-4 gap-4 mb-6">
                <Card size="small">
                    <div className="text-sm text-gray-500">总渠道数</div>
                    <div className="text-2xl font-bold text-gray-900 mt-1">{channels.length}</div>
                </Card>
                <Card size="small">
                    <div className="text-sm text-gray-500">已启用</div>
                    <div className="text-2xl font-bold text-green-600 mt-1">{activeCount}</div>
                </Card>
                <Card size="small">
                    <div className="text-sm text-gray-500">已禁用</div>
                    <div className="text-2xl font-bold text-gray-400 mt-1">{inactiveCount}</div>
                </Card>
                <Card size="small">
                    <div className="text-sm text-gray-500">支持的渠道类型</div>
                    <div className="text-2xl font-bold text-blue-600 mt-1">6</div>
                </Card>
            </div>

            {/* Channel table */}
            <Card size="small" title="渠道列表">
                <Table
                    columns={columns}
                    dataSource={channels}
                    rowKey="id"
                    loading={isLoading}
                    pagination={false}
                    locale={{ emptyText: "暂无渠道数据" }}
                />
            </Card>

            {/* Add/Edit Modal */}
            <Modal
                title={editingChannel ? "编辑渠道" : "添加渠道"}
                open={modalOpen}
                onOk={handleSave}
                onCancel={() => setModalOpen(false)}
                confirmLoading={createMutation.isPending || updateMutation.isPending}
            >
                <Form form={form} layout="vertical">
                    <Form.Item name="name" label="渠道名称" rules={[{ required: true, message: "请输入渠道名称" }]}>
                        <Input placeholder="例如：官网在线客服" />
                    </Form.Item>
                    <Form.Item name="type" label="渠道类型" rules={[{ required: true, message: "请选择渠道类型" }]}>
                        <Select>
                            <Select.Option value="website">网站</Select.Option>
                            <Select.Option value="whatsapp">WhatsApp</Select.Option>
                            <Select.Option value="facebook">Facebook</Select.Option>
                            <Select.Option value="email">邮件</Select.Option>
                            <Select.Option value="app">App</Select.Option>
                            <Select.Option value="wechat">微信</Select.Option>
                        </Select>
                    </Form.Item>
                    <Form.Item name="webhook_url" label="Webhook URL / 地址">
                        <Input placeholder="https://example.com/webhook" />
                    </Form.Item>
                </Form>
            </Modal>
        </div>
    )
}
