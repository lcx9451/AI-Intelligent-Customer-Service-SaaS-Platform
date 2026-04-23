import { lazy, Suspense } from "react"
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom"
import { AuthGuard } from "@/components/guard/AuthGuard"
import { MainLayout } from "@/components/layout/MainLayout"
import LoginPage from "@/pages/LoginPage"
import ResetPasswordPage from "@/pages/ResetPasswordPage"
import ChangePasswordPage from "@/pages/ChangePasswordPage"

const WorkspacePage = lazy(() => import("@/pages/WorkspacePage"))
const SessionDetailPage = lazy(() => import("@/pages/SessionDetailPage"))
const TicketsPage = lazy(() => import("@/pages/TicketsPage"))
const TicketDetailPage = lazy(() => import("@/pages/TicketDetailPage"))
const DashboardPage = lazy(() => import("@/pages/DashboardPage"))
const ReportsPage = lazy(() => import("@/pages/ReportsPage"))
const SettingsPage = lazy(() => import("@/pages/SettingsPage"))
const ChannelsPage = lazy(() => import("@/pages/ChannelsPage"))
const ComplianceSettingsPage = lazy(() => import("@/pages/ComplianceSettingsPage"))
const SentimentSettingsPage = lazy(() => import("@/pages/SentimentSettingsPage"))
const MarketingSettingsPage = lazy(() => import("@/pages/MarketingSettingsPage"))
const ApiKeysSettingsPage = lazy(() => import("@/pages/ApiKeysSettingsPage"))
const KnowledgeBasePage = lazy(() => import("@/pages/KnowledgeBasePage"))
const NotificationCenterPage = lazy(() => import("@/pages/NotificationCenterPage"))
const CustomerProfilePage = lazy(() => import("@/pages/CustomerProfilePage"))
const AiChatPage = lazy(() => import("@/pages/AiChatPage"))
const NotFoundPage = lazy(() => import("@/pages/NotFoundPage"))

function LoadingFallback() {
    return (
        <div className="flex items-center justify-center h-full text-gray-400">
            加载中...
        </div>
    )
}

export function AppRouter() {
    return (
        <BrowserRouter>
            <Suspense fallback={<LoadingFallback />}>
                <Routes>
                    <Route path="/login" element={<LoginPage />} />
                    <Route path="/reset-password" element={<ResetPasswordPage />} />
                    <Route path="/change-password" element={<ChangePasswordPage />} />

                    <Route
                        path="/"
                        element={
                            <AuthGuard>
                                <MainLayout>
                                    <Navigate to="/workspace" replace />
                                </MainLayout>
                            </AuthGuard>
                        }
                    />

                    <Route
                        path="/workspace"
                        element={
                            <AuthGuard>
                                <MainLayout>
                                    <WorkspacePage />
                                </MainLayout>
                            </AuthGuard>
                        }
                    />

                    <Route
                        path="/workspace/sessions/:id"
                        element={
                            <AuthGuard>
                                <MainLayout>
                                    <SessionDetailPage />
                                </MainLayout>
                            </AuthGuard>
                        }
                    />

                    <Route
                        path="/workspace/tickets"
                        element={
                            <AuthGuard>
                                <MainLayout>
                                    <TicketsPage />
                                </MainLayout>
                            </AuthGuard>
                        }
                    />

                    <Route
                        path="/workspace/tickets/:id"
                        element={
                            <AuthGuard>
                                <MainLayout>
                                    <TicketDetailPage />
                                </MainLayout>
                            </AuthGuard>
                        }
                    />

                    <Route
                        path="/dashboard"
                        element={
                            <AuthGuard>
                                <MainLayout>
                                    <DashboardPage />
                                </MainLayout>
                            </AuthGuard>
                        }
                    />

                    <Route
                        path="/dashboard/reports"
                        element={
                            <AuthGuard>
                                <MainLayout>
                                    <ReportsPage />
                                </MainLayout>
                            </AuthGuard>
                        }
                    />

                    <Route
                        path="/settings/ai-config"
                        element={
                            <AuthGuard>
                                <MainLayout>
                                    <SettingsPage />
                                </MainLayout>
                            </AuthGuard>
                        }
                    />

                    <Route
                        path="/settings/channels"
                        element={
                            <AuthGuard>
                                <MainLayout>
                                    <ChannelsPage />
                                </MainLayout>
                            </AuthGuard>
                        }
                    />

                    <Route
                        path="/settings/compliance"
                        element={
                            <AuthGuard>
                                <MainLayout>
                                    <ComplianceSettingsPage />
                                </MainLayout>
                            </AuthGuard>
                        }
                    />

                    <Route
                        path="/settings/sentiment"
                        element={
                            <AuthGuard>
                                <MainLayout>
                                    <SentimentSettingsPage />
                                </MainLayout>
                            </AuthGuard>
                        }
                    />

                    <Route
                        path="/settings/marketing"
                        element={
                            <AuthGuard>
                                <MainLayout>
                                    <MarketingSettingsPage />
                                </MainLayout>
                            </AuthGuard>
                        }
                    />

                    <Route
                        path="/settings/api-keys"
                        element={
                            <AuthGuard>
                                <MainLayout>
                                    <ApiKeysSettingsPage />
                                </MainLayout>
                            </AuthGuard>
                        }
                    />

                    <Route
                        path="/knowledge-base"
                        element={
                            <AuthGuard>
                                <MainLayout>
                                    <KnowledgeBasePage />
                                </MainLayout>
                            </AuthGuard>
                        }
                    />

                    <Route
                        path="/notifications"
                        element={
                            <AuthGuard>
                                <MainLayout>
                                    <NotificationCenterPage />
                                </MainLayout>
                            </AuthGuard>
                        }
                    />

                    <Route
                        path="/customer-profiles"
                        element={
                            <AuthGuard>
                                <MainLayout>
                                    <CustomerProfilePage />
                                </MainLayout>
                            </AuthGuard>
                        }
                    />

                    <Route
                        path="/ai-chat"
                        element={
                            <AuthGuard>
                                <MainLayout>
                                    <AiChatPage />
                                </MainLayout>
                            </AuthGuard>
                        }
                    />

                    <Route
                        path="*"
                        element={
                            <AuthGuard>
                                <MainLayout>
                                    <NotFoundPage />
                                </MainLayout>
                            </AuthGuard>
                        }
                    />
                </Routes>
            </Suspense>
        </BrowserRouter>
    )
}
