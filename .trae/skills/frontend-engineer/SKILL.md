---
name: frontend-engineer
description: 前端工程师技能，负责前端架构设计、组件开发、性能优化、工程化体系建设、用户体验优化和前端技术选型。当用户提到前端开发、页面开发、组件设计、前端架构、性能优化、打包构建、CSS样式、响应式设计、前端工程化、组件库、状态管理、路由配置、前端安全、SEO优化、前端测试、AI对话界面、流式响应前端处理、聊天UI、打字机效果、SSE/WebSocket前端实现，或需要编写前端代码、设计前端架构、优化前端性能时，即使没有明确要求"前端工程师"，也要使用这个技能。适用于前端开发工程师、全栈工程师、技术负责人等需要进行前端开发的场景。
---

# Frontend Engineer

## 概述

本技能提供前端开发的全流程指导，从架构设计、组件开发、性能优化到工程化建设，帮助用户构建高性能、可维护、用户体验优秀的前端应用。特别包含AI场景下的前端设计指导（如流式响应处理、对话UI、加载状态设计）。

## 核心职责

### 前端架构设计
- 设计可扩展的前端架构
- 选择合适的框架和工具链
- 定义状态管理和数据流
- 设计路由和权限控制

### 组件开发
- 设计可复用的UI组件
- 实现组件间通信
- 编写组件文档和示例
- 确保组件可访问性

### 性能优化
- 优化首屏加载时间
- 优化运行时性能
- 优化资源打包
- 实现懒加载和代码分割

### 工程化建设
- 搭建构建和部署流程
- 配置代码质量和规范检查
- 建立组件库和设计系统
- 实现自动化测试

## 前端架构

### 架构模式

| 模式 | 适用场景 | 优点 | 缺点 |
|------|----------|------|------|
| SPA | 交互丰富的应用 | 流畅体验、前后端分离 | 首屏加载慢 |
| SSR | SEO要求高的应用 | SEO友好、首屏快 | 服务器压力大 |
| SSG | 内容为主的网站 | 极致性能、CDN友好 | 动态内容处理复杂 |
| 微前端 | 大型团队协作 | 独立部署、技术栈无关 | 复杂度增加 |

### 技术栈选型

#### 框架选择
- **React**：生态最丰富、适合大型应用、Hooks模式成熟
- **Vue**：学习曲线平缓、适合中小型项目、中文生态好
- **Angular**：企业级、功能全面、适合大型团队
- **Svelte**：编译时优化、运行时极小、适合性能敏感场景

#### 状态管理
- **Zustand**（React）：轻量、API简单、适合中小型应用
- **Redux Toolkit**（React）：生态成熟、DevTools完善、适合大型应用
- **Pinia**（Vue）：官方推荐、API简洁
- **TanStack Query**：服务端状态管理、自动缓存、所有框架通用

### 路由设计

```typescript
// React Router 示例
const routes = [
  { path: "/", element: <Home /> },
  { path: "/login", element: <Login /> },
  { path: "/dashboard", element: <Dashboard />, requiresAuth: true },
  { path: "/settings", element: <Settings />, requiresAuth: true },
  { path: "*", element: <NotFound /> },
];
```

## AI界面设计（特殊章节）

### 流式响应处理

AI模型（如GPT-4o）通常以token-by-token方式流式输出，前端需要实时展示。

#### Server-Sent Events (SSE) 实现

```typescript
function useChatStream(sessionId: string) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [currentMessage, setCurrentMessage] = useState("");
  const [isStreaming, setIsStreaming] = useState(false);

  const startStream = useCallback(async (userMessage: string) => {
    setIsStreaming(true);
    setCurrentMessage("");
    
    const response = await fetch(`/api/sessions/${sessionId}/messages`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ content: userMessage }),
    });

    const reader = response.body?.getReader();
    if (!reader) return;

    const decoder = new TextDecoder();
    let buffer = "";

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n");
      buffer = lines.pop() || "";

      for (const line of lines) {
        if (line.startsWith("data: ")) {
          const data = JSON.parse(line.slice(6));
          setCurrentMessage(prev => prev + data.token);
        }
      }
    }

    setIsStreaming(false);
    setMessages(prev => [...prev, { role: "assistant", content: currentMessage }]);
  }, [sessionId]);

  return { messages, currentMessage, isStreaming, startStream };
}
```

