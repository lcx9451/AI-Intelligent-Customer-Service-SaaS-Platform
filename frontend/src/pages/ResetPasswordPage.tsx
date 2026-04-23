import { useState } from "react"
import { Button, Input, message } from "antd"
import { ArrowLeftOutlined, MailOutlined } from "@ant-design/icons"

export default function ResetPasswordPage() {
    const [email, setEmail] = useState("")
    const [code, setCode] = useState("")
    const [newPassword, setNewPassword] = useState("")
    const [confirmPassword, setConfirmPassword] = useState("")
    const [step, setStep] = useState<"email" | "code" | "password">("email")
    const [loading, setLoading] = useState(false)

    const handleSendCode = async () => {
        if (!email) {
            message.error("请输入邮箱")
            return
        }
        setLoading(true)
        // Simulate sending verification code
        await new Promise((r) => setTimeout(r, 1000))
        setLoading(false)
        setStep("code")
        message.success("验证码已发送")
    }

    const handleVerifyCode = async () => {
        if (!code) {
            message.error("请输入验证码")
            return
        }
        setLoading(true)
        await new Promise((r) => setTimeout(r, 1000))
        setLoading(false)
        setStep("password")
    }

    const handleResetPassword = async () => {
        if (newPassword.length < 8) {
            message.error("密码长度不能少于 8 位")
            return
        }
        if (newPassword !== confirmPassword) {
            message.error("两次输入的密码不一致")
            return
        }
        setLoading(true)
        await new Promise((r) => setTimeout(r, 1000))
        setLoading(false)
        message.success("密码重置成功，请使用新密码登录")
        setTimeout(() => {
            window.location.href = "/login"
        }, 1500)
    }

    return (
        <div className="min-h-screen bg-slate-50 flex items-center justify-center px-4">
            <div className="w-full max-w-md bg-white rounded-2xl shadow-lg p-8">
                <div className="flex items-center gap-3 mb-6">
                    <Button
                        type="text"
                        icon={<ArrowLeftOutlined />}
                        onClick={() => {
                            if (step === "password") setStep("code")
                            else if (step === "code") setStep("email")
                            else window.location.href = "/login"
                        }}
                    />
                    <h1 className="text-xl font-bold text-gray-900">重置密码</h1>
                </div>

                {step === "email" && (
                    <>
                        <p className="text-sm text-gray-500 mb-6">
                            输入您的注册邮箱，我们将发送验证码到您的邮箱
                        </p>
                        <div className="space-y-4">
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">
                                    邮箱
                                </label>
                                <Input
                                    prefix={<MailOutlined className="text-gray-400" />}
                                    placeholder="请输入邮箱"
                                    value={email}
                                    onChange={(e) => setEmail(e.target.value)}
                                    size="large"
                                />
                            </div>
                            <Button
                                type="primary"
                                block
                                size="large"
                                loading={loading}
                                onClick={handleSendCode}
                            >
                                发送验证码
                            </Button>
                        </div>
                    </>
                )}

                {step === "code" && (
                    <>
                        <p className="text-sm text-gray-500 mb-6">
                            验证码已发送至 <span className="font-medium text-gray-700">{email}</span>
                        </p>
                        <div className="space-y-4">
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">
                                    验证码
                                </label>
                                <Input
                                    placeholder="请输入 6 位验证码"
                                    value={code}
                                    onChange={(e) => setCode(e.target.value)}
                                    size="large"
                                    maxLength={6}
                                />
                            </div>
                            <Button
                                type="primary"
                                block
                                size="large"
                                loading={loading}
                                onClick={handleVerifyCode}
                            >
                                验证
                            </Button>
                        </div>
                    </>
                )}

                {step === "password" && (
                    <div className="space-y-4">
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">
                                新密码
                            </label>
                            <Input.Password
                                placeholder="请输入新密码（至少 8 位）"
                                value={newPassword}
                                onChange={(e) => setNewPassword(e.target.value)}
                                size="large"
                            />
                        </div>
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">
                                确认密码
                            </label>
                            <Input.Password
                                placeholder="请再次输入新密码"
                                value={confirmPassword}
                                onChange={(e) => setConfirmPassword(e.target.value)}
                                size="large"
                            />
                        </div>
                        <Button
                            type="primary"
                            block
                            size="large"
                            loading={loading}
                            onClick={handleResetPassword}
                        >
                            重置密码
                        </Button>
                    </div>
                )}
            </div>
        </div>
    )
}
