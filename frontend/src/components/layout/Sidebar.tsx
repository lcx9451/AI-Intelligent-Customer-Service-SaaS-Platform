import { Link, useLocation } from "react-router-dom"
import clsx from "clsx"
import { useTranslation } from "react-i18next"
import { useState } from "react"
import {
    DashboardOutlined,
    MessageOutlined,
    SolutionOutlined,
    BarChartOutlined,
    LineChartOutlined,
    SettingOutlined,
    RobotOutlined,
    ApiOutlined,
    SafetyCertificateOutlined,
    ThunderboltOutlined,
    RocketOutlined,
    KeyOutlined,
    BookOutlined,
    BellOutlined,
    UserOutlined,
    DownOutlined,
    RightOutlined,
} from "@ant-design/icons"

function useMenuGroups() {
    const { t } = useTranslation()
    return [
        {
            label: t("sidebar.workspace"),
            path: "/workspace",
            icon: <DashboardOutlined />,
            items: [
                { label: t("sidebar.sessions"), path: "/workspace", icon: <MessageOutlined />, exact: true },
                { label: t("sidebar.tickets"), path: "/workspace/tickets", icon: <SolutionOutlined />, exact: false },
            ],
        },
        {
            label: t("sidebar.dashboard"),
            path: "/dashboard",
            icon: <BarChartOutlined />,
            items: [
                { label: t("sidebar.realtimeDashboard"), path: "/dashboard", icon: <LineChartOutlined />, exact: true },
                { label: t("sidebar.reports"), path: "/dashboard/reports", icon: <RocketOutlined />, exact: false },
            ],
        },
        {
            label: "智能中心",
            path: "/ai-chat",
            icon: <RobotOutlined />,
            items: [
                { label: "AI 对话", path: "/ai-chat", icon: <RobotOutlined />, exact: true },
                { label: "知识库管理", path: "/knowledge-base", icon: <BookOutlined />, exact: false },
                { label: "通知中心", path: "/notifications", icon: <BellOutlined />, exact: false },
                { label: "客户画像", path: "/customer-profiles", icon: <UserOutlined />, exact: false },
            ],
        },
        {
            label: t("sidebar.settings"),
            path: "/settings/ai-config",
            icon: <SettingOutlined />,
            items: [
                { label: t("sidebar.aiConfig"), path: "/settings/ai-config", icon: <RobotOutlined />, exact: false },
                { label: t("sidebar.channelConfig"), path: "/settings/channels", icon: <ApiOutlined />, exact: false },
                { label: t("sidebar.complianceSettings"), path: "/settings/compliance", icon: <SafetyCertificateOutlined />, exact: false },
                { label: t("sidebar.sentimentAlerts"), path: "/settings/sentiment", icon: <ThunderboltOutlined />, exact: false },
                { label: t("sidebar.marketingStrategy"), path: "/settings/marketing", icon: <RocketOutlined />, exact: false },
                { label: t("sidebar.openApi"), path: "/settings/api-keys", icon: <KeyOutlined />, exact: false },
            ],
        },
    ]
}

export function Sidebar({ collapsed }: { collapsed: boolean }) {
    const location = useLocation()
    const menuGroups = useMenuGroups()

    const initialExpanded: Record<string, boolean> = {}
    menuGroups.forEach((group) => {
        if (group.items.some(item => {
            if (item.exact) return location.pathname === item.path
            return location.pathname.startsWith(item.path)
        })) {
            initialExpanded[group.label] = true
        }
    })
    const [expandedGroups, setExpandedGroups] = useState<Record<string, boolean>>(initialExpanded)

    const isActive = (itemPath: string, exact: boolean) => {
        if (exact) return location.pathname === itemPath
        return location.pathname.startsWith(itemPath)
    }

    const toggleGroup = (label: string) => {
        setExpandedGroups(prev => ({
            ...prev,
            [label]: !prev[label],
        }))
    }

    return (
        <aside
            className={clsx(
                "bg-gradient-to-b from-slate-900 to-slate-800 text-white flex flex-col transition-all duration-300 shadow-xl",
                collapsed ? "w-16" : "w-56"
            )}
        >
            <div className="h-14 flex items-center px-4 border-b border-white/10">
                {!collapsed && <span className="font-bold text-lg bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent">AI 客服</span>}
                {collapsed && <span className="text-xl mx-auto">🤖</span>}
            </div>
            <nav className="flex-1 py-2 overflow-y-auto">
                {menuGroups.map((group) => {
                    const groupActive = group.items.some(item => {
                        if (item.exact) return location.pathname === item.path
                        return location.pathname.startsWith(item.path)
                    })
                    const isExpanded = collapsed ? false : !!expandedGroups[group.label]

                    return (
                        <div key={group.label} className="mb-1">
                            {!collapsed && (
                                <div
                                    onClick={() => toggleGroup(group.label)}
                                    className={clsx(
                                        "px-4 py-2 text-xs font-semibold uppercase tracking-wider cursor-pointer transition-colors flex items-center justify-between",
                                        groupActive
                                            ? "text-blue-400"
                                            : "text-slate-400 hover:text-slate-300"
                                    )}
                                >
                                    <div className="flex items-center gap-2">
                                        <span className="text-sm">{group.icon}</span>
                                        {group.label}
                                    </div>
                                    <span className="text-xs">
                                        {isExpanded ? <DownOutlined /> : <RightOutlined />}
                                    </span>
                                </div>
                            )}
                            {isExpanded && (
                                <div className="space-y-0.5">
                                    {group.items.map((item) => {
                                        const active = isActive(item.path, item.exact)
                                        return (
                                            <Link
                                                key={item.path}
                                                to={item.path}
                                                className={clsx(
                                                    "flex items-center h-9 mx-2 rounded-lg transition-all duration-200",
                                                    active
                                                        ? "bg-blue-600 text-white shadow-lg shadow-blue-500/30"
                                                        : "text-slate-300 hover:bg-white/10 hover:text-white",
                                                    collapsed ? "justify-center px-0" : "px-3 gap-2.5"
                                                )}
                                            >
                                                <span className="text-base">{item.icon}</span>
                                                {!collapsed && <span className="text-sm font-medium">{item.label}</span>}
                                            </Link>
                                        )
                                    })}
                                </div>
                            )}
                        </div>
                    )
                })}
            </nav>
        </aside>
    )
}