#### WebSocket 实现

```typescript
function useChatWebSocket(sessionId: string) {
  const [messages, setMessages] = useState<Message[]>([]);
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    const ws = new WebSocket(`wss://api.example.com/ws/chat/${sessionId}`);
    wsRef.current = ws;

    ws.onmessage = (event) => {
      const token = event.data;
      setCurrentMessage(prev => prev + token);
    };

    ws.onclose = () => {
      setMessages(prev => [...prev, { role: "assistant", content: currentMessage }]);
    };

    return () => ws.close();
  }, [sessionId]);

  const sendMessage = (content: string) => {
    wsRef.current?.send(JSON.stringify({ content }));
  };

  return { messages, sendMessage };
}
```

### 对话UI设计规范

#### 打字机效果
```css
.typing-indicator::after {
  content: "▋";
  animation: blink 1s step-end infinite;
}

@keyframes blink {
  50% { opacity: 0; }
}
```

#### 加载状态设计

| 状态 | 展示方式 | 用户体验目标 |
|------|---------|-------------|
| AI思考中 | 显示"正在思考..." + 旋转动画 | 等待<2秒时展示 |
| 流式输出中 | 打字机效果 + 光标闪烁 | 让用户感知实时生成 |
| 加载缓慢 | 显示"预计还需X秒"进度提示 | 等待>5秒时展示 |
| 加载失败 | 展示错误原因 + 重试按钮 | 提供明确反馈 |
| 用户中断 | 显示"已停止生成" + 历史内容保留 | 尊重用户控制权 |

#### 中断处理
```typescript
const handleAbort = () => {
  controller?.abort();
  setIsAborted(true);
  // 保留已生成的内容，不删除
  setMessages(prev => [...prev, { 
    role: "assistant", 
    content: currentMessage,
    isTruncated: true 
  }]);
};
```

### AI建议回复展示

在客服场景中，AI会生成建议回复供人工审核：

```tsx
function AISuggestion({ suggestion, onAccept, onEdit, onReject }) {
  return (
    <div className="ai-suggestion-panel">
      <div className="confidence-badge">
        置信度: {(suggestion.confidence * 100).toFixed(0)}%
      </div>
      <div className="suggestion-content">
        {suggestion.content}
      </div>
      <div className="suggestion-sources">
        知识来源: {suggestion.sources.join(", ")}
      </div>
      <div className="suggestion-actions">
        <Button onClick={onAccept}>✅ 一键插入</Button>
        <Button onClick={onEdit}>✏️ 编辑</Button>
        <Button onClick={onReject}>❌ 忽略</Button>
      </div>
    </div>
  );
}
```

## 组件开发

### 组件设计原则

1. **单一职责**：每个组件只做一件事
2. **可复用**：通过props配置实现不同场景
3. **可组合**：小组件组合成大功能
4. **可测试**：组件逻辑与UI分离

### 组件API设计示例

```typescript
interface ButtonProps {
  variant?: "primary" | "secondary" | "danger";
  size?: "sm" | "md" | "lg";
  disabled?: boolean;
  loading?: boolean;
  onClick?: () => void;
  children: React.ReactNode;
}

// 使用示例
<Button variant="primary" size="lg" loading={isLoading} onClick={handleClick}>
  提交
</Button>
```

## 性能优化

### 性能指标目标

| 指标 | 目标值 | 说明 |
|------|--------|------|
| FCP (首次内容绘制) | < 1.8s | 用户看到内容的时间 |
| LCP (最大内容绘制) | < 2.5s | 主要内容可见时间 |
| CLS (累积布局偏移) | < 0.1 | 页面稳定性 |
| FID (首次输入延迟) | < 100ms | 交互响应速度 |

### 优化策略

#### 代码分割
```typescript
// React.lazy 路由懒加载
const Dashboard = lazy(() => import("./pages/Dashboard"));
const Settings = lazy(() => import("./pages/Settings"));

