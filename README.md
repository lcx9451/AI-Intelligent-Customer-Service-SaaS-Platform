# AI智能客服SaaS平台

> **一款基于 Trae AI + Skills 一站式开发的企业级多语种AI智能客服系统**

[![Trae AI](https://img.shields.io/badge/Powered%20by-Trae%20AI-blue)](https://trae.ai)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-19.2.4-blue)](https://react.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-6.0.2-blue)](https://www.typescriptlang.org)
[![License](https://img.shields.io/badge/License-MIT-yellow)](./LICENSE)

---

## 📖 项目简介

本项目是一个**中型出海企业多语种AI智能客服SaaS平台**，通过 **Trae AI IDE** 调用专业技能（Skills）实现从需求分析到部署运维的全流程一站式开发。

### 核心特性

- 🌍 **多语种支持**：内置 i18n 国际化，支持13种语言实时翻译
- 🤖 **AI智能对话**：意图识别 + RAG知识检索 + 情感分析 + 人机协同
- 📊 **数据看板**：实时会话监控、情绪趋势分析、业务指标可视化
- 🔧 **工单管理**：自动分类/分配/升级、SLA监控、模板化话术
- 👥 **客户画像**：标签管理、RFM分层、行为分析
- 📝 **知识库**：文档解析、向量检索、RAG增强生成
- 🔒 **合规安全**：JWT RS256 认证、RBAC 权限、审计日志、GDPR/CCPA 合规
- 🚀 **弹性扩展**：模块化单体架构，支持平滑演进至微服务

---

## 🛠️ 技术栈

### 后端

| 技术 | 版本 | 用途 |
|------|------|------|
| Python | 3.12+ | 开发语言 |
| FastAPI | 0.109+ | Web框架 + OpenAPI文档 |
| SQLAlchemy | 2.0+ | 异步ORM |
| PostgreSQL | 16+ | 主数据库 |
| Redis | 7+ | 缓存/会话/限流 |
| Kafka | 3.6+ | 消息队列 |
| Milvus | 2.4+ | 向量数据库 |
| PyJWT + passlib | 2.8+ / 1.7+ | JWT认证 + 密码加密 |

### 前端

| 技术 | 版本 | 用途 |
|------|------|------|
| React | 19.2+ | UI框架 |
| TypeScript | 6.0+ | 类型安全 |
| Vite | 8.0+ | 构建工具 |
| Ant Design | 6.3+ | UI组件库 |
| Zustand | 5.0+ | 状态管理 |
| TanStack Query | 5.99+ | 服务端状态管理 |
| Axios | 1.15+ | HTTP客户端 |
| i18next | 26.0+ | 国际化 |
| ECharts | 6.0+ | 数据可视化 |

---

## 🏗️ 架构设计

### 整体架构

```
┌─────────────────────────────────────────────────────────┐
│                    应用层（前端）                         │
│   客服工作台 │ 管理后台 │ 数据看板 │ 开放API               │
└────────────────────────┬────────────────────────────────┘
                         │ HTTPS + REST/WebSocket/SSE
┌────────────────────────▼────────────────────────────────┐
│                    服务层（后端）                         │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐  │
│  │ 认证模块 │ │ 会话管理 │ │ AI对话   │ │ 工单管理 │  │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘  │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐  │
│  │ 客户画像 │ │ 知识库   │ │ 翻译服务 │ │ 情绪服务 │  │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘  │
│  ┌──────────┐ ┌──────────┐                             │
│  │ 营销服务 │ │ 合规服务 │                             │
│  └──────────┘ └──────────┘                             │
└────────────────────────┬────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────┐
│                    数据层                                 │
│   PostgreSQL │ Redis │ Kafka │ Milvus │ MinIO           │
└─────────────────────────────────────────────────────────┘
```

### 架构演进路线

```
Phase 1-2 (M1-M6): 模块化单体架构
├── Python FastAPI 单体应用
├── 9个模块清晰边界
├── 单Region部署
└── 团队15-25人运维

Phase 3 (M7-M12): 微服务拆分
├── 拆分会话管理、AI模型服务
├── 引入 Service Mesh
├── 三Region部署（EU/US/AP）
└── 团队25-35人运维

Phase 4 (M13-M18): 事件驱动微服务
├── 全服务事件驱动化
├── CQRS模式
├── 数据飞轮自动化
└── 团队35-50人运维
```

---

## 📁 项目结构

```
AI-Customer-Service-SaaS/
├── 📂 backend/                    # 后端服务
│   ├── app/
│   │   ├── api/v1/               # RESTful API路由
│   │   ├── core/                 # 核心配置与安全
│   │   ├── db/                   # 数据库连接
│   │   ├── models/               # SQLAlchemy数据模型
│   │   ├── schemas/              # Pydantic验证模型
│   │   ├── services/             # 业务逻辑层
│   │   ├── workers/              # 异步任务处理
│   │   ├── middleware/           # 中间件
│   │   ├── integrations/         # 外部服务集成
│   │   └── main.py               # FastAPI应用入口
│   ├── alembic/                  # 数据库迁移
│   └── tests/                    # 测试用例
│
├── 📂 frontend/                   # 前端应用
│   └── src/
│       ├── api/                  # API调用层
│       ├── components/           # 组件库
│       │   ├── business/         # 业务组件
│       │   ├── layout/           # 布局组件
│       │   └── guard/            # 路由守卫
│       ├── hooks/                # 自定义Hooks
│       ├── pages/                # 页面组件
│       ├── router/               # 路由配置
│       ├── stores/               # Zustand状态管理
│       ├── types/                # TypeScript类型
│       ├── lib/                  # 工具库
│       ├── i18n/                 # 国际化配置
│       └── main.tsx              # 应用入口
│
├── 📂 docs/                      # 文档目录
│   ├── reference/                # 参考文档
│   ├── tutorials/                # 教程文档
│   └── architecture/             # 架构文档
│
├── 📄 docker-compose.yml         # 容器编排
├── 📄 .trae/                     # Trae AI配置
└── 📄 README.md                  # 项目说明（本文件）
```

---

## 🚀 快速开始

### 环境要求

- Python 3.12+
- Node.js 18+
- PostgreSQL 16+（可选，本地开发自动使用SQLite）
- Docker & Docker Compose（可选，完整环境一键启动）

### 方式一：本地开发（自动适配）

系统会自动检测环境并切换配置：
- **本地环境**：SQLite + 内存Redis/Kafka → 零依赖启动
- **服务器环境**：PostgreSQL + Redis + Kafka → 完整性能

#### 1. 启动后端

```bash
# 进入后端目录
cd backend

# 安装依赖
pip install -r requirements.txt

# 设置环境变量（可选，系统自动检测）
cp .env.example .env

# 启动开发服务器
uvicorn app.main:app --reload --port 8000
```

#### 2. 启动前端

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

#### 3. 访问应用

- 前端应用：http://localhost:5173
- 后端API文档：http://localhost:8000/docs
- 默认登录账号：`admin@example.com` / `admin123`

### 方式二：Docker 完整环境

```bash
# 一键启动所有服务（PostgreSQL + Redis + Kafka + Milvus）
docker-compose up -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f
```

---

## 🎯 Trae Skills 开发模式

本项目是 **Trae AI IDE** 结合专业 Skills 一站式开发的典范，通过调用不同领域的专家级技能，实现从需求到交付的全流程自动化。

### Skills 调用流程

```mermaid
graph TD
    A[产品创意] --> B{market-requirements-analyzer}
    B --> C[市场调研与竞品分析]
    C --> D[MRD文档]
    
    D --> E{ai-product-manager}
    E --> F[产品策略与功能设计]
    F --> G[PRD文档 + 产品路线图]
    
    G --> H{architect}
    H --> I[系统架构设计]
    I --> J[技术选型 + ADR文档]
    
    J --> K{backend-engineer}
    K --> L[后端功能规划]
    L --> M[API开发 + 数据库设计]
    
    J --> N{frontend-engineer}
    N --> O[前端页面规划]
    O --> P[组件开发 + 页面实现]
    
    M --> Q{ai-test-engineer}
    P --> Q
    Q --> R[测试策略 + 自动化测试]
    
    R --> S{ops-engineer}
    S --> T[CI/CD + 容器化部署]
    T --> U[监控体系 + 运维手册]
    
    U --> V[产品上线]
```

### 核心 Skills 职责

| Skill | 职责 | 输出物 |
|-------|------|--------|
| `market-requirements-analyzer` | 市场调研、竞品分析、需求洞察 | MRD文档、市场机会评估 |
| `ai-product-manager` | 产品策略、功能设计、路线图规划 | PRD文档、产品路线图 |
| `architect` | 系统架构、技术选型、架构决策 | 架构设计文档、ADR |
| `backend-engineer` | 后端开发、API设计、数据库建模 | 后端代码、接口文档 |
| `frontend-engineer` | 前端架构、组件开发、用户体验 | 前端代码、组件库 |
| `ai-test-engineer` | 测试策略、质量保障、自动化测试 | 测试用例、覆盖率报告 |
| `ops-engineer` | 基础设施、CI/CD、监控部署 | 部署文档、运维手册 |
| `documentation-specialist` | 技术文档、API文档、用户手册 | 完整文档体系 |
| `industry-expert` | 行业分析、出海策略、合规指导 | 行业研究报告 |
| `user-researcher` | 用户研究、体验优化、需求验证 | 用户画像、调研报告 |

### Skills 协同优势

| 优势维度 | 说明 |
|---------|------|
| **专业性** | 每个Skill都是领域专家，提供行业最佳实践 |
| **一致性** | Skills间共享架构与规范，确保技术栈统一 |
| **高效性** | 并行开发，减少人工沟通成本 |
| **可追溯** | 每个决策都有文档记录，便于后续维护 |
| **可扩展** | 新增功能只需调用对应Skill，无需重构 |

---

## 🔑 核心功能模块

### 1. AI智能对话

```
用户消息 → 意图识别 → 情感分析 → 知识检索 → 模型生成 → 置信度评估 → 人机协同决策
```

**功能清单**：
- 🧠 意图识别（多模型路由）
- 😊 情感分析（实时情绪检测）
- 📚 RAG知识检索（Milvus向量库）
- 🔄 打字机效果（SSE流式响应）
- 👤 人机协同（低置信度自动转人工）
- 🌐 多语言实时翻译

### 2. 会话管理

- 💬 多通道会话（Web/App/WhatsApp/邮件）
- 🔄 会话状态机（待处理/处理中/已解决/已关闭）
- 📋 会话分配（自动/手动/轮询）
- 🏷️ 会话标签与分类
- 📊 会话统计与报表

### 3. 工单管理

- 🎫 工单CRUD与生命周期
- 🤖 自动分类与分配
- ⏱️ SLA监控与告警
- 📝 话术模板（多语言/文化适配）
- 🔗 工单与会话关联

### 4. 客户画像

- 👤 客户信息管理
- 🏷️ 动态标签系统
- 📊 RFM客户分层
- 📈 行为轨迹分析
- 🎯 精准营销支持

### 5. 知识库

- 📄 文档导入与解析
- 🔍 向量检索（RAG）
- 🌐 多语言知识库
- 📊 使用统计与优化
- 🔄 知识版本管理

### 6. 合规安全

- 🔐 JWT RS256 认证
- 👮 RBAC 权限控制
- 📝 审计日志（不可篡改）
- 🔒 数据加密（传输+存储）
- 🌍 GDPR/CCPA 合规

---

## 📊 行业最佳实践

本项目严格遵循行业最佳实践，涵盖架构、编码、测试、部署全流程：

### 架构最佳实践

- ✅ **模块化单体起步**：降低初期复杂度，为微服务拆分预留接口
- ✅ **依赖注入**：ServiceContainer 提升可测试性
- ✅ **事务管理**：服务层统一事务，避免跨层事务泄露
- ✅ **统一错误处理**：全局异常中间件 + 标准化错误码
- ✅ **集中日志系统**：结构化日志 + 彩色输出 + 上下文追踪

### 编码最佳实践

- ✅ **契约先行**：OpenAPI 3.0 驱动接口设计
- ✅ **类型安全**：Pydantic + TypeScript 全链路类型检查
- ✅ **分层架构**：API → Service → Model 清晰边界
- ✅ **中文注释**：所有代码包含详细中文注释
- ✅ **环境自适应**：自动检测本地/服务器环境

### 安全最佳实践

- ✅ **JWT RS256**：非对称加密，支持分布式验证
- ✅ **HTTP-Only Cookie**：防XSS攻击
- ✅ **密码安全**：bcrypt + 盐值 + 强度校验
- ✅ **限流防刷**：滑动窗口 + IP/用户维度限流
- ✅ **审计追踪**：关键操作全记录，不可篡改

### 数据库最佳实践

- ✅ **异步ORM**：SQLAlchemy 2.0 async
- ✅ **跨数据库兼容**：SQLite（开发）/ PostgreSQL（生产）无缝切换
- ✅ **类型适配器**：UUID/JSONB/ENUM 多数据库兼容
- ✅ **索引优化**：高频查询字段自动索引
- ✅ **迁移管理**：Alembic 版本化数据库变更

---

## 🔧 开发指南

### 代码规范

#### 后端

```python
# 服务层示例：依赖注入 + 事务管理
class ChatService:
    """AI对话服务。
    
    职责：
    - 意图识别
    - 情感分析
    - RAG知识检索
    - 人机协同决策
    """
    
    def __init__(self, db: AsyncSession, ai_service: AIService):
        self.db = db
        self.ai_service = ai_service
    
    async def send_message(self, session_id: str, content: str, tenant_id: str):
        """发送消息并获取AI回复。
        
        Args:
            session_id: 会话ID
            content: 消息内容
            tenant_id: 租户ID
            
        Returns:
            AI回复消息对象
        """
        async with self.db.begin():
            # 1. 保存用户消息
            user_message = await self._save_message(...)
            
            # 2. 意图识别
            intent = await self.ai_service.recognize_intent(content)
            
            # 3. 情感分析
            sentiment = await self.ai_service.analyze_sentiment(content)
            
            # 4. 知识检索
            knowledge = await self.ai_service.search_knowledge(content)
            
            # 5. 生成回复
            response = await self._generate_response(...)
            
            return response
```

#### 前端

```typescript
// API层示例：类型安全 + 错误处理
interface ChatMessage {
  id: string;
  content: string;
  role: 'user' | 'assistant';
  timestamp: string;
  sentiment?: SentimentResult;
}

export async function sendChatMessage(
  sessionId: string,
  content: string
): Promise<ChatMessage> {
  const response = await axios.post(`/api/v1/chat/${sessionId}/messages`, {
    content,
  });
  return response.data;
}
```

### 添加新功能

1. **定义接口**：在 `schemas/` 中定义 Pydantic 模型
2. **实现服务**：在 `services/` 中实现业务逻辑
3. **创建路由**：在 `api/v1/` 中创建 API 端点
4. **注册路由**：在 `core/router.py` 中注册
5. **编写测试**：在 `tests/` 中添加测试用例
6. **更新文档**：在 `docs/` 中更新相关文档

---

## 🧪 测试

### 运行测试

```bash
cd backend

# 运行所有测试
pytest

# 运行特定模块测试
pytest tests/test_auth.py -v

# 生成覆盖率报告
pytest --cov=app --cov-report=html
```

### 测试策略

| 测试类型 | 工具 | 覆盖率要求 |
|---------|------|-----------|
| 单元测试 | pytest | 核心模块 ≥80% |
| 集成测试 | pytest + httpx | API层 ≥70% |
| E2E测试 | Playwright | 关键流程 100% |
| 性能测试 | locust | P99延迟 <3秒 |
| 安全测试 | bandit | 0高危漏洞 |

---

## 📈 监控与运维

### 监控指标

- 📊 **应用指标**：QPS、延迟、错误率、会话数
- 💻 **系统指标**：CPU、内存、磁盘、网络
- 🗄️ **数据库指标**：连接数、查询延迟、慢查询
- 🤖 **AI指标**：模型响应时间、置信度分布、转人工率

### 日志管理

```bash
# 查看应用日志
docker-compose logs -f app

# 查看数据库日志
docker-compose logs -f postgres

# 查看AI服务日志
docker-compose logs -f ai-service
```

### 备份与恢复

```bash
# 数据库备份
docker exec postgres pg_dump -U postgres ai_customer_service > backup.sql

# 数据库恢复
docker exec -i postgres psql -U postgres ai_customer_service < backup.sql
```

---

## 📚 文档

完整文档体系位于 `docs/` 目录：

| 文档 | 路径 | 说明 |
|------|------|------|
| 产品策略 | `docs/2.1 产品策略规划文档.md` | 产品定位、目标市场、路线图 |
| PRD文档 | `docs/2.2 产品需求文档（PRD）.md` | 功能需求、用户故事、验收标准 |
| 架构设计 | `docs/3.1 系统架构设计文档.md` | 系统架构、技术选型、容错设计 |
| ADR文档 | `docs/3.2 ADR文档合集.md` | 架构决策记录 |
| 协作规范 | `docs/3.3 前后端协作规范.md` | 接口规范、编码规范、Git工作流 |
| 后端规划 | `docs/4.1 后端功能规划.md` | 模块设计、接口规划、数据库设计 |
| 前端规划 | `docs/4.2 前端页面功能规划.md` | 页面设计、组件规划、状态管理 |
| 测试策略 | `docs/5.1 测试策略文档.md` | 测试类型、覆盖率要求、自动化方案 |
| 部署文档 | `docs/6.1 部署文档.md` | 基础设施、CI/CD、K8s部署 |
| 运维手册 | `docs/6.2 运维监控手册.md` | 监控告警、日志管理、故障处理 |

---

## 🤝 贡献指南

欢迎贡献代码、报告问题或提出改进建议！

### 贡献流程

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

### 提交规范

遵循 [Conventional Commits](https://www.conventionalcommits.org/) 规范：

```
<type>(<scope>): <description>

[optional body]

[optional footer(s)]
```

**Type 类型**：
- `feat`: 新功能
- `fix`: 修复bug
- `docs`: 文档更新
- `style`: 代码格式调整
- `refactor`: 代码重构
- `test`: 测试相关
- `chore`: 构建/工具链调整

---

## 📄 许可证

本项目采用 [MIT 许可证](./LICENSE)。

---

## 📞 联系我们

- 📧 Email: support@ai-customer-service.com
- 💬 讨论区: [GitHub Discussions](https://github.com/your-org/ai-customer-service/discussions)
- 🐛 问题反馈: [GitHub Issues](https://github.com/your-org/ai-customer-service/issues)

---

## 🙏 致谢

感谢以下开源项目：

- [FastAPI](https://fastapi.tiangolo.com/) - 高性能Web框架
- [React](https://react.dev/) - 用户界面库
- [Ant Design](https://ant.design/) - 企业级UI组件库
- [SQLAlchemy](https://www.sqlalchemy.org/) - Python ORM
- [Trae AI](https://trae.ai/) - AI驱动的开发环境

---

<p align="center">
  <strong>⭐ 如果这个项目对你有帮助，请给一个 Star！</strong>
</p>
