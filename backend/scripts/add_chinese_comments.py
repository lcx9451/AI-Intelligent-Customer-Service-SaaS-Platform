"""批量为后端所有 Python 文件添加详细的中文注释。

此脚本会：
1. 为每个文件添加模块级文档字符串
2. 转换常见英文注释为中文
3. 为关键函数添加参数/返回值注释
4. 保持代码逻辑不变，仅添加注释
"""

import os
import re
from pathlib import Path

BACKEND_APP_DIR = os.path.join(os.path.dirname(__file__), "..", "app")

# 各模块的中文文档字符串模板
MODULE_DOCS = {
    # ===== core/ 核心模块 =====
    "config.py": '''"""配置管理模块。

提供应用配置的环境感知加载：
- 本地开发：使用 SQLite + Mock 服务
- 生产环境：使用 PostgreSQL + 真实服务
- 自动识别部署模式并切换配置

配置项包括：
- 数据库连接（SQLite/PostgreSQL）
- Redis 连接
- Kafka 连接
- Milvus 向量数据库
- AI 模型配置（Qwen/OpenAI/Anthropic）
- JWT 认证配置
- CORS 跨域配置
''',
    
    "security.py": '''"""安全工具模块。

提供 JWT RS256 令牌签发/验证和密码哈希功能：
- RSA 密钥对管理（支持密钥轮换）
- 访问令牌（短时效，默认 1 小时）
- 刷新令牌（长时效，默认 30 天）
- bcrypt 密码加密

安全特性：
- 密钥文件权限校验（仅所有者可读写）
- 开发环境自动生成密钥对
- 生产环境从文件加载密钥对
- 密钥轮换机制（带备份）
''',
    
    "errors.py": '''"""错误码和异常定义。

提供统一的错误处理机制：
- ErrorCode：枚举所有业务错误码
- AppException：应用级异常类
- register_exception_handlers：注册全局异常处理器

错误码分类：
- 1xxx：认证授权错误
- 2xxx：资源操作错误
- 3xxx：AI 服务错误
- 4xxx：业务逻辑错误
- 5xxx：系统错误
''',
    
    "dependencies.py": '''"""依赖注入基础设施。

提供服务容器和依赖获取：
- ServiceContainer：服务注册和懒加载
- get_service：FastAPI 依赖注入函数

使用示例：
    from app.core.dependencies import ServiceContainer, get_service
    from app.services.chat_service import ChatService
    
    # 注册服务
    container = ServiceContainer()
    container.register(ChatService, ChatService())
    
    # 获取服务（FastAPI 依赖注入）
    @router.get("/chat")
    async def chat(service: ChatService = Depends(get_service(ChatService))):
        ...
''',
    
    "logging.py": '''"""日志配置工具。

提供统一的日志格式和颜色输出：
- LogFormatter：自定义日志格式器
- setup_logging：全局日志初始化
- get_logger：获取 logger 实例

日志格式：
    [INFO    ] [chat_service:45] Session created successfully
    [ERROR   ] [auth_service:120] Login failed: invalid credentials

颜色方案：
    DEBUG   → 青色
    INFO    → 绿色
    WARNING → 黄色
    ERROR   → 红色
    CRITICAL→ 紫色
''',
    
    "router.py": '''"""路由注册器。

统一管理所有 API 路由的注册：
- RouteRegistry：链式路由注册
- build：构建聚合后的 APIRouter

使用示例：
    from app.core.router import RouteRegistry
    from app.api.v1 import auth, sessions
    
    api_router = (
        RouteRegistry()
        .add(auth.router, prefix="/auth", tags=["认证"])
        .add(sessions.router, prefix="/sessions", tags=["会话"])
        .build()
    )
''',
    
    "rate_limiter.py": '''"""限流器模块。

提供基于令牌桶算法的限流：
- TokenBucket：令牌桶实现
- 支持 IP 级别限流
- 支持用户级别限流

限流配置：
- 令牌生成速率（默认 10 个/秒）
- 最大令牌数（默认 100 个）
- 限流响应（HTTP 429）
''',
    
    "compliance.py": '''"""合规模块。

提供数据合规检查和审计：
- GDPR 合规检查
- 数据脱敏
- 审计日志记录
''',
    
    # ===== db/ 数据库模块 =====
    "session.py": '''"""数据库会话管理。

提供异步 SQLAlchemy 引擎和会话工厂：
- 自动识别 SQLite/PostgreSQL
- 连接池配置（预检查、回收）
- 异步会话工厂（get_db）
- 数据库初始化（init_db）

会话生命周期：
1. 请求开始时创建会话
2. 请求处理中使用会话
3. 请求结束时提交/回滚
4. 会话关闭
''',
    
    "redis.py": '''"""Redis 客户端管理。

提供 Redis 连接和 Mock 降级：
- get_redis：获取 Redis 客户端
- is_redis_available：检查连接状态
- MockRedis：内存模拟（本地开发）

降级策略：
- 本地开发：使用 MockRedis（内存字典）
- 生产环境：连接真实 Redis
- 自动检测连接可用性
''',
    
    "types.py": '''"""跨数据库类型适配器。

提供 SQLite 和 PostgreSQL 的类型兼容：
- DbUUID：UUID 类型适配（SQLite 用 CHAR(36)，PostgreSQL 用 UUID）
- DbJSON：JSON 类型适配（SQLite 用 TEXT，PostgreSQL 用 JSONB）
- DbEnum：枚举类型适配（SQLite 用 VARCHAR，PostgreSQL 用 ENUM）
- DbARRAY：数组类型适配（SQLite 用 TEXT+JSON，PostgreSQL 用 ARRAY）

使用方式：
    from app.db.types import DbUUID, DbJSON, DbEnum
    
    class MyModel(Base):
        id = mapped_column(DbUUID, primary_key=True)
        data = mapped_column(DbJSON)
        status = mapped_column(DbEnum(MyStatus))
''',
    
    # ===== middleware/ 中间件模块 =====
    "auth.py": '''"""认证中间件。

提供 JWT 令牌验证和用户上下文：
- get_current_user：获取当前用户
- CurrentUser：用户上下文数据类

认证方式：
1. Cookie-first：优先从 Cookie 读取 access_token
2. Bearer fallback：Cookie 无效时从 Authorization 头读取
3. WebSocket：从 query 参数读取 token

令牌验证流程：
1. 从请求中提取 token
2. 解码并验证 JWT 签名
3. 查询用户信息
4. 返回 CurrentUser 上下文
''',
    
    "audit.py": '''"""审计日志中间件。

记录关键操作到数据库：
- 创建/更新/删除操作
- 用户行为追踪
- 合规审计支持

审计字段：
- 用户 ID
- 操作类型（CRUD）
- 目标资源
- 请求路径
- 操作时间
- IP 地址
''',
    
    "rate_limit.py": '''"""限流中间件。

防止接口被滥用：
- 基于 IP 的限流
- 基于用户的限流
- 滑动窗口算法

限流配置：
- 默认：100 次/分钟
- 认证用户：200 次/分钟
- 超限响应：HTTP 429
''',
    
    # ===== models/ 数据模型模块 =====
    "base.py": '''"""基础模型定义。

提供所有模型的基类：
- Base：SQLAlchemy 声明式基类
- AuditMixin：审计字段混入（created_at, updated_at, tenant_id, is_deleted）
- TimestampMixin：时间戳混入（created_at, updated_at）

使用方式：
    class MyModel(Base, AuditMixin):
        __tablename__ = "my_models"
        name = mapped_column(String(100))
''',
    
    "user.py": '''"""用户模型。

定义系统用户表结构：
- email：邮箱（唯一）
- hashed_password：bcrypt 加密密码
- role：用户角色（super_admin/admin/agent/viewer）
- is_active：是否激活
- tenant_id：租户 ID（多租户）

继承：Base + AuditMixin
''',
    
    "session.py": '''"""会话模型。

定义客服会话表结构：
- customer_id：客户 ID
- status：会话状态（active/closed/transferred）
- channel：渠道（web/whatsapp/facebook/email）
- language：语言（ISO 639-1 代码）
- mode：模式（auto/manual）
- agent_id：代理 ID（人工客服）
- priority：优先级（0-100）

继承：Base + AuditMixin
''',
    
    "message.py": '''"""消息模型。

定义会话消息表结构：
- session_id：会话 ID
- sender_type：发送者类型（customer/ai/human）
- content：消息内容
- language：语言
- ai_intent：AI 识别的意图
- ai_confidence：AI 置信度（0-100）
- sentiment：情感分析结果

继承：Base + AuditMixin
''',
    
    "ticket.py": '''"""工单模型。

定义客服工单表结构：
- ticket_number：工单编号
- session_id：关联会话
- customer_id：客户 ID
- title：工单标题
- description：问题描述
- priority：优先级（p0/p1/p2/p3）
- status：状态（open/in_progress/resolved/closed）
- assigned_to：分配给的客服

继承：Base + AuditMixin
''',
    
    "customer.py": '''"""客户模型。

定义客户表结构：
- external_id：外部系统客户 ID
- name：客户名称
- email：邮箱
- phone：电话
- language：首选语言
- timezone：时区
- tags：标签（JSON）
- total_sessions：总会话数
- total_tickets：总工单数

继承：Base + AuditMixin
''',
    
    "template.py": '''"""模板模型。

定义话术模板表结构：
- name：模板名称
- content：模板内容
- intent：适用意图
- language：语言
- culture：文化背景
- channel：适用渠道
- variables：模板变量（JSON）

继承：Base + AuditMixin
''',
    
    "prompt.py": '''"""提示词模型。

定义 AI 提示词模板表结构：
- name：提示词名称
- content：提示词内容
- model：适用模型
- temperature：温度参数
- max_tokens：最大 token 数
- system_prompt：系统提示词

继承：Base + AuditMixin
''',
    
    "audit_log.py": '''"""审计日志模型。

定义审计日志表结构：
- user_id：操作用户
- action：操作类型
- resource：目标资源
- details：操作详情（JSON）
- ip_address：IP 地址

继承：Base + AuditMixin
''',
    
    "api_key.py": '''"""API 密钥模型。

定义开放 API 密钥表结构：
- key_hash：密钥哈希
- name：密钥名称
- expires_at：过期时间
- permissions：权限（JSON）
- rate_limit：限流配置
- last_used_at：最后使用时间

继承：Base + AuditMixin
''',
    
    "marketing.py": '''"""营销模型。

定义营销规则和推荐表结构：
- name：规则名称
- type：规则类型（product_recommendation/discount/coupon）
- conditions：触发条件（JSON）
- actions：执行动作（JSON）
- active：是否启用

继承：Base + AuditMixin
''',
    
    "knowledge.py": '''"""知识模型。

定义知识库文档表结构：
- title：文档标题
- content：文档内容
- category：分类
- language：语言
- tags：标签（JSON）
- embedding：向量嵌入（用于相似度检索）

继承：Base + AuditMixin
''',
    
    "notification.py": '''"""通知模型。

定义通知表结构：
- user_id：接收用户
- type：通知类型（email/sms/webhook）
- title：通知标题
- content：通知内容
- status：状态（pending/sent/failed）
- metadata：元数据（JSON）

继承：Base + AuditMixin
''',
    
    "customer_profile.py": '''"""客户画像模型。

定义客户画像表结构：
- customer_id：客户 ID
- summary：客户摘要
- tags：标签（JSON）
- preferred_language：首选语言
- value_tier：价值等级（high/medium/low）
- interaction_count：互动次数
- last_interaction：最后互动时间

继承：Base + AuditMixin
''',
    
    # ===== services/ 服务层模块 =====
    "session_service.py": '''"""会话管理服务。

处理会话生命周期管理：
- 创建会话
- 更新会话状态
- 关闭会话
- 分配人工客服
- 自动/手动模式切换
- SLA 计时器
''',
    
    "ticket_service.py": '''"""工单管理服务。

处理工单 CRUD 操作：
- 创建工单
- 更新工单状态
- 分配工单
- 关闭工单
- 工单统计
''',
    
    "customer_service.py": '''"""客户服务。

处理客户管理：
- 创建客户
- 更新客户信息
- 客户标签
- 客户搜索
''',
    
    "knowledge_service.py": '''"""知识服务。

处理知识库检索（RAG）：
- 向量化存储（Milvus）
- 语义搜索
- 关键词搜索
- 混合搜索
- 内存降级（本地开发）
''',
    
    "translation_service.py": '''"""翻译服务。

处理多语言翻译：
- 文本翻译
- 翻译缓存（Redis）
- 语言检测
''',
    
    "sentiment_service.py": '''"""情感分析服务。

处理消息情感分析：
- 情感识别（满意/中性/不满/愤怒）
- 情感强度评分（0-100）
- 关键词提取
''',
    
    "marketing_service.py": '''"""营销服务。

处理营销推荐：
- 产品推荐
- 优惠推荐
- 营销活动
''',
    
    "compliance_service.py": '''"""合规服务。

处理数据合规：
- GDPR 合规检查
- 数据脱敏
- 审计日志
''',
    
    "notification_service.py": '''"""通知服务。

处理多渠道通知：
- 邮件通知
- 短信通知
- Webhook 推送
- 站内通知
''',
    
    "chat_service.py": '''"""AI 聊天服务。

处理完整的 AI 对话流程：
1. 获取或创建会话
2. 保存用户消息
3. 情感分析
4. 意图识别
5. 知识库检索（RAG）
6. AI 回复生成
7. 置信度检查
8. 自动转人工（低置信度/负面情绪）
9. 保存 AI 回复
10. 返回响应

支持流式响应（SSE）。
''',
    
    "ai_service.py": '''"""AI 服务。

处理 AI 模型调用：
- 意图识别
- 对话生成
- 情感分析
- 客户画像生成
- 工单分类
- 翻译
- 图片分析（视觉模型）
- 语音转录
- 文档解析

支持多模型路由：
- 主模型：Qwen
- 备用模型：Qwen Turbo
- 降级：规则引擎
''',
    
    "auth_service.py": '''"""认证服务。

处理用户认证：
- 用户注册
- 用户登录（JWT 令牌签发）
- 令牌刷新
- 密码修改
- 用户信息管理
''',
    
    "customer_profile_service.py": '''"""客户画像服务。

处理客户画像生成和更新：
- 从会话历史生成画像
- 行为数据分析
- 画像更新
''',
    
    "dashboard_service.py": '''"""仪表盘服务。

处理数据看板统计：
- 会话统计
- 工单统计
- AI 性能指标
- 客户满意度
''',
    
    "model_router.py": '''"""模型路由器服务。

处理 AI 模型选择：
- 按场景选择最优模型
- 按成本选择模型
- 灰度发布
- 模型健康检查
''',
    
    "cache_service.py": '''"""缓存服务。

提供 Redis 缓存封装：
- 缓存读写
- 缓存过期
- 缓存键管理
''',
    
    "channel_service.py": '''"""渠道服务。

处理渠道管理：
- 渠道配置
- 渠道状态
- 渠道统计
''',
    
    "message_service.py": '''"""消息服务。

处理消息管理：
- 消息保存
- 消息检索
- 消息统计
''',
    
    "ocr_service.py": '''"""OCR 服务。

处理图片文字识别：
- 图片 OCR
- 文字提取
- 格式识别
''',
    
    "prompt_service.py": '''"""提示词服务。

处理 AI 提示词管理：
- 提示词 CRUD
- 提示词版本
- 提示词测试
''',
    
    "video_analysis_service.py": '''"""视频分析服务。

处理视频内容分析：
- 视频帧提取
- 内容分析
- 文字提取
''',
    
    "api_key_service.py": '''"""API 密钥服务。

处理开放 API 密钥管理：
- 密钥生成
- 密钥验证
- 密钥限流
- 密钥统计
''',
    
    "sla_service.py": '''"""SLA 服务。

处理服务水平协议：
- SLA 规则管理
- SLA 计时
- SLA 告警
''',
    
    # ===== api/ API 路由模块 =====
    "auth.py": '''"""认证 API 路由。

端点：
- POST /auth/register - 用户注册
- POST /auth/login - 用户登录
- POST /auth/refresh - 刷新令牌
- GET /auth/me - 获取当前用户信息
- PUT /auth/me - 更新当前用户信息
- PUT /auth/password - 修改密码
''',
    
    "sessions.py": '''"""会话 API 路由。

端点：
- POST /sessions - 创建会话
- GET /sessions - 获取会话列表
- GET /sessions/{id} - 获取会话详情
- PUT /sessions/{id} - 更新会话
- POST /sessions/{id}/close - 关闭会话
''',
    
    "tickets.py": '''"""工单 API 路由。

端点：
- POST /tickets - 创建工单
- GET /tickets - 获取工单列表
- GET /tickets/{id} - 获取工单详情
- PUT /tickets/{id} - 更新工单
''',
    
    "customers.py": '''"""客户 API 路由。

端点：
- POST /customers - 创建客户
- GET /customers - 获取客户列表
- GET /customers/{id} - 获取客户详情
- PUT /customers/{id} - 更新客户
''',
    
    "ai.py": '''"""AI API 路由。

端点：
- POST /ai/intent - 意图识别
- POST /ai/reply - 生成回复
- POST /ai/sentiment - 情感分析
''',
    
    "chat.py": '''"""AI 聊天 API 路由。

端点：
- POST /chat - 完整对话（返回完整响应）
- POST /chat/stream - 流式对话（SSE）
- GET /chat/{session_id}/history - 获取聊天记录
''',
    
    "knowledge.py": '''"""知识库 API 路由。

端点：
- POST /knowledge - 添加知识
- GET /knowledge - 搜索知识
- GET /knowledge/{id} - 获取知识详情
- PUT /knowledge/{id} - 更新知识
- DELETE /knowledge/{id} - 删除知识
''',
    
    "dashboard.py": '''"""仪表盘 API 路由。

端点：
- GET /dashboard/overview - 获取总览数据
- GET /dashboard/sessions - 获取会话统计
- GET /dashboard/tickets - 获取工单统计
''',
    
    "notifications.py": '''"""通知 API 路由。

端点：
- POST /notifications - 发送通知
- GET /notifications - 获取通知列表
- GET /notifications/{id} - 获取通知详情
- PUT /notifications/{id}/read - 标记已读
''',
    
    "model_router.py": '''"""模型路由器 API 路由。

端点：
- GET /model-router/models - 获取可用模型列表
- POST /model-router/configure - 配置模型路由
''',
    
    "customer_profiles.py": '''"""客户画像 API 路由。

端点：
- GET /customer-profiles/{id} - 获取客户画像
- POST /customer-profiles/{id}/update - 更新客户画像
''',
    
    "channels.py": '''"""渠道 API 路由。

端点：
- POST /channels - 添加渠道
- GET /channels - 获取渠道列表
- GET /channels/{id} - 获取渠道详情
- PUT /channels/{id} - 更新渠道
''',
    
    "templates.py": '''"""模板 API 路由。

端点：
- POST /templates - 创建模板
- GET /templates - 获取模板列表
- GET /templates/{id} - 获取模板详情
- PUT /templates/{id} - 更新模板
''',
    
    "prompts.py": '''"""提示词 API 路由。

端点：
- POST /prompts - 创建提示词
- GET /prompts - 获取提示词列表
- GET /prompts/{id} - 获取提示词详情
- PUT /prompts/{id} - 更新提示词
''',
    
    "sentiment.py": '''"""情感分析 API 路由。

端点：
- POST /sentiment/analyze - 情感分析
''',
    
    "compliance.py": '''"""合规 API 路由。

端点：
- GET /compliance/settings - 获取合规设置
- PUT /compliance/settings - 更新合规设置
''',
    
    "api_keys.py": '''"""API 密钥 API 路由。

端点：
- POST /api-keys - 创建密钥
- GET /api-keys - 获取密钥列表
- DELETE /api-keys/{id} - 删除密钥
''',
    
    "webhooks.py": '''"""Webhook API 路由。

端点：
- POST /webhooks - 创建 Webhook
- GET /webhooks - 获取 Webhook 列表
- DELETE /webhooks/{id} - 删除 Webhook
''',
    
    "marketing.py": '''"""营销 API 路由。

端点：
- POST /marketing/rules - 创建营销规则
- GET /marketing/rules - 获取营销规则列表
''',
    
    "translation.py": '''"""翻译 API 路由。

端点：
- POST /translation/translate - 文本翻译
''',
    
    "files.py": '''"""文件 API 路由。

端点：
- POST /files/upload - 上传文件
- GET /files/{id} - 获取文件
''',
    
    "sdks.py": '''"""SDK API 路由。

端点：
- GET /sdks/config - 获取 SDK 配置
''',
    
    "intent_config.py": '''"""意图配置 API 路由。

端点：
- POST /intent-config - 创建意图配置
- GET /intent-config - 获取意图配置列表
''',
    
    "system.py": '''"""系统 API 路由。

端点：
- GET /system/info - 获取系统信息
- GET /system/health - 系统健康检查
''',
    
    "sandbox.py": '''"""API 沙箱路由。

端点：
- POST /api/sandbox - 测试 API 调用
''',
    
    "sessions_extended.py": '''"""会话扩展 API 路由。

端点：
- POST /sessions/{id}/transfer - 转接会话
- POST /sessions/{id}/assign - 分配会话
''',
    
    "channels_webhook.py": '''"""渠道 Webhook API 路由。

端点：
- POST /channels/{id}/webhook - 渠道 Webhook 回调
''',
    
    "templates_culture.py": '''"""模板文化 API 路由。

端点：
- GET /templates/{id}/culture - 获取模板文化变体
''',
    
    "ticket_templates.py": '''"""工单模板 API 路由。

端点：
- POST /ticket-templates - 创建工单模板
- GET /ticket-templates - 获取工单模板列表
''',
    
    "marketing_rules.py": '''"""营销规则 API 路由。

端点：
- POST /marketing/rules - 创建营销规则
- GET /marketing/rules - 获取营销规则列表
''',
    
    "router.py": '''"""API v1 路由聚合。

统一管理所有子路由的注册：
- 使用 RouteRegistry 链式注册
- 按功能模块分组
- 每个模块有独立的 tags
''',
    
    # ===== schemas/ 数据验证模块 =====
    "common.py": '''"""通用 Schema 定义。

提供：
- BaseResponse：统一响应格式
- success_response：成功响应工厂函数
- error_response：错误响应工厂函数
''',
    
    "auth.py": '''"""认证 Schema 定义。

定义：
- UserCreate：用户注册请求
- UserLogin：用户登录请求
- UserResponse：用户响应
- TokenResponse：令牌响应
''',
    
    "session.py": '''"""会话 Schema 定义。

定义：
- SessionCreate：创建会话请求
- SessionResponse：会话响应
- SessionListResponse：会话列表响应
''',
    
    "ticket.py": '''"""工单 Schema 定义。

定义：
- TicketCreate：创建工单请求
- TicketUpdate：更新工单请求
- TicketResponse：工单响应
''',
    
    "customer.py": '''"""客户 Schema 定义。

定义：
- CustomerCreate：创建客户请求
- CustomerResponse：客户响应
''',
    
    "template.py": '''"""模板 Schema 定义。

定义：
- TemplateCreate：创建模板请求
- TemplateResponse：模板响应
''',
    
    "ai.py": '''"""AI Schema 定义。

定义：
- IntentRequest：意图识别请求
- IntentResponse：意图识别响应
- ReplyRequest：回复生成请求
- ReplyResponse：回复生成响应
''',
    
    "message.py": '''"""消息 Schema 定义。

定义：
- MessageCreate：创建消息请求
- MessageResponse：消息响应
''',
    
    "dashboard.py": '''"""仪表盘 Schema 定义。

定义：
- DashboardOverview：仪表盘总览响应
''',
    
    "marketing.py": '''"""营销 Schema 定义。

定义：
- MarketingRuleCreate：创建营销规则请求
- MarketingRuleResponse：营销规则响应
''',
    
    "chat.py": '''"""聊天 Schema 定义。

定义：
- ChatMessageRequest：聊天消息请求
- ChatMessageResponse：聊天消息响应
''',
    
    "internal.py": '''"""内部 Schema 定义。

定义服务层内部使用的数据类型：
- KnowledgeResult：知识库搜索结果
- IntentResult：意图识别结果
- SentimentResult：情感分析结果
- AIReplyResult：AI 回复结果
- ChatResponse：完整聊天响应
''',
    
    # ===== integrations/ 集成模块 =====
    "__init__.py": '''"""AI 模型客户端接口定义。

定义统一的 AI 客户端协议：
- AIChatClient：聊天完成客户端协议
- 支持 Qwen/OpenAI/Anthropic 模型互换
''',
    
    "qwen_client.py": '''"""通义千问客户端。

封装 DashScope API 调用：
- 聊天完成
- 视觉模型
- 语音模型
- 嵌入模型
''',
    
    "openai_client.py": '''"""OpenAI 客户端。

封装 OpenAI API 调用：
- 聊天完成（GPT-4/GPT-3.5）
- 视觉模型（GPT-4V）
- 语音转录（Whisper）
- 嵌入模型
''',
    
    "anthropic_client.py": '''"""Anthropic 客户端。

封装 Anthropic API 调用：
- 聊天完成（Claude）
- 视觉模型
''',
    
    # ===== workers/ 工作线程模块 =====
    "kafka_worker.py": '''"""Kafka 工作线程。

处理 Kafka 消息队列：
- 消息发布
- 事件消费
- 内存降级（本地开发）
''',
    
    # ===== websocket/ WebSocket 模块 =====
    "manager.py": '''"""WebSocket 连接管理器。

管理实时 WebSocket 连接：
- 连接/断开管理
- 消息广播
- 会话分组
- 心跳保活
''',
    
    # ===== utils/ 工具模块 =====
    "webhook.py": '''"""Webhook 工具函数。

提供 Webhook 发送功能：
- HTTP POST 请求
- 重试机制
- 超时处理
''',
    
    # ===== main.py =====
    "main.py": '''"""FastAPI 应用入口。

这是 AI 客服系统的主应用入口，负责：
- 应用生命周期管理（启动/关闭事件）
- 中间件注册（CORS、审计、限流、请求ID）
- 路由注册（API v1）
- WebSocket 连接管理
- 全局异常处理

启动流程：
1. 初始化日志系统
2. 初始化 Redis（自动降级）
3. 初始化 Kafka（自动降级）
4. 初始化知识服务
5. 创建数据库表（本地开发）
6. 创建默认管理员（本地开发）
''',
}


