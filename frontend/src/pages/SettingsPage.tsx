import { useState } from "react"
import { Card, Table, Button, Tag, Space, Modal, Form, Input, Select, Switch, Tabs, message, Spin } from "antd"
import { PlusOutlined, EditOutlined, DeleteOutlined, EyeOutlined } from "@ant-design/icons"
import type { TabsProps } from "antd"
import { usePrompts, useUpdatePrompt, useCreatePrompt } from "@/hooks/useAI"

type Script = {
    id: string
    name: string
    region: string
    language: string
    content: string
    status: "active" | "inactive"
    updated_at: string
}

const MOCK_SCRIPTS: Script[] = [
    { id: "1", name: "物流查询回复", region: "US", language: "en", content: "Your package tracking number is {tracking_id}. Estimated delivery: {delivery_date}.", status: "active", updated_at: "2026-04-18" },
    { id: "2", name: "退换货流程", region: "EU", language: "de", content: "Ihr Rückgaberecht beträgt 30 Tage. Bitte füllen Sie das Rückgabeformular aus.", status: "active", updated_at: "2026-04-17" },
    { id: "3", name: "产品咨询", region: "CN", language: "zh", content: "您好！关于{product_name}的详细参数，我可以为您提供...", status: "active", updated_at: "2026-04-16" },
    { id: "4", name: "投诉处理", region: "US", language: "en", content: "We sincerely apologize for the inconvenience. Let me escalate this to our senior team.", status: "inactive", updated_at: "2026-04-15" },
]

const MOCK_MODELS = [
    { id: "1", name: "GPT-4o (默认)", provider: "OpenAI", model: "gpt-4o", temperature: 0.7, max_tokens: 4096, is_default: true, status: "active" },
    { id: "2", name: "GPT-3.5 Turbo", provider: "OpenAI", model: "gpt-3.5-turbo", temperature: 0.8, max_tokens: 4096, is_default: false, status: "active" },
    { id: "3", name: "Claude 3.5 Sonnet", provider: "Anthropic", model: "claude-3-5-sonnet", temperature: 0.7, max_tokens: 8192, is_default: false, status: "inactive" },
    { id: "4", name: "Gemini Pro", provider: "Google", model: "gemini-pro", temperature: 0.6, max_tokens: 32768, is_default: false, status: "active" },
]

const regionMap: Record<string, { label: string; color: string }> = {
    US: { label: "美国", color: "blue" },
    EU: { label: "欧洲", color: "green" },
    CN: { label: "中国", color: "red" },
    JP: { label: "日本", color: "orange" },
    KR: { label: "韩国", color: "purple" },
    GLOBAL: { label: "全球", color: "default" },
}

const languageMap: Record<string, string> = {
    en: "英语", de: "德语", zh: "中文", ja: "日语", ko: "韩语",
    es: "西班牙语", fr: "法语", pt: "葡萄牙语", ru: "俄语", ar: "阿拉伯语",
}

