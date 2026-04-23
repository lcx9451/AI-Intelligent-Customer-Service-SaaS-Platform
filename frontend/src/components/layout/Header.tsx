import { useNavigate } from "react-router-dom"
import { useAuthStore } from "@/stores/authStore"
import { useUiStore } from "@/stores/uiStore"
import { useLogout } from "@/hooks/useAuth"
import i18n from "@/i18n"
import {
    MenuFoldOutlined,
    MenuUnfoldOutlined,
    GlobalOutlined,
    LogoutOutlined,
    LockOutlined,
    UserOutlined,
    DownOutlined,
    BellOutlined,
} from "@ant-design/icons"
import type { MenuProps } from "antd"
import { Dropdown, Badge, Avatar } from "antd"
import { useTranslation } from "react-i18next"

const languages = [
    { code: "zh", label: "中文", short: "CN" },
    { code: "en", label: "English", short: "EN" },
    { code: "es", label: "Español", short: "ES" },
    { code: "fr", label: "Français", short: "FR" },
    { code: "de", label: "Deutsch", short: "DE" },
    { code: "ja", label: "日本語", short: "JA" },
]

export function Header() {
    const { t } = useTranslation()
    const navigate = useNavigate()
    const user = useAuthStore((s) => s.user)
    const toggleSidebar = useUiStore((s) => s.toggleSidebar)
    const setLanguage = useUiStore((s) => s.setLanguage)
    const currentLang = useUiStore((s) => s.language)
    const isCollapsed = useUiStore((s) => s.sidebarCollapsed)
    const logoutMutation = useLogout()

    const handleLogout = () => {
        logoutMutation.mutate()
        navigate("/login")
    }

    const handleLangChange = (lang: string) => {
        setLanguage(lang)
        i18n.changeLanguage(lang)
    }

    const roleColors: Record<string, string> = {
        super_admin: "bg-red-100 text-red-600 border-red-200",
        admin: "bg-blue-100 text-blue-600 border-blue-200",
        agent: "bg-emerald-100 text-emerald-600 border-emerald-200",
        viewer: "bg-gray-100 text-gray-600 border-gray-200",
    }

    const roleLabels: Record<string, string> = {
        super_admin: t("header.superAdmin"),
        admin: t("header.admin"),
        agent: t("header.agent"),
        viewer: t("header.viewer"),
    }

    const userMenuItems: MenuProps["items"] = [
        {
            key: "profile",
            label: <span className="text-sm">{t("header.personalInfo")}</span>,
            icon: <UserOutlined className="text-gray-500" />,
            onClick: () => navigate("/settings/profile"),
        },
        {
            key: "password",
            label: <span className="text-sm">{t("header.changePassword")}</span>,
            icon: <LockOutlined className="text-gray-500" />,
            onClick: () => navigate("/change-password"),
        },
        { type: "divider" },
        {
            key: "logout",
            label: <span className="text-sm text-red-500">{t("common.logout")}</span>,
            icon: <LogoutOutlined className="text-red-500" />,
            onClick: handleLogout,
        },
    ]

    const langMenuItems: MenuProps["items"] = languages.map((l) => ({
        key: l.code,
        label: (
            <span className="text-sm flex items-center gap-2">
                <span className="w-6 text-center text-xs font-bold text-gray-400">{l.short}</span>
                {l.label}
            </span>
        ),
        onClick: () => handleLangChange(l.code),
    }))

    const currentLangInfo = languages.find((l) => l.code === currentLang) || languages[0]
    const userEmail = user?.email || "admin@example.com"
    const userInitials = userEmail.slice(0, 2).toUpperCase()

    return (
        <header className="h-14 bg-white border-b border-gray-200 flex items-center justify-between px-4 shadow-sm">
            <button
                onClick={toggleSidebar}
                className="p-2 hover:bg-gray-100 rounded-lg text-gray-600 transition-colors duration-200"
            >
                {isCollapsed ? <MenuUnfoldOutlined /> : <MenuFoldOutlined />}
            </button>

            <div className="flex items-center gap-3">
                <Badge count={0} size="small" className="[&_.ant-badge-count]:!bg-blue-500">
                    <button className="p-2 hover:bg-gray-100 rounded-lg text-gray-500 transition-colors duration-200 relative">
                        <BellOutlined className="text-lg" />
                    </button>
                </Badge>

                <Dropdown
                    menu={{ items: langMenuItems }}
                    trigger={["click"]}
                    placement="bottomRight"
                    arrow
                >
                    <button className="flex items-center gap-1.5 px-3 py-1.5 hover:bg-gray-100 rounded-lg transition-colors duration-200 text-gray-600 text-sm">
                        <GlobalOutlined />
                        <span className="flex items-center gap-1">
                            <span className="text-xs font-bold text-gray-400">{currentLangInfo.short}</span>
                            {currentLangInfo.label}
                        </span>
                        <DownOutlined className="text-xs text-gray-400" />
                    </button>
                </Dropdown>

                <div className="h-5 w-px bg-gray-200" />

                <div className="flex items-center gap-2">
                    <Avatar
                        size={32}
                        className="bg-gradient-to-br from-blue-500 to-indigo-600 text-sm font-semibold"
                        icon={<UserOutlined />}
                    >
                        {userInitials}
                    </Avatar>

                    <div className="hidden lg:block">
                        <div className="flex items-center gap-2">
                            <span className="text-sm font-medium text-gray-700">{userEmail}</span>
                            <span
                                className={`text-xs px-2 py-0.5 rounded-full border font-medium ${roleColors[user?.role || "admin"] || roleColors.admin}`}
                            >
                                {roleLabels[user?.role || "admin"] || user?.role}
                            </span>
                        </div>
                    </div>
                </div>

                <Dropdown
                    menu={{ items: userMenuItems }}
                    trigger={["click"]}
                    placement="bottomRight"
                    arrow
                >
                    <button className="p-1.5 hover:bg-gray-100 rounded-lg text-gray-400 hover:text-gray-600 transition-colors duration-200">
                        <DownOutlined className="text-xs" />
                    </button>
                </Dropdown>
            </div>
        </header>
    )
}
