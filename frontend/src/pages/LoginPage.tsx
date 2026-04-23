import { useState } from "react"
import { useNavigate } from "react-router-dom"
import { useLogin } from "@/hooks/useAuth"
import { RobotOutlined, LockOutlined, MailOutlined, EyeInvisibleOutlined, EyeOutlined } from "@ant-design/icons"

export default function LoginPage() {
    const [email, setEmail] = useState("")
    const [password, setPassword] = useState("")
    const [showPassword, setShowPassword] = useState(false)
    const loginMutation = useLogin()
    const navigate = useNavigate()

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault()
        console.log("Login submitted:", { email, password })
        try {
            console.log("Starting login mutation...")
            await loginMutation.mutateAsync({ email, password })
            console.log("Login successful, navigating...")
            navigate("/workspace")
        } catch (err) {
            console.error("Login failed:", err)
        }
    }

    return (
        <div className="min-h-screen flex items-center justify-center p-4" style={{ background: "linear-gradient(135deg, #667eea 0%, #764ba2 100%)" }}>
            <div className="w-full max-w-md">
                <div className="text-center mb-8">
                    <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-white/20 backdrop-blur-sm mb-4">
                        <RobotOutlined className="text-white text-3xl" />
                    </div>
                    <h1 className="text-2xl font-bold text-white">AI 智能客服工作台</h1>
                    <p className="text-sm text-white/70 mt-2">登录以继续您的工作</p>
                </div>

                <div className="bg-white/95 backdrop-blur-sm rounded-2xl shadow-2xl p-8">
                    <form onSubmit={handleSubmit} className="space-y-5">
                        <div>
                            <label className="block text-sm font-semibold text-gray-700 mb-1.5">
                                邮箱地址
                            </label>
                            <div className="relative">
                                <MailOutlined className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
                                <input
                                    type="email"
                                    value={email}
                                    onChange={(e) => setEmail(e.target.value)}
                                    className="w-full pl-10 pr-4 py-2.5 border border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 transition-all text-sm"
                                    placeholder="your@email.com"
                                    required
                                />
                            </div>
                        </div>

                        <div>
                            <div className="flex items-center justify-between mb-1.5">
                                <label className="block text-sm font-semibold text-gray-700">
                                    密码
                                </label>
                                <a
                                    href="/reset-password"
                                    className="text-xs text-blue-600 hover:text-blue-800 font-medium"
                                >
                                    忘记密码？
                                </a>
                            </div>
                            <div className="relative">
                                <LockOutlined className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
                                <input
                                    type={showPassword ? "text" : "password"}
                                    value={password}
                                    onChange={(e) => setPassword(e.target.value)}
                                    className="w-full pl-10 pr-10 py-2.5 border border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 transition-all text-sm"
                                    placeholder="请输入密码"
                                    required
                                />
                                <button
                                    type="button"
                                    onClick={() => setShowPassword(!showPassword)}
                                    className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600"
                                >
                                    {showPassword ? <EyeOutlined /> : <EyeInvisibleOutlined />}
                                </button>
                            </div>
                        </div>

                        <button
                            type="submit"
                            disabled={loginMutation.isPending}
                            className="w-full bg-gradient-to-r from-blue-600 to-indigo-600 text-white py-2.5 rounded-xl hover:from-blue-700 hover:to-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all font-semibold text-sm shadow-lg shadow-blue-500/25 hover:shadow-xl hover:shadow-blue-500/30 hover:-translate-y-0.5 active:translate-y-0"
                        >
                            {loginMutation.isPending ? "登录中..." : "登录"}
                        </button>

                        {loginMutation.isError && (
                            <div className="bg-red-50 border border-red-200 rounded-xl p-3 text-center">
                                <p className="text-sm text-red-600 font-medium">
                                    登录失败，请检查邮箱和密码
                                </p>
                            </div>
                        )}
                    </form>

                    <div className="mt-6 pt-6 border-t border-gray-100 text-center">
                        <p className="text-xs text-gray-400">AI 智能客服系统 v1.0 · 安全连接</p>
                    </div>
                </div>
            </div>
        </div>
    )
}
