export function CustomerProfile({ customerId }: { customerId: string }) {
    return (
        <div className="w-64 bg-white border-l border-gray-200 p-4 overflow-y-auto">
            <h3 className="text-sm font-semibold text-gray-700 mb-4">客户画像</h3>
            <div className="space-y-4">
                <div>
                    <span className="text-xs text-gray-500">客户ID</span>
                    <p className="text-sm text-gray-800 truncate">{customerId}</p>
                </div>
                <div>
                    <span className="text-xs text-gray-500">语言偏好</span>
                    <p className="text-sm text-gray-800">德语 (de)</p>
                </div>
                <div>
                    <span className="text-xs text-gray-500">历史工单</span>
                    <p className="text-sm text-gray-800">2</p>
                </div>
                <div>
                    <span className="text-xs text-gray-500">满意度</span>
                    <div className="flex gap-1 mt-1">
                        {[1, 2, 3, 4, 5].map((i) => (
                            <span
                                key={i}
                                className={`w-3 h-3 rounded-full ${i <= 3 ? "bg-yellow-400" : "bg-gray-200"
                                    }`}
                            />
                        ))}
                    </div>
                </div>
                <div>
                    <span className="text-xs text-gray-500">标签</span>
                    <div className="flex flex-wrap gap-1 mt-1">
                        {["物流咨询", "高价值", "重复购买"].map((tag) => (
                            <span
                                key={tag}
                                className="text-xs bg-blue-50 text-blue-600 px-2 py-0.5 rounded"
                            >
                                {tag}
                            </span>
                        ))}
                    </div>
                </div>
            </div>
        </div>
    )
}
