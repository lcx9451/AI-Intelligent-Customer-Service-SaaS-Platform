import { Button, Modal } from "antd"
import { UserOutlined } from "@ant-design/icons"
import { useState } from "react"

interface TransferButtonProps {
    sessionId?: string
    onTransfer?: (sessionId: string) => void
    disabled?: boolean
}

export function TransferButton({ sessionId, onTransfer, disabled }: TransferButtonProps) {
    const [modalOpen, setModalOpen] = useState(false)
    const [reason, setReason] = useState("")

    const handleConfirm = () => {
        if (sessionId && onTransfer) {
            onTransfer(sessionId)
        }
        setModalOpen(false)
        setReason("")
    }

    return (
        <>
            <Button
                type="primary"
                icon={<UserOutlined />}
                onClick={() => setModalOpen(true)}
                disabled={disabled}
                className="bg-blue-500 hover:bg-blue-600"
            >
                转人工
            </Button>

            <Modal
                title="确认转人工"
                open={modalOpen}
                onOk={handleConfirm}
                onCancel={() => {
                    setModalOpen(false)
                    setReason("")
                }}
            >
                <p className="text-sm text-gray-600 mb-4">
                    确认将当前会话转接给人工客服处理？
                </p>
                <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                        转接原因（可选）
                    </label>
                    <textarea
                        className="w-full px-3 py-2 border border-gray-300 rounded text-sm resize-none"
                        rows={3}
                        placeholder="请输入转接原因..."
                        value={reason}
                        onChange={(e) => setReason(e.target.value)}
                    />
                </div>
            </Modal>
        </>
    )
}
