import clsx from "clsx"

interface MetricCardProps {
    title: string
    value: string | number
    change?: { value: number; positive: boolean }
    icon?: string
}

const gradientColors = [
    "from-blue-500 to-indigo-600",
    "from-emerald-500 to-teal-600",
    "from-amber-500 to-orange-600",
    "from-purple-500 to-pink-600",
    "from-cyan-500 to-blue-600",
    "from-rose-500 to-red-600",
]

export function MetricCard({ title, value, change, icon }: MetricCardProps) {
    const gradientIndex = Math.abs(title.split("").reduce((a, c) => a + c.charCodeAt(0), 0)) % gradientColors.length

    return (
        <div className="bg-white rounded-xl border border-gray-100 p-5 shadow-sm hover:shadow-lg hover:-translate-y-0.5 transition-all duration-300">
            <div className="flex items-center justify-between mb-3">
                <span className="text-sm text-gray-500 font-medium">{title}</span>
                {icon && (
                    <div className={`w-10 h-10 rounded-xl bg-gradient-to-br ${gradientColors[gradientIndex]} flex items-center justify-center text-lg shadow-sm`}>
                        {icon}
                    </div>
                )}
            </div>
            <div className="text-2xl font-bold text-gray-900 tracking-tight">{value}</div>
            {change && (
                <div
                    className={clsx(
                        "flex items-center gap-1 text-xs mt-2 font-medium",
                        change.positive
                            ? "text-emerald-600 bg-emerald-50 rounded-full px-2 py-0.5 w-fit"
                            : "text-red-600 bg-red-50 rounded-full px-2 py-0.5 w-fit"
                    )}
                >
                    <span>{change.positive ? "↑" : "↓"}</span>
                    <span>{Math.abs(change.value)}% 较上期</span>
                </div>
            )}
        </div>
    )
}
