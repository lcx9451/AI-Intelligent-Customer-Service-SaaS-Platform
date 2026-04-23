import { Sidebar } from "./Sidebar"
import { Header } from "./Header"
import { useUiStore } from "@/stores/uiStore"

export function MainLayout({ children }: { children: React.ReactNode }) {
    const collapsed = useUiStore((s) => s.sidebarCollapsed)

    return (
        <div className="flex h-screen bg-gray-50">
            <Sidebar collapsed={collapsed} />
            <div className="flex flex-col flex-1 overflow-hidden">
                <Header />
                <main className="flex-1 overflow-auto p-6">{children}</main>
            </div>
        </div>
    )
}
