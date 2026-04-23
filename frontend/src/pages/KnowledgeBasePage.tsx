import { useState } from "react"
import { Card, Input, Button, Table, Tag, Space, Modal, Form, Select, message, Tooltip, Badge } from "antd"
import {
    SearchOutlined,
    PlusOutlined,
    BookOutlined,
    EyeOutlined,
    DeleteOutlined,
    EditOutlined,
    RocketOutlined,
} from "@ant-design/icons"

const { TextArea } = Input

interface KnowledgeDoc {
    id: string
    title: string
    content: string
    category: string
    tags: string[]
    language: string
    status: string
    priority: number
    view_count: number
    helpful_count: number
    created_at: string
}

export default function KnowledgeBasePage() {
    const [searchQuery, setSearchQuery] = useState("")
    const [isModalOpen, setIsModalOpen] = useState(false)
    const [editingDoc, setEditingDoc] = useState<KnowledgeDoc | null>(null)
    const [form] = Form.useForm()

    const mockDocs: KnowledgeDoc[] = [
        {
            id: "1",
            title: "如何重置密码",
            content: '点击登录页面上的"忘记密码"链接，输入您的邮箱地址，系统将发送重置邮件...',
            category: "账户管理",
            tags: ["密码", "登录", "安全"],
            language: "zh",
            status: "active",
            priority: 5,
            view_count: 1234,
            helpful_count: 89,
            created_at: "2024-01-15T10:00:00Z",
        },
        {
            id: "2",
            title: "计费与支付方式",
            content: "我们支持信用卡、支付宝和银行转账等多种支付方式订阅我们的服务...",
            category: "财务",
            tags: ["支付", "计费", "订阅"],
            language: "zh",
            status: "active",
            priority: 4,
            view_count: 856,
            helpful_count: 67,
            created_at: "2024-01-20T14:30:00Z",
        },
        {
            id: "3",
            title: "API集成指南",
            content: "我们的REST API允许您将我们的服务集成到您自己的应用程序中...",
            category: "技术文档",
            tags: ["API", "集成", "开发者"],
            language: "zh",
            status: "active",
            priority: 3,
            view_count: 2156,
            helpful_count: 145,
            created_at: "2024-02-01T09:00:00Z",
        },
    ]

    const columns = [
        {
            title: "标题",
            dataIndex: "title",
            key: "title",
            render: (text: string, record: KnowledgeDoc) => (
                <div>
                    <span className="font-medium text-gray-900">{text}</span>
                    <div className="text-xs text-gray-400 mt-1">
                        {record.tags.map(tag => (
                            <Tag key={tag} className="mr-1 mb-1">{tag}</Tag>
                        ))}
                    </div>
                </div>
            ),
        },
        {
            title: "分类",
            dataIndex: "category",
            key: "category",
            width: 120,
            render: (cat: string) => <Tag color="blue">{cat}</Tag>,
        },
        {
            title: "状态",
            dataIndex: "status",
            key: "status",
            width: 100,
            render: (status: string) => {
                const statusMap: Record<string, { text: string; color: string }> = {
                    draft: { text: "草稿", color: "default" },
                    active: { text: "已发布", color: "success" },
                    archived: { text: "已归档", color: "warning" },
                }
                const s = statusMap[status] || { text: status, color: "default" }
                return <Badge color={s.color} text={s.text} />
            },
        },
        {
            title: "语言",
            dataIndex: "language",
            key: "language",
            width: 100,
            render: (lang: string) => <Tag>{lang.toUpperCase()}</Tag>,
        },
        {
            title: "浏览量",
            dataIndex: "view_count",
            key: "view_count",
            width: 100,
            sorter: (a: KnowledgeDoc, b: KnowledgeDoc) => a.view_count - b.view_count,
        },
        {
            title: "操作",
            key: "actions",
            width: 150,
            render: (_: any, record: KnowledgeDoc) => (
                <Space>
                    <Tooltip title="查看">
                        <Button type="text" icon={<EyeOutlined />} />
                    </Tooltip>
                    <Tooltip title="编辑">
                        <Button
                            type="text"
                            icon={<EditOutlined />}
                            onClick={() => {
                                setEditingDoc(record)
                                form.setFieldsValue(record)
                                setIsModalOpen(true)
                            }}
                        />
                    </Tooltip>
                    <Tooltip title="删除">
                        <Button type="text" danger icon={<DeleteOutlined />} />
                    </Tooltip>
                </Space>
            ),
        },
    ]

    const handleCreate = () => {
        setEditingDoc(null)
        form.resetFields()
        setIsModalOpen(true)
    }

    const handleSave = async () => {
        try {
            const values = await form.validateFields()
            message.success(editingDoc ? "文档更新成功！" : "文档创建成功！")
            setIsModalOpen(false)
        } catch (err) {
            // Validation error
        }
    }

    const handleSearch = () => {
        message.info(`正在搜索: ${searchQuery}`)
    }

    return (
        <div className="space-y-6">
            <div className="flex justify-between items-center">
                <div>
                    <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
                        <BookOutlined className="text-blue-600" />
                        知识库管理
                    </h1>
                    <p className="text-gray-500 mt-1">管理AI辅助回复的知识文档（RAG）</p>
                </div>
                <Button
                    type="primary"
                    icon={<PlusOutlined />}
                    onClick={handleCreate}
                    className="bg-gradient-to-r from-blue-600 to-indigo-600 border-none shadow-lg shadow-blue-500/30"
                >
                    新建文档
                </Button>
            </div>

            <Card className="rounded-2xl shadow-sm border-gray-100">
                <div className="flex gap-3">
                    <Input
                        placeholder="搜索知识文章..."
                        prefix={<SearchOutlined />}
                        value={searchQuery}
                        onChange={(e) => setSearchQuery(e.target.value)}
                        onPressEnter={handleSearch}
                        className="flex-1"
                        allowClear
                    />
                    <Button onClick={handleSearch} type="primary" className="bg-blue-600">
                        搜索
                    </Button>
                    <Button icon={<RocketOutlined />} className="border-purple-200 text-purple-600">
                        AI RAG 查询
                    </Button>
                </div>
            </Card>

            <Card className="rounded-2xl shadow-sm border-gray-100">
                <Table
                    columns={columns}
                    dataSource={mockDocs}
                    rowKey="id"
                    pagination={{
                        pageSize: 10,
                        showSizeChanger: true,
                        showQuickJumper: true,
                        showTotal: (total) => `共 ${total} 篇文章`,
                    }}
                    className="knowledge-table"
                />
            </Card>

            <Modal
                title={editingDoc ? "编辑文档" : "新建文档"}
                open={isModalOpen}
                onOk={handleSave}
                onCancel={() => setIsModalOpen(false)}
                width={700}
                okText="保存"
                cancelText="取消"
            >
                <Form form={form} layout="vertical" className="mt-4">
                    <Form.Item
                        name="title"
                        label="标题"
                        rules={[{ required: true, message: "请输入标题" }]}
                    >
                        <Input placeholder="请输入文章标题" />
                    </Form.Item>
                    <Form.Item
                        name="category"
                        label="分类"
                        rules={[{ required: true, message: "请选择分类" }]}
                    >
                        <Select placeholder="请选择分类">
                            <Select.Option value="账户管理">账户管理</Select.Option>
                            <Select.Option value="财务">财务</Select.Option>
                            <Select.Option value="技术文档">技术文档</Select.Option>
                            <Select.Option value="常见问题">常见问题</Select.Option>
                        </Select>
                    </Form.Item>
                    <Form.Item
                        name="tags"
                        label="标签"
                    >
                        <Select mode="tags" placeholder="输入标签" />
                    </Form.Item>
                    <Form.Item
                        name="language"
                        label="语言"
                    >
                        <Select defaultValue="zh">
                            <Select.Option value="zh">中文</Select.Option>
                            <Select.Option value="en">English</Select.Option>
                            <Select.Option value="es">Español</Select.Option>
                            <Select.Option value="fr">Français</Select.Option>
                        </Select>
                    </Form.Item>
                    <Form.Item
                        name="content"
                        label="内容"
                        rules={[{ required: true, message: "请输入内容" }]}
                    >
                        <TextArea rows={8} placeholder="请输入文章内容..." />
                    </Form.Item>
                </Form>
            </Modal>
        </div>
    )
}