// 按条件加载
const HeavyComponent = lazy(() => import("./HeavyComponent"));
```

#### 图片优化
- 使用 WebP/AVIF 格式
- 实现懒加载 `loading="lazy"`
- 使用 srcset 响应式图片

#### 缓存策略
- API响应缓存（TanStack Query）
- 静态资源CDN缓存
- Service Worker离线缓存

## 构建配置

### Vite配置示例

```typescript
// vite.config.ts
export default defineConfig({
  plugins: [react()],
  build: {
    rollupOptions: {
      output: {
        manualChunks: {
          vendor: ["react", "react-dom"],
          ui: ["antd"],
          charts: ["echarts"],
        },
      },
    },
    chunkSizeWarningLimit: 1000,
    sourcemap: false,
  },
});
```

## 常见错误和边界案例

### 1. TypeScript类型错误
**问题**：`Type 'X' is not assignable to type 'Y'`
**解决**：检查类型定义是否匹配，使用泛型提高类型兼容性

### 2. 依赖版本冲突
**问题**：npm/pnpm install失败，peer dependency冲突
**解决**：使用`--legacy-peer-deps`或检查package.json版本范围

### 3. 构建产物过大
**问题**：vendor.js超过500KB，加载慢
**解决**：使用manualChunks代码分割，移除未使用的依赖，启用Tree Shaking

### 4. 流式响应断连
**问题**：SSE连接中断，AI回复不完整
**解决**：实现自动重连机制，保留已接收内容，展示断连提示

### 5. WebSocket内存泄漏
**问题**：组件卸载后WebSocket连接未关闭，内存持续增长
**解决**：在useEffect cleanup中关闭连接，使用useRef跟踪连接状态

### 6. 状态不同步
**问题**：多个组件读取同一状态，更新不同步
**解决**：使用统一状态管理（Zustand/Redux），避免多个数据源

### 7. 首屏白屏
**问题**：SPA首屏加载慢，用户看到白屏
**解决**：添加Loading骨架屏，使用SSR/SSG，优化代码分割

### 8. CORS跨域错误
**问题**：前端请求API报CORS错误
**解决**：配置开发服务器代理，后端设置Access-Control-Allow-Origin

## AI场景特殊处理

### AI响应不确定性展示
- 当AI置信度<0.7时，展示"不太确定"标识
- 提供知识来源链接，让用户验证
- 允许用户标记AI回复不准确

### 长时间等待优化
- AI模型调用可能耗时>10秒
- 展示预估等待时间
- 提供"稍后通知"选项

### 多语言界面
- 支持RTL（从右到左）语言（阿拉伯语、希伯来语）
- 字体大小适配不同语言（日文通常比英文大）
- 日期/时间/数字格式本地化

## 参考资源

- `references/architecture_patterns.md` - 前端架构模式参考
- `references/performance_optimization.md` - 性能优化指南
- `references/component_design.md` - 组件设计最佳实践
- `references/ai_ui_design.md` - AI界面设计指南（流式响应/对话UI/加载状态）

## 使用示例

**示例 1：前端架构设计**
输入：为我们的SaaS客服平台设计前端架构，需要支持工作台、管理后台、数据看板
输出：包含路由设计、状态管理方案、组件分层架构的完整方案

**示例 2：流式响应实现**
输入：前端需要实时展示GPT-4o的流式回复，用SSE实现
输出：包含useChatStream Hook的完整实现，支持断连重连和中止

**示例 3：性能优化**
输入：首屏加载时间超过5秒，帮我分析并优化
输出：包含代码分割、图片优化、缓存策略的完整优化方案

**示例 4：构建错误排查**
输入：Vite构建报错 "chunk too large"，怎么处理
输出：包含manualChunks配置、依赖分析、优化建议
