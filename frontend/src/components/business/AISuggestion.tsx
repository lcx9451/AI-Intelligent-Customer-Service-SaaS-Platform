export function AISuggestion({
    suggestion,
    onAccept,
}: {
    suggestion: string
    onAccept: () => void
}) {
    return (
        <div className="bg-orange-50 border border-orange-200 rounded-lg p-3">
            <div className="flex items-center gap-2 mb-2">
                <span className="text-sm">🤖</span>
                <span className="text-xs font-medium text-orange-700">AI建议回复</span>
            </div>
            <p className="text-sm text-gray-700 mb-3">{suggestion}</p>
            <button
                onClick={onAccept}
                className="px-3 py-1 text-xs bg-orange-500 text-white rounded hover:bg-orange-600"
            >
                采纳建议
            </button>
        </div>
    )
}