def convert_file(filepath: str) -> bool:
    """转换单个文件，添加中文注释。
    
    Args:
        filepath: 文件路径
        
    Returns:
        是否发生了修改
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original = content
    filename = os.path.basename(filepath)
    
    # 跳过 __init__.py（通常是空文件）
    if filename == "__init__.py" and len(content.strip()) < 10:
        return False
    
    # 1. 添加/替换模块级文档字符串
    if filename in MODULE_DOCS:
        # 查找文件开头的文档字符串
        match = re.match(r'^(""".*?""")', content, re.DOTALL)
        if match:
            old_doc = match.group(1)
            new_doc = MODULE_DOCS[filename].rstrip() + '\n"""'
            content = content.replace(old_doc, new_doc, 1)
        else:
            # 没有文档字符串，添加一个
            new_doc = MODULE_DOCS[filename].rstrip() + '\n"""\n\n'
            content = new_doc + content
    
    # 2. 常见英文注释 → 中文注释
    comment_replacements = {
        # 通用注释
        "# noqa: F401": "# noqa: F401 (导入用于模型注册)",
        "# noqa": "# noqa (忽略检查)",
        
        # 函数参数注释
        "Args:": "参数：",
        "Returns:": "返回：",
        "Raises:": "抛出：",
        "Example:": "示例：",
        "Note:": "注意：",
        "TODO:": "待办：",
        "FIXME:": "修复：",
        "HACK:": "临时方案：",
        "WARNING:": "警告：",
        
        # 常见代码注释
        "# Initialize": "# 初始化",
        "# Get settings": "# 获取配置",
        "# Get database session": "# 获取数据库会话",
        "# Get Redis client": "# 获取 Redis 客户端",
        "# Get current user": "# 获取当前用户",
        "# Check authentication": "# 检查认证",
        "# Validate request": "# 验证请求",
        "# Parse JSON": "# 解析 JSON",
        "# Format response": "# 格式化响应",
        "# Handle error": "# 处理错误",
        "# Log message": "# 记录日志",
        "# Return response": "# 返回响应",
        "# Build query": "# 构建查询",
        "# Execute query": "# 执行查询",
        "# Commit transaction": "# 提交事务",
        "# Rollback transaction": "# 回滚事务",
        
        # 数据库相关
        "# Create engine": "# 创建数据库引擎",
        "# Create session factory": "# 创建会话工厂",
        "# Auto-detect environment": "# 自动检测环境",
        "# Local development": "# 本地开发",
        "# Production": "# 生产环境",
        
        # Mock 相关
        "# Mock Redis": "# Mock Redis（内存模拟）",
        "# Mock Kafka": "# Mock Kafka（内存队列）",
        "# Mock Milvus": "# Mock Milvus（内存向量库）",
    }
    
    for eng, chi in comment_replacements.items():
        content = content.replace(eng, chi)
    
    if content != original:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    return False


def main():
    """主函数：遍历并转换所有 Python 文件。"""
    count = 0
    converted_files = []
    
    for root, dirs, files in os.walk(BACKEND_APP_DIR):
        # 跳过 __pycache__ 和 .venv 目录
        dirs[:] = [d for d in dirs if d not in ('__pycache__', '.venv', 'venv')]
        
        for filename in files:
            if not filename.endswith('.py'):
                continue
            
            filepath = os.path.join(root, filename)
            if convert_file(filepath):
                rel_path = os.path.relpath(filepath, os.path.dirname(BACKEND_APP_DIR))
                converted_files.append(rel_path)
                count += 1
    
    for f in sorted(converted_files):
        print(f"  ✅ {f}")
    
    print(f"\n✅ 共更新了 {count} 个文件的注释")


if __name__ == "__main__":
    main()
