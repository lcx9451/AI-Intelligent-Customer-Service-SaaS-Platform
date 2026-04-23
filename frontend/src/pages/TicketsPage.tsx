import { Table, Tag, Space, Button, Input, Select, Pagination as AntPagination } from "antd"
import type { ColumnsType } from "antd/es/table"
import { useState } from "react"
import { useNavigate } from "react-router-dom"
import { useTickets } from "@/hooks/useTickets"
import type { Ticket } from "@/types/api"

const priorityColors: Record<string, string> = {
    p0: "red",
    p1: "orange",
    p2: "blue",
    p3: "default",
}

const statusColors: Record<string, string> = {
    open: "processing",
    in_progress: "warning",
    resolved: "success",
    closed: "default",
    pending_review: "default",
}

export default function TicketsPage() {
    const navigate = useNavigate()
    const [page, setPage] = useState(1)
    const [status, setStatus] = useState<string>()
    const [search, setSearch] = useState("")

    const { data, isLoading } = useTickets({
        page,
        limit: 20,
        status,
    })

    const tickets = data?.data?.items ?? []
    const pagination = data?.data?.pagination

    const columns: ColumnsType<Ticket> = [
        {
            title: "工单号",
            dataIndex: "ticket_number",
            width: 140,
        },
        {
            title: "标题",
            dataIndex: "title",
            ellipsis: true,
        },
        {
            title: "分类",
            dataIndex: "category",
            width: 100,
            render: (c: string) => <Tag>{c}</Tag>,
        },
        {
            title: "优先级",
            dataIndex: "priority",
            width: 80,
            render: (p: string) => <Tag color={priorityColors[p]}>{p.toUpperCase()}</Tag>,
        },
        {
            title: "状态",
            dataIndex: "status",
            width: 120,
            render: (s: string) => <Tag color={statusColors[s]}>{s}</Tag>,
        },
        {
            title: "SLA截止时间",
            dataIndex: "sla_deadline",
            width: 160,
            render: (d: string) => new Date(d).toLocaleString(),
        },
        {
            title: "操作",
            width: 100,
            render: (ticket: Ticket) => (
                <Button size="small" type="link" onClick={() => navigate(`/workspace/tickets/${ticket.id}`)}>
                    查看
                </Button>
            ),
        },
    ]

    return (
        <div className="bg-white rounded-lg border border-gray-200 p-4">
            <h2 className="text-lg font-semibold mb-4">工单管理</h2>

            <Space className="mb-4">
                <Input.Search
                    placeholder="搜索工单号或标题"
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                    style={{ width: 240 }}
                />
                <Select
                    placeholder="状态筛选"
                    allowClear
                    style={{ width: 140 }}
                    value={status}
                    onChange={setStatus}
                    options={[
                        { label: "待处理", value: "open" },
                        { label: "处理中", value: "in_progress" },
                        { label: "已解决", value: "resolved" },
                        { label: "已关闭", value: "closed" },
                    ]}
                />
            </Space>

            <Table
                columns={columns}
                dataSource={tickets}
                rowKey="id"
                loading={isLoading}
                pagination={false}
            />

            {pagination && (
                <div className="flex justify-end mt-4">
                    <AntPagination
                        current={pagination.page}
                        pageSize={pagination.limit}
                        total={pagination.total}
                        onChange={setPage}
                    />
                </div>
            )}
        </div>
    )
}
