import { useState } from "react"
import { Input, Tag, Empty } from "antd"
import { SearchOutlined } from "@ant-design/icons"

type Script = {
    id: string
    name: string
    region: string
    language: string
    content: string
    tags?: readonly string[]
}

interface TemplatePickerProps {
    templates: Script[]
    onSelect: (template: Script) => void
    onClose: () => void
}

const regionLabels: Record<string, string> = {
    US: "美国",
    EU: "欧洲",
    CN: "中国",
    JP: "日本",
    GLOBAL: "全球",
}

export function TemplatePicker({ templates, onSelect, onClose }: TemplatePickerProps) {
    const [search, setSearch] = useState("")
    const [selectedTag, setSelectedTag] = useState<string>()

    const allTags = [...new Set(templates.flatMap((t) => (t.tags ?? []) as string[]))]

    const filtered = templates.filter((t) => {
        const matchSearch = !search || t.name.toLowerCase().includes(search.toLowerCase()) || t.content.toLowerCase().includes(search.toLowerCase())
        const matchTag = !selectedTag || t.tags?.includes(selectedTag)
        return matchSearch && matchTag
    })

    return (
        <div className="fixed inset-0 bg-black/30 flex items-center justify-center z-50" onClick={onClose}>
            <div
                className="bg-white rounded-lg shadow-xl w-[600px] max-h-[500px] flex flex-col"
                onClick={(e) => e.stopPropagation()}
            >
                <div className="p-4 border-b">
                    <h3 className="text-base font-semibold mb-3">选择话术模板</h3>
                    <Input
                        prefix={<SearchOutlined className="text-gray-400" />}
                        placeholder="搜索模板名称或内容..."
                        value={search}
                        onChange={(e) => setSearch(e.target.value)}
                        size="large"
                    />
                    <div className="flex flex-wrap gap-2 mt-3">
                        <Tag
                            color={!selectedTag ? "blue" : "default"}
                            className="cursor-pointer"
                            onClick={() => setSelectedTag(undefined)}
                        >
                            全部
                        </Tag>
                        {allTags.map((tag) => (
                            <Tag
                                key={tag}
                                color={selectedTag === tag ? "blue" : "default"}
                                className="cursor-pointer"
                                onClick={() => setSelectedTag(selectedTag === tag ? undefined : tag)}
                            >
                                {tag}
                            </Tag>
                        ))}
                    </div>
                </div>

                <div className="flex-1 overflow-y-auto p-4">
                    {filtered.length === 0 ? (
                        <Empty description="未找到匹配的模板" />
                    ) : (
                        <div className="space-y-2">
                            {filtered.map((template) => (
                                <div
                                    key={template.id}
                                    className="p-3 rounded-lg border border-gray-200 hover:border-blue-400 hover:bg-blue-50 cursor-pointer transition-colors"
                                    onClick={() => {
                                        onSelect(template)
                                        onClose()
                                    }}
                                >
                                    <div className="flex items-center gap-2 mb-1">
                                        <span className="text-sm font-medium">{template.name}</span>
                                        <Tag color="blue" className="text-xs">
                                            {regionLabels[template.region] || template.region}
                                        </Tag>
                                    </div>
                                    <p className="text-xs text-gray-500 line-clamp-2">
                                        {template.content}
                                    </p>
                                    {template.tags && template.tags.length > 0 && (
                                        <div className="flex gap-1 mt-2">
                                            {template.tags.slice(0, 3).map((tag) => (
                                                <Tag key={tag} className="text-xs">{tag}</Tag>
                                            ))}
                                        </div>
                                    )}
                                </div>
                            ))}
                        </div>
                    )}
                </div>

                <div className="p-3 border-t text-right">
                    <button
                        className="px-4 py-1.5 text-sm text-gray-600 hover:bg-gray-100 rounded"
                        onClick={onClose}
                    >
                        取消
                    </button>
                </div>
            </div>
        </div>
    )
}
