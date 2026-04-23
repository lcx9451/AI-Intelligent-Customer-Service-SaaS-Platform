import { useState } from "react"
import { Card, Form, Switch, Select, Button, Tag, Space, message, Slider } from "antd"
import { SaveOutlined, BellOutlined, WarningOutlined } from "@ant-design/icons"

export default function SentimentSettingsPage() {
    const [rules, setRules] = useState([
        { id: "1", name: "客户不满告警", triggerLevel: "dissatisfied", action: "alert", cooldownMinutes: 5, enabled: true },
        { id: "2", name: "客户愤怒转人工", triggerLevel: "angry", action: "transfer", cooldownMinutes: 0, enabled: true },
        { id: "3", name: "连续不满升级", triggerLevel: "dissatisfied", action: "escalate", cooldownMinutes: 15, enabled: false },
    ])
    const [alertThreshold, setAlertThreshold] = useState(70)
    const [notificationMethod, setNotificationMethod] = useState<string[]>(["in_app", "email"])
    const [form] = Form.useForm()

    const handleToggleRule = (id: string) => {
        setRules((prev) => prev.map((r) => (r.id === id ? { ...r, enabled: !r.enabled } : r)))
    }

    const handleSaveSettings = async () => {
        try {
            await form.validateFields()
            message.success("设置已保存")
        } catch {
            // validation error
        }
    }

    const actionLabels: Record<string, string> = {
        alert: "告警通知",
        transfer: "自动转人工",
        escalate: "升级处理",
    }

    const actionColors: Record<string, string> = {
        alert: "orange",
        transfer: "red",
        escalate: "purple",
    }

    return (
        <div className="h-full overflow-y-auto bg-slate-50 p-6">
            <div className="flex items-center justify-between mb-6">
                <div>
                    <h1 className="text-xl font-semibold text-gray-900">情绪告警配置</h1>
                    <p className="text-sm text-gray-500 mt-1">配置客户情绪告警阈值和通知规则</p>
                </div>
                <Button type="primary" icon={<SaveOutlined />} onClick={handleSaveSettings}>
                    保存设置
                </Button>
            </div>

            <div className="space-y-6">
                <Card title="告警阈值设置">
                    <Form form={form} layout="vertical">
                        <Form.Item label="情绪告警阈值 (0-100)">
                            <div className="flex items-center gap-4">
                                <Slider
                                    min={0}
                                    max={100}
                                    value={alertThreshold}
                                    onChange={(v) => setAlertThreshold(v as number)}
                                    className="flex-1"
                                />
                                <span className="text-lg font-medium w-16 text-right">{alertThreshold}%</span>
                            </div>
                            <div className="flex justify-between text-xs text-gray-400 mt-2">
                                <span>0% - 低敏感度</span>
                                <span>50% - 中等敏感度</span>
                                <span>100% - 高敏感度</span>
                            </div>
                        </Form.Item>

                        <Form.Item label="通知方式">
                            <Select
                                mode="multiple"
                                value={notificationMethod}
                                onChange={setNotificationMethod}
                                style={{ width: "100%" }}
                            >
                                <Select.Option value="in_app">应用内通知</Select.Option>
                                <Select.Option value="email">邮件通知</Select.Option>
                                <Select.Option value="webhook">Webhook通知</Select.Option>
                                <Select.Option value="sms">短信通知</Select.Option>
                            </Select>
                        </Form.Item>
                    </Form>
                </Card>

                <Card
                    title="告警规则"
                    extra={
                        <Space>
                            <Tag icon={<BellOutlined />} color="blue">
                                当前 {rules.filter((r) => r.enabled).length} 条规则已启用
                            </Tag>
                        </Space>
                    }
                >
                    <div className="space-y-4">
                        {rules.map((rule) => (
                            <div key={rule.id} className="p-4 border border-gray-200 rounded-lg">
                                <div className="flex items-center justify-between mb-3">
                                    <div className="flex items-center gap-3">
                                        <WarningOutlined className="text-orange-500 text-lg" />
                                        <span className="font-medium">{rule.name}</span>
                                        <Tag color={actionColors[rule.action]}>{actionLabels[rule.action]}</Tag>
                                    </div>
                                    <Switch
                                        size="small"
                                        checked={rule.enabled}
                                        onChange={() => handleToggleRule(rule.id)}
                                    />
                                </div>
                                <div className="flex gap-6 text-sm text-gray-500">
                                    <span>触发级别: <span className="font-medium text-gray-700">{rule.triggerLevel === "dissatisfied" ? "不满" : "愤怒"}</span></span>
                                    <span>冷却时间: <span className="font-medium text-gray-700">{rule.cooldownMinutes} 分钟</span></span>
                                </div>
                            </div>
                        ))}
                    </div>
                </Card>

                <Card title="情绪等级说明">
                    <div className="grid grid-cols-4 gap-4">
                        <div className="p-4 bg-green-50 rounded-lg text-center">
                            <div className="text-2xl mb-2">😊</div>
                            <div className="font-medium text-green-700">满意</div>
                            <div className="text-xs text-green-600 mt-1">积极正面</div>
                        </div>
                        <div className="p-4 bg-gray-50 rounded-lg text-center">
                            <div className="text-2xl mb-2">😐</div>
                            <div className="font-medium text-gray-700">中性</div>
                            <div className="text-xs text-gray-600 mt-1">无明显情绪</div>
                        </div>
                        <div className="p-4 bg-orange-50 rounded-lg text-center">
                            <div className="text-2xl mb-2">😟</div>
                            <div className="font-medium text-orange-700">不满</div>
                            <div className="text-xs text-orange-600 mt-1">需要关注</div>
                        </div>
                        <div className="p-4 bg-red-50 rounded-lg text-center">
                            <div className="text-2xl mb-2">😡</div>
                            <div className="font-medium text-red-700">愤怒</div>
                            <div className="text-xs text-red-600 mt-1">立即介入</div>
                        </div>
                    </div>
                </Card>
            </div>
        </div>
    )
}