export default function SettingsPage() {
    const [scripts, setScripts] = useState(MOCK_SCRIPTS)
    const [models, setModels] = useState(MOCK_MODELS)
    const [scriptModalOpen, setScriptModalOpen] = useState(false)
    const [modelModalOpen, setModelModalOpen] = useState(false)
    const [previewScript, setPreviewScript] = useState<Script | null>(null)
    const [previewOpen, setPreviewOpen] = useState(false)
    const [editingScript, setEditingScript] = useState<Script | null>(null)
    const [editingModel, setEditingModel] = useState<typeof MOCK_MODELS[0] | null>(null)
    const [scriptForm] = Form.useForm()
    const [modelForm] = Form.useForm()

    const { data: promptsRes, isLoading: loadingPrompts } = usePrompts()
    const createPrompt = useCreatePrompt()
    const updatePrompt = useUpdatePrompt()

    const handleOpenScriptModal = (script?: Script) => {
        setEditingScript(script || null)
        if (script) {
            scriptForm.setFieldsValue(script)
        } else {
            scriptForm.resetFields()
        }
        setScriptModalOpen(true)
    }

    const handleSaveScript = async () => {
        const values = await scriptForm.validateFields()
        if (editingScript) {
            updatePrompt.mutate(
                { id: editingScript.id, data: values },
                {
                    onSuccess: () => {
                        setScripts((prev) => prev.map((s) => (s.id === editingScript.id ? { ...s, ...values, updated_at: new Date().toISOString().split("T")[0] } : s)))
                        message.success("话术模板已更新")
                    },
                }
            )
        } else {
            createPrompt.mutate(
                { ...values, type: "script" },
                {
                    onSuccess: () => {
                        const newScript: Script = {
                            id: String(Date.now()),
                            ...values,
                            status: "inactive",
                            updated_at: new Date().toISOString().split("T")[0],
                        }
                        setScripts((prev) => [...prev, newScript])
                        message.success("话术模板已添加")
                    },
                }
            )
        }
        setScriptModalOpen(false)
    }

    const handleDeleteScript = (id: string) => {
        Modal.confirm({
            title: "确认删除",
            content: "删除后无法恢复，确定要删除该话术模板吗？",
            onOk: () => {
                setScripts((prev) => prev.filter((s) => s.id !== id))
                message.success("话术模板已删除")
            },
        })
    }

    const handleToggleScript = (id: string) => {
        setScripts((prev) =>
            prev.map((s) => (s.id === id ? { ...s, status: s.status === "active" ? "inactive" : "active" } : s))
        )
    }

    const scriptColumns = [
        { title: "模板名称", dataIndex: "name", key: "name", width: 150 },
        {
            title: "区域", dataIndex: "region", key: "region", width: 80,
            render: (region: string) => <Tag color={regionMap[region]?.color}>{regionMap[region]?.label || region}</Tag>,
        },
        {
            title: "语言", dataIndex: "language", key: "language", width: 80,
            render: (lang: string) => languageMap[lang] || lang,
        },
        { title: "内容预览", dataIndex: "content", key: "content", ellipsis: true, render: (c: string) => c.slice(0, 60) + "..." },
        {
            title: "状态", dataIndex: "status", key: "status", width: 80,
            render: (status: string, record: Script) => (
                <Switch size="small" checked={status === "active"} onChange={() => handleToggleScript(record.id)} />
            ),
        },
        { title: "更新时间", dataIndex: "updated_at", key: "updated_at", width: 120 },
        {
            title: "操作", key: "actions", width: 200,
            render: (_: unknown, record: Script) => (
                <Space>
                    <Button type="link" size="small" icon={<EyeOutlined />} onClick={() => { setPreviewScript(record); setPreviewOpen(true) }}>预览</Button>
                    <Button type="link" size="small" icon={<EditOutlined />} onClick={() => handleOpenScriptModal(record)}>编辑</Button>
                    <Button type="link" size="small" danger icon={<DeleteOutlined />} onClick={() => handleDeleteScript(record.id)}>删除</Button>
                </Space>
            ),
        },
    ]

    const handleOpenModelModal = (model?: typeof MOCK_MODELS[0]) => {
        setEditingModel(model || null)
        if (model) {
            modelForm.setFieldsValue(model)
        } else {
            modelForm.resetFields()
        }
        setModelModalOpen(true)
    }

    const handleSaveModel = async () => {
        const values = await modelForm.validateFields()
        if (editingModel) {
            setModels((prev) => prev.map((m) => (m.id === editingModel.id ? { ...m, ...values } : m)))
            message.success("模型配置已更新")
        } else {
            const newModel = {
                id: String(Date.now()),
                ...values,
                is_default: false,
                status: "inactive",
            }
            setModels((prev) => [...prev, newModel])
            message.success("模型配置已添加")
        }
        setModelModalOpen(false)
    }

    const handleSetDefaultModel = (id: string) => {
        setModels((prev) => prev.map((m) => ({ ...m, is_default: m.id === id ? true : false })))
        message.success("默认模型已切换")
    }

    const handleDeleteModel = (id: string) => {
        const model = models.find((m) => m.id === id)
        if (model?.is_default) {
            message.warning("不能删除默认模型")
            return
        }
        Modal.confirm({
            title: "确认删除",
            content: "确定要删除该模型配置吗？",
            onOk: () => {
                setModels((prev) => prev.filter((m) => m.id !== id))
                message.success("模型配置已删除")
            },
        })
    }

    const modelColumns = [
        { title: "配置名称", dataIndex: "name", key: "name" },
        { title: "提供商", dataIndex: "provider", key: "provider", width: 120 },
        { title: "模型", dataIndex: "model", key: "model", width: 180 },
        { title: "Temperature", dataIndex: "temperature", key: "temperature", width: 120 },
        { title: "Max Tokens", dataIndex: "max_tokens", key: "max_tokens", width: 120 },
        {
            title: "默认", key: "is_default", width: 80,
            render: (_: unknown, record: typeof MOCK_MODELS[0]) =>
                record.is_default ? <Tag color="blue">默认</Tag> : (
                    <Button type="link" size="small" onClick={() => handleSetDefaultModel(record.id)}>设为默认</Button>
                ),
        },
        {
            title: "状态", dataIndex: "status", key: "status", width: 80,
            render: (status: string) => <Tag color={status === "active" ? "green" : "default"}>{status === "active" ? "启用" : "禁用"}</Tag>,
        },
        {
            title: "操作", key: "actions", width: 140,
            render: (_: unknown, record: typeof MOCK_MODELS[0]) => (
                <Space>
                    <Button type="link" size="small" icon={<EditOutlined />} onClick={() => handleOpenModelModal(record)}>编辑</Button>
                    <Button type="link" size="small" danger icon={<DeleteOutlined />} onClick={() => handleDeleteModel(record.id)}>删除</Button>
                </Space>
            ),
        },
    ]

    const tabsItems: TabsProps["items"] = [
        {
            key: "scripts",
            label: "话术模板",
            children: (
                <Card
                    title="话术模板管理"
                    extra={<Button type="primary" icon={<PlusOutlined />} onClick={() => handleOpenScriptModal()}>添加话术</Button>}
                >
                    {loadingPrompts && <div className="flex justify-center py-4"><Spin /></div>}
                    <Table columns={scriptColumns} dataSource={scripts} rowKey="id" pagination={false} scroll={{ x: 900 }} />
                </Card>
            ),
        },
        {
            key: "models",
            label: "模型配置",
            children: (
                <Card
                    title="AI模型配置"
                    extra={<Button type="primary" icon={<PlusOutlined />} onClick={() => handleOpenModelModal()}>添加模型</Button>}
                >
                    <Table columns={modelColumns} dataSource={models} rowKey="id" pagination={false} scroll={{ x: 900 }} />
                </Card>
            ),
        },
    ]

    return (
        <div className="h-full overflow-y-auto bg-slate-50 p-6">
            <div className="mb-6">
                <h1 className="text-xl font-semibold text-gray-900">AI 配置</h1>
                <p className="text-sm text-gray-500 mt-1">管理话术模板和AI模型配置</p>
            </div>

            <Tabs defaultActiveKey="scripts" items={tabsItems} />

            <Modal title={editingScript ? "编辑话术模板" : "添加话术模板"} open={scriptModalOpen} onOk={handleSaveScript} onCancel={() => setScriptModalOpen(false)} width={600}>
                <Form form={scriptForm} layout="vertical">
                    <Form.Item name="name" label="模板名称" rules={[{ required: true, message: "请输入模板名称" }]}>
                        <Input placeholder="例如：物流查询回复" />
                    </Form.Item>
                    <Form.Item name="region" label="适用区域" rules={[{ required: true, message: "请选择区域" }]}>
                        <Select>
                            <Select.Option value="US">美国</Select.Option>
                            <Select.Option value="EU">欧洲</Select.Option>
                            <Select.Option value="CN">中国</Select.Option>
                            <Select.Option value="JP">日本</Select.Option>
                            <Select.Option value="KR">韩国</Select.Option>
                            <Select.Option value="GLOBAL">全球</Select.Option>
                        </Select>
                    </Form.Item>
                    <Form.Item name="language" label="语言" rules={[{ required: true, message: "请选择语言" }]}>
                        <Select>
                            <Select.Option value="en">英语</Select.Option>
                            <Select.Option value="de">德语</Select.Option>
                            <Select.Option value="zh">中文</Select.Option>
                            <Select.Option value="ja">日语</Select.Option>
                            <Select.Option value="ko">韩语</Select.Option>
                            <Select.Option value="es">西班牙语</Select.Option>
                            <Select.Option value="fr">法语</Select.Option>
                            <Select.Option value="pt">葡萄牙语</Select.Option>
                            <Select.Option value="ru">俄语</Select.Option>
                            <Select.Option value="ar">阿拉伯语</Select.Option>
                        </Select>
                    </Form.Item>
                    <Form.Item name="content" label="话术内容" rules={[{ required: true, message: "请输入话术内容" }]}>
                        <Input.TextArea rows={6} placeholder="支持变量占位符，如 {product_name}, {tracking_id}" />
                    </Form.Item>
                </Form>
            </Modal>

            <Modal title="话术预览" open={previewOpen} onCancel={() => setPreviewOpen(false)} footer={null}>
                {previewScript && (
                    <div className="space-y-3">
                        <div>
                            <span className="text-sm text-gray-500">区域：</span>
                            <Tag color={regionMap[previewScript.region]?.color}>{regionMap[previewScript.region]?.label}</Tag>
                            <span className="text-sm text-gray-500 ml-3">语言：</span>
                            <Tag>{languageMap[previewScript.language]}</Tag>
                        </div>
                        <div className="bg-gray-50 p-4 rounded-lg whitespace-pre-wrap text-sm">{previewScript.content}</div>
                        <p className="text-xs text-gray-400">更新时间：{previewScript.updated_at}</p>
                    </div>
                )}
            </Modal>

            <Modal title={editingModel ? "编辑模型配置" : "添加模型配置"} open={modelModalOpen} onOk={handleSaveModel} onCancel={() => setModelModalOpen(false)}>
                <Form form={modelForm} layout="vertical">
                    <Form.Item name="name" label="配置名称" rules={[{ required: true, message: "请输入配置名称" }]}>
                        <Input placeholder="例如：GPT-4o" />
                    </Form.Item>
                    <Form.Item name="provider" label="提供商" rules={[{ required: true, message: "请选择提供商" }]}>
                        <Select>
                            <Select.Option value="OpenAI">OpenAI</Select.Option>
                            <Select.Option value="Anthropic">Anthropic</Select.Option>
                            <Select.Option value="Google">Google</Select.Option>
                            <Select.Option value="Azure">Azure</Select.Option>
                            <Select.Option value="AWS">AWS Bedrock</Select.Option>
                        </Select>
                    </Form.Item>
                    <Form.Item name="model" label="模型名称" rules={[{ required: true, message: "请输入模型名称" }]}>
                        <Input placeholder="例如：gpt-4o" />
                    </Form.Item>
                    <Form.Item name="temperature" label="Temperature" rules={[{ required: true, message: "请输入Temperature" }]}>
                        <Input type="number" min={0} max={2} step={0.1} />
                    </Form.Item>
                    <Form.Item name="max_tokens" label="Max Tokens" rules={[{ required: true, message: "请输入Max Tokens" }]}>
                        <Input type="number" min={1} max={128000} />
                    </Form.Item>
                </Form>
            </Modal>
        </div>
    )
}
