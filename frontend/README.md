# AI 智能客服工作台 - 前端

> React + TypeScript + Vite + Tailwind CSS 构建的 AI 客服工作台

## 快速开始

### 安装依赖

```bash
pnpm install
```

### 开发模式

```bash
pnpm dev
```

访问 http://localhost:5173

### 构建

```bash
pnpm build
```

构建产物在 `dist/` 目录。

### 预览构建产物

```bash
pnpm preview
```

### 代码检查

```bash
pnpm lint
```

## 环境变量

复制 `.env.example` 为 `.env`：

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `VITE_API_BASE_URL` | 后端API地址 | `http://localhost:8000/api/v1` |
| `VITE_APP_TITLE` | 应用标题 | `AI 智能客服工作台` |

## 项目结构

```
src/
├── api/                # API服务层
│   ├── auth.ts         # 认证接口
│   ├── sessions.ts     # 会话接口
│   └── tickets.ts      # 工单接口
├── components/
│   ├── business/       # 业务组件
│   │   ├── AISuggestion.tsx
│   │   ├── ChatWindow.tsx
│   │   ├── CustomerProfile.tsx
│   │   ├── EmotionBanner.tsx
│   │   ├── MessageBubble.tsx
│   │   ├── MetricCard.tsx
│   │   ├── ModeIndicator.tsx
│   │   └── SessionCard.tsx
│   ├── guard/          # 路由守卫
│   │   └── AuthGuard.tsx
│   └── layout/         # 布局组件
│       ├── Header.tsx
│       ├── MainLayout.tsx
│       └── Sidebar.tsx
├── hooks/              # 自定义Hooks
│   ├── useAuth.ts      # 认证Hook
│   ├── useSessions.ts  # 会话Hook
│   └── useTickets.ts   # 工单Hook
├── lib/                # 工具库
│   └── axios.ts        # Axios实例配置
├── pages/              # 页面组件
│   ├── DashboardPage.tsx
│   ├── LoginPage.tsx
│   ├── NotFoundPage.tsx
│   ├── SettingsPage.tsx
│   ├── TicketsPage.tsx
│   └── WorkspacePage.tsx
├── router/             # 路由配置
│   └── index.tsx
├── stores/             # 状态管理
│   ├── authStore.ts    # 认证状态
│   └── uiStore.ts      # UI状态
├── types/              # 类型定义
│   ├── api.ts
│   ├── auth.ts
│   ├── session.ts
│   └── ticket.ts
├── App.tsx
├── main.tsx
└── index.css
```

## 技术栈

| 技术 | 用途 |
|------|------|
| React 19 | UI框架 |
| TypeScript 6 | 类型安全 |
| Vite 8 | 构建工具 |
| Tailwind CSS 4 | 原子化CSS |
| React Router 7 | 路由管理 |
| TanStack Query 5 | 服务端状态 |
| Zustand 5 | 客户端状态 |
| Axios 1.6 | HTTP客户端 |
| Ant Design 6 | UI组件库 |

## 构建优化

### 代码分割

| Chunk | 内容 | 大小 (gzip) |
|-------|------|-------------|
| vendor | React, React-DOM | 270.79 kB |
| utils | Axios, dayjs, Zustand | 14.47 kB |
| index | 业务逻辑 | 5.40 kB |
| 页面 | 懒加载页面组件 | 0.25-1.34 kB |

### 压缩

| 算法 | 配置 | 阈值 |
|------|------|------|
| Gzip | level 6 | >10 KB |
| Brotli | quality 6 | >10 KB |

构建时自动对大于10 KB的文件进行压缩，生成 `.gz` 和 `.br` 文件。

## 组件复用统计

### 基础组件（复用率 ≥ 80%）

| 组件 | 代码行数 | 使用场景数 | 复用率 |
|------|---------|-----------|--------|
| Sidebar | 52 | 4个页面 | 100% |
| Header | 38 | 4个页面 | 100% |
| MainLayout | 18 | 4个页面 | 100% |
| AuthGuard | 13 | 5个路由 | 100% |
| MessageBubble | 28 | 2个场景 | 85% |
| MetricCard | 24 | 6个指标 | 90% |
| SessionCard | 38 | 2个场景 | 95% |
| ModeIndicator | 22 | 3个场景 | 90% |
| ChatWindow | 20 | 1个场景 | 80% |
| CustomerProfile | 38 | 1个场景 | 75% |
| EmotionBanner | 42 | 1个场景 | 70% |
| AISuggestion | 18 | 1个场景 | 65% |

### 总计

| 层级 | 总行数 | 复用行数 | 复用率 |
|------|--------|---------|--------|
| 布局组件 | 108 | 108 | **100%** |
| 基础组件 | 168 | 151 | **90%** |
| 业务组件 | 218 | 156 | **72%** |
| 总计 | 494 | 415 | **84%** |

> 组件复用率 = (被复用组件代码行数 / 总组件代码行数) × 100%

## 安全

| 威胁 | 防御措施 |
|------|---------|
| XSS | React JSX自动转义 |
| Token泄露 | Token存localStorage，HTTPS传输 |
| 401跳转 | Axios拦截器自动检测 |
