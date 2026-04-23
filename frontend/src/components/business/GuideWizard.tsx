import { useState } from "react"
import { Steps, Button, Card } from "antd"
import { ArrowRightOutlined, CheckCircleOutlined } from "@ant-design/icons"
import { useUiStore } from "@/stores/uiStore"

const steps = [
    {
        title: "欢迎",
        content: (
            <div className="text-center py-8">
                <div className="text-4xl mb-4">🤖</div>
                <h3 className="text-lg font-semibold mb-2">欢迎使用 AI 智能客服</h3>
                <p className="text-gray-500 text-sm max-w-sm mx-auto">
                    只需几步简单配置，即可开启智能客服服务。我们将帮助您快速接入第一个渠道并配置 AI 模型。
                </p>
            </div>
        ),
    },
    {
        title: "渠道配置",
        content: (
            <div className="py-4">
                <h3 className="text-base font-semibold mb-2">接入第一个客服渠道</h3>
                <p className="text-sm text-gray-500 mb-4">
                    支持网站客服、WhatsApp、Facebook Messenger、邮件等多种渠道接入。选择最常用的渠道开始配置即可。
                </p>
                <div className="bg-gray-50 p-3 rounded text-sm text-gray-600">
                    示例：如果您的客户主要通过网站联系您，选择"网站客服"渠道。
                </div>
            </div>
        ),
    },
    {
        title: "AI模型",
        content: (
            <div className="py-4">
                <h3 className="text-base font-semibold mb-2">选择 AI 模型</h3>
                <p className="text-sm text-gray-500 mb-4">
                    我们支持 OpenAI GPT-4o、Anthropic Claude、Google Gemini 等主流模型。建议选择 GPT-4o 作为默认模型，它在客服场景中表现最佳。
                </p>
            </div>
        ),
    },
    {
        title: "话术模板",
        content: (
            <div className="py-4">
                <h3 className="text-base font-semibold mb-2">创建话术模板</h3>
                <p className="text-sm text-gray-500 mb-4">
                    话术模板定义了 AI 回复的风格和格式。创建第一个模板后，AI 会学习并使用类似的回复方式。
                </p>
                <div className="bg-gray-50 p-3 rounded text-sm text-gray-600">
                    示例：物流查询回复、退换货流程、产品咨询等。
                </div>
            </div>
        ),
    },
    {
        title: "完成",
        content: (
            <div className="text-center py-8">
                <div className="text-4xl mb-4">🎉</div>
                <h3 className="text-lg font-semibold mb-2">配置完成！</h3>
                <p className="text-gray-500 text-sm">
                    您已完成基础配置，现在可以开始使用 AI 智能客服了。
                </p>
            </div>
        ),
    },
]

export function GuideWizard() {
    const { guideWizardCompleted, setGuideWizardCompleted } = useUiStore()
    const [current, setCurrent] = useState(0)

    if (guideWizardCompleted) return null

    const handleNext = () => {
        if (current === steps.length - 1) {
            setGuideWizardCompleted(true)
        } else {
            setCurrent(current + 1)
        }
    }

    const handleSkip = () => {
        setGuideWizardCompleted(true)
    }

    return (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50">
            <Card className="w-full max-w-lg shadow-2xl">
                <Steps
                    current={current}
                    items={steps.map((s) => ({ title: s.title }))}
                    className="mb-6"
                />

                <div className="min-h-[200px]">
                    {steps[current].content}
                </div>

                <div className="flex justify-between mt-6 pt-4 border-t">
                    <Button onClick={handleSkip}>
                        跳过
                    </Button>
                    <div className="flex gap-2">
                        {current > 0 && (
                            <Button onClick={() => setCurrent(current - 1)}>
                                上一步
                            </Button>
                        )}
                        <Button
                            type="primary"
                            onClick={handleNext}
                            icon={current === steps.length - 1 ? <CheckCircleOutlined /> : <ArrowRightOutlined />}
                        >
                            {current === steps.length - 1 ? "开始使用" : "下一步"}
                        </Button>
                    </div>
                </div>
            </Card>
        </div>
    )
}
