import { useState } from "react"
import { Card, Table, Tag, Input, Button, Space, Modal, Form, Select, message, Tabs, Badge, Progress, Descriptions, Timeline } from "antd"
import {
    UserOutlined,
    SearchOutlined,
    PlusOutlined,
    TagOutlined,
    LineChartOutlined,
    FieldTimeOutlined,
} from "@ant-design/icons"

const { TextArea } = Input

interface CustomerProfile {
    id: string
    customer_id: string
    name: string
    email: string
    rfm_segment: string
    rfm_score: number
    total_sessions: number
    total_tickets: number
    avg_satisfaction: number
    lifetime_value: number
    preferred_language: string
    last_interaction_at: string
    tags: string[]
}

export default function CustomerProfilePage() {
    const [searchQuery, setSearchQuery] = useState("")
    const [selectedCustomer, setSelectedCustomer] = useState<CustomerProfile | null>(null)
    const [isDetailModalOpen, setIsDetailModalOpen] = useState(false)
    const [isTagModalOpen, setIsTagModalOpen] = useState(false)
    const [form] = Form.useForm()

    const mockCustomers: CustomerProfile[] = [
        {
            id: "1",
            customer_id: "c001",
            name: "张三",
            email: "zhangsan@example.com",
            rfm_segment: "champions",
            rfm_score: 555,
            total_sessions: 45,
            total_tickets: 3,
            avg_satisfaction: 4.8,
            lifetime_value: 1250,
            preferred_language: "zh",
            last_interaction_at: "2024-03-15 10:30",
            tags: ["VIP", "早期用户"],
        },
        {
            id: "2",
            customer_id: "c002",
            name: "李四",
            email: "lisi@example.com",
            rfm_segment: "loyal",
            rfm_score: 443,
            total_sessions: 28,
            total_tickets: 5,
            avg_satisfaction: 4.5,
            lifetime_value: 890,
            preferred_language: "zh",
            last_interaction_at: "2024-03-14 15:20",
            tags: ["高频用户"],
        },
        {
            id: "3",
            customer_id: "c003",
            name: "王五",
            email: "wangwu@example.com",
            rfm_segment: "at_risk",
            rfm_score: 232,
            total_sessions: 12,
            total_tickets: 8,
            avg_satisfaction: 3.2,
            lifetime_value: 450,
            preferred_language: "zh",
            last_interaction_at: "2024-03-10 08:45",
            tags: ["需关注"],
        },
        {
            id: "4",
            customer_id: "c004",
            name: "赵六",
            email: "zhaoliu@example.com",
            rfm_segment: "new_customers",
            rfm_score: 512,
            total_sessions: 2,
            total_tickets: 1,
            avg_satisfaction: 4.9,
            lifetime_value: 120,
            preferred_language: "zh",
            last_interaction_at: "2024-03-15 12:00",
            tags: ["新客户"],
        },
    ]

    const segmentMap: Record<string, { text: string; color: string }> = {
        champions: { text: "明星客户", color: "gold" },
        loyal: { text: "忠实客户", color: "blue" },
        at_risk: { text: "流失风险", color: "orange" },
        lost: { text: "已流失", color: "red" },
        new_customers: { text: "新客户", color: "green" },
        big_spenders: { text: "高消费", color: "purple" },
        regular: { text: "普通客户", color: "default" },
    }

    const columns = [
        {
            title: "客户",
            dataIndex: "name",
            key: "name",
            render: (name: string, record: CustomerProfile) => (
                <div>
                    <div className="font-medium text-gray-900 flex items-center gap-2">
                        <UserOutlined />
                        {name}
                    </div>
                    <div className="text-xs text-gray-500 mt-1">{record.email}</div>
                </div>
            ),
        },
        {
            title: "客户分层",
            dataIndex: "rfm_segment",
            key: "rfm_segment",
            width: 130,
            render: (segment: string) => {
                const s = segmentMap[segment] || { text: segment, color: "default" }
                return <Tag color={s.color}>{s.text}</Tag>
            },
        },
        {
            title: "会话数",
            dataIndex: "total_sessions",
            key: "total_sessions",
            width: 100,
            sorter: (a: CustomerProfile, b: CustomerProfile) => a.total_sessions - b.total_sessions,
        },
        {
            title: "满意度",
            dataIndex: "avg_satisfaction",
            key: "avg_satisfaction",
            width: 120,
            render: (score: number) => (
                <div className="flex items-center gap-1">
                    <span className="font-medium">{score.toFixed(1)}</span>
                    <span className="text-xs text-gray-400">/5</span>
                </div>
            ),
        },
        {
            title: "客户价值",
            dataIndex: "lifetime_value",
            key: "lifetime_value",
            width: 120,
            render: (value: number) => `¥${value.toLocaleString()}`,
        },
        {
            title: "标签",
            dataIndex: "tags",
            key: "tags",
            width: 200,
            render: (tags: string[]) => (
                <Space wrap>
                    {tags.map(tag => (
                        <Tag key={tag} icon={<TagOutlined />}>{tag}</Tag>
                    ))}
                </Space>
            ),
        },
        {
            title: "操作",
            key: "actions",
            width: 150,
            render: (_: any, record: CustomerProfile) => (
                <Space>
                    <Button
                        type="link"
                        size="small"
                        onClick={() => {
                            setSelectedCustomer(record)
                            setIsDetailModalOpen(true)
                        }}
                    >
                        查看详情
                    </Button>
                    <Button
                        type="link"
                        size="small"
                        onClick={() => {
                            setSelectedCustomer(record)
                            setIsTagModalOpen(true)
                        }}
                    >
                        管理标签
                    </Button>
                </Space>
            ),
        },
    ]

    const handleSearch = () => {
        message.info(`正在搜索: ${searchQuery}`)
    }

    const mockBehaviorTimeline = [
        { time: "2024-03-15 10:30", event: "开始对话", type: "session_start" },
        { time: "2024-03-15 10:35", event: "咨询账单问题", type: "question" },
        { time: "2024-03-15 10:40", event: "浏览定价页面", type: "page_view" },
        { time: "2024-03-14 15:20", event: "提交工单 #1234", type: "ticket" },
        { time: "2024-03-14 15:25", event: "评价回复 5星", type: "feedback" },
    ]

    const mockTags = ["VIP", "早期用户", "高价值", "技术达人"]

    return (
        <div className="space-y-6">
            <div className="flex justify-between items-center">
                <div>
                    <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
                        <UserOutlined className="text-blue-600" />
                        客户画像
                    </h1>
                    <p className="text-gray-500 mt-1">RFM客户分层、行为追踪和标签管理</p>
                </div>
            </div>

            <div className="grid grid-cols-4 gap-4">
                <Card className="rounded-2xl shadow-sm border-gray-100">
                    <div className="text-sm text-gray-500">客户总数</div>
                    <div className="text-3xl font-bold text-blue-600 mt-2">2,847</div>
                </Card>
                <Card className="rounded-2xl shadow-sm border-gray-100">
                    <div className="text-sm text-gray-500">明星客户</div>
                    <div className="text-3xl font-bold text-yellow-600 mt-2">342</div>
                </Card>
                <Card className="rounded-2xl shadow-sm border-gray-100">
                    <div className="text-sm text-gray-500">流失风险</div>
                    <div className="text-3xl font-bold text-orange-600 mt-2">156</div>
                </Card>
                <Card className="rounded-2xl shadow-sm border-gray-100">
                    <div className="text-sm text-gray-500">平均满意度</div>
                    <div className="text-3xl font-bold text-green-600 mt-2">4.6</div>
                </Card>
            </div>

            <Card className="rounded-2xl shadow-sm border-gray-100">
                <div className="flex gap-3">
                    <Input
                        placeholder="按姓名、邮箱或标签搜索客户..."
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
                </div>
            </Card>

            <Card className="rounded-2xl shadow-sm border-gray-100">
                <Table
                    columns={columns}
                    dataSource={mockCustomers}
                    rowKey="id"
                    pagination={{
                        pageSize: 10,
                        showSizeChanger: true,
                        showTotal: (total) => `共 ${total} 位客户`,
                    }}
                />
            </Card>

            <Modal
                title={`客户详情: ${selectedCustomer?.name}`}
                open={isDetailModalOpen}
                onCancel={() => setIsDetailModalOpen(false)}
                footer={null}
                width={800}
            >
                <Tabs
                    defaultActiveKey="overview"
                    items={[
                        {
                            key: "overview",
                            label: "基本信息",
                            children: selectedCustomer && (
                                <div className="space-y-6 mt-4">
                                    <Descriptions column={2} bordered>
                                        <Descriptions.Item label="姓名">{selectedCustomer.name}</Descriptions.Item>
                                        <Descriptions.Item label="邮箱">{selectedCustomer.email}</Descriptions.Item>
                                        <Descriptions.Item label="客户分层">
                                            <Tag color={segmentMap[selectedCustomer.rfm_segment]?.color || "default"}>
                                                {segmentMap[selectedCustomer.rfm_segment]?.text || selectedCustomer.rfm_segment}
                                            </Tag>
                                        </Descriptions.Item>
                                        <Descriptions.Item label="RFM评分">{selectedCustomer.rfm_score}</Descriptions.Item>
                                        <Descriptions.Item label="总会话数">{selectedCustomer.total_sessions}</Descriptions.Item>
                                        <Descriptions.Item label="总工单数">{selectedCustomer.total_tickets}</Descriptions.Item>
                                        <Descriptions.Item label="平均满意度">{selectedCustomer.avg_satisfaction.toFixed(1)}/5</Descriptions.Item>
                                        <Descriptions.Item label="客户价值">¥{selectedCustomer.lifetime_value.toLocaleString()}</Descriptions.Item>
                                        <Descriptions.Item label="偏好语言">{selectedCustomer.preferred_language.toUpperCase()}</Descriptions.Item>
                                        <Descriptions.Item label="最近互动">{selectedCustomer.last_interaction_at}</Descriptions.Item>
                                    </Descriptions>

                                    <div className="mt-6">
                                        <h3 className="font-semibold mb-3">RFM评分</h3>
                                        <Space direction="vertical" className="w-full">
                                            <div className="flex items-center gap-4">
                                                <span className="text-sm w-20">近度 (R)</span>
                                                <Progress percent={100} status="active" strokeColor="#3b82f6" className="flex-1" />
                                                <span className="text-sm font-medium">5/5</span>
                                            </div>
                                            <div className="flex items-center gap-4">
                                                <span className="text-sm w-20">频率 (F)</span>
                                                <Progress percent={80} status="active" strokeColor="#10b981" className="flex-1" />
                                                <span className="text-sm font-medium">4/5</span>
                                            </div>
                                            <div className="flex items-center gap-4">
                                                <span className="text-sm w-20">金额 (M)</span>
                                                <Progress percent={100} status="active" strokeColor="#f59e0b" className="flex-1" />
                                                <span className="text-sm font-medium">5/5</span>
                                            </div>
                                        </Space>
                                    </div>
                                </div>
                            ),
                        },
                        {
                            key: "behavior",
                            label: <span><FieldTimeOutlined /> 行为轨迹</span>,
                            children: (
                                <Timeline className="mt-4">
                                    {mockBehaviorTimeline.map((item, idx) => (
                                        <Timeline.Item key={idx}>
                                            <div className="text-sm font-medium">{item.event}</div>
                                            <div className="text-xs text-gray-400">{item.time}</div>
                                        </Timeline.Item>
                                    ))}
                                </Timeline>
                            ),
                        },
                        {
                            key: "tags",
                            label: <span><TagOutlined /> 标签</span>,
                            children: (
                                <div className="mt-4">
                                    <Space wrap>
                                        {mockTags.map(tag => (
                                            <Tag key={tag} color="blue" className="text-sm px-3 py-1">{tag}</Tag>
                                        ))}
                                        <Button size="small" icon={<PlusOutlined />}>添加标签</Button>
                                    </Space>
                                </div>
                            ),
                        },
                    ]}
                />
            </Modal>

            <Modal
                title={`管理标签: ${selectedCustomer?.name}`}
                open={isTagModalOpen}
                onCancel={() => setIsTagModalOpen(false)}
                footer={null}
                width={500}
                okText="保存"
                cancelText="取消"
            >
                <Form layout="vertical" className="mt-4">
                    <Form.Item label="可用标签">
                        <Select
                            mode="multiple"
                            placeholder="选择标签"
                            defaultValue={selectedCustomer?.tags}
                            options={[
                                { label: "VIP", value: "vip" },
                                { label: "早期用户", value: "early_adopter" },
                                { label: "高价值", value: "high_value" },
                                { label: "技术达人", value: "tech_savvy" },
                                { label: "需关注", value: "needs_attention" },
                                { label: "流失风险", value: "churn_risk" },
                            ]}
                        />
                    </Form.Item>
                    <Form.Item>
                        <Button type="primary" onClick={() => {
                            message.success("标签更新成功！")
                            setIsTagModalOpen(false)
                        }}>
                            保存标签
                        </Button>
                    </Form.Item>
                </Form>
            </Modal>
        </div>
    )
}
