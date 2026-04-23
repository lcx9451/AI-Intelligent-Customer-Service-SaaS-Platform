import { useState } from "react"
import { useNavigate } from "react-router-dom"
import { Button, Input, Card, message, Steps } from "antd"
import { ArrowLeftOutlined, LockOutlined, CheckCircleOutlined } from "@ant-design/icons"

export default function ChangePasswordPage() {
    const navigate = useNavigate()
    const [currentPassword, setCurrentPassword] = useState("")
    const [newPassword, setNewPassword] = useState("")
    const [confirmPassword, setConfirmPassword] = useState("")
    const [loading, setLoading] = useState(false)
    const [step, setStep] = useState<"verify" | "reset" | "done">("verify")

    const handleVerify = async () => {
        if (!currentPassword) {
            message.error("请输入当前密码")
            return
        }
        setLoading(true)
        await new Promise((r) => setTimeout(r, 800))
        setLoading(false)
        setStep("reset")
    }

    const handleReset = async () => {
        if (newPassword.length < 8) {
            message.error("新密码长度不能少于 8 位")
            return
        }
        if (newPassword !== confirmPassword) {
            message.error("两次输入的密码不一致")
            return
        }
        setLoading(true)
        await new Promise((r) => setTimeout(r, 800))
        setLoading(false)
        setStep("done")
        message.success("密码修改成功")
        setTimeout(() => navigate("/workspace"), 1500)
    }

    return (
        <div className="min-h-screen bg-slate-50 flex items-center justify-center px-4">
            <div className="w-full max-w-md">
                <Steps
                    current={step === "verify" ? 0 : step === "reset" ? 1 : 2}
                    items={[
                        { title: "验证身份" },
                        { title: "设置新密码" },
                        { title: "完成" },
                    ]}
                    className="mb-6"
                />

                <Card>
                    <div className="flex items-center gap-3 mb-4">
                        <Button type="text" icon={<ArrowLeftOutlined />} onClick={() => navigate(-1)} />
                        <h1 className="text-xl font-bold">修改密码</h1>
                    </div>

                    {step === "verify" && (
                        <div className="space-y-4">
                            <p className="text-sm text-gray-500">请输入当前密码以验证身份</p>
                            <Input.Password
                                prefix={<LockOutlined className="text-gray-400" />}
                                placeholder="当前密码"
                                value={currentPassword}
                                onChange={(e) => setCurrentPassword(e.target.value)}
                                size="large"
                            />
                            <Button type="primary" block size="large" loading={loading} onClick={handleVerify}>
                                验证
                            </Button>
                        </div>
                    )}

                    {step === "reset" && (
                        <div className="space-y-4">
                            <Input.Password
                                prefix={<LockOutlined className="text-gray-400" />}
                                placeholder="新密码（至少 8 位）"
                                value={newPassword}
                                onChange={(e) => setNewPassword(e.target.value)}
                                size="large"
                            />
                            <Input.Password
                                prefix={<LockOutlined className="text-gray-400" />}
                                placeholder="确认新密码"
                                value={confirmPassword}
                                onChange={(e) => setConfirmPassword(e.target.value)}
                                size="large"
                            />
                            <Button type="primary" block size="large" loading={loading} onClick={handleReset}>
                                确认修改
                            </Button>
                        </div>
                    )}

                    {step === "done" && (
                        <div className="text-center py-6">
                            <CheckCircleOutlined className="text-5xl text-green-500 mb-4" />
                            <p className="text-lg font-medium">密码修改成功</p>
                            <p className="text-sm text-gray-400 mt-2">正在跳转...</p>
                        </div>
                    )}
                </Card>
            </div>
        </div>
    )
}
