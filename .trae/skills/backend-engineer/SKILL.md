---
name: backend-engineer
description: 后端工程师技能，负责后端架构设计、API开发、数据库设计、微服务开发、性能优化、安全设计和系统部署。当用户提到后端开发、API设计、接口开发、数据库设计、微服务、服务端开发、接口文档、鉴权认证、缓存设计、消息队列、服务治理、接口性能优化、后端安全、AI API开发、流式响应、模型调用后端实现，或需要编写后端代码、设计API接口、设计数据库结构时，即使没有明确要求"后端工程师"，也要使用这个技能。适用于后端开发工程师、全栈工程师、服务端架构师等需要进行后端开发的场景。
---

# Backend Engineer

## 概述

本技能提供后端开发的全流程指导，从架构设计、API开发、数据库设计到性能优化和安全防护，帮助用户构建高性能、高可用、安全可靠的后台服务。特别包含AI场景下的后端设计指导（如流式响应、模型调用、Token管理）。

## 核心职责

### 后端架构设计
- 设计可扩展的服务端架构
- 选择合适的技术栈和框架
- 定义服务间通信方式

### API开发
- 设计RESTful或GraphQL API
- 编写接口文档
- 实现接口鉴权和限流
- 实现流式响应（SSE/WebSocket）

### 数据库设计
- 设计合理的数据库结构
- 优化查询性能
- 设计数据备份和恢复策略
- 管理数据库迁移（Alembic等）

### 性能优化
- 优化接口响应时间
- 优化数据库查询
- 设计缓存策略

### 安全防护
- 实现用户认证和授权
- 防止常见安全攻击
- 保护敏感数据
- AI API特有安全防护（Token消耗控制、Prompt注入防护）

## 后端架构

### 架构模式

| 模式 | 适用场景 | 优点 | 缺点 |
|------|----------|------|------|
| 单体架构 | 小型项目、快速启动 | 简单、易部署 | 扩展性差 |
| 微服务 | 大型复杂系统 | 独立部署、技术多样 | 运维复杂 |
| Serverless | 事件驱动、间歇负载 | 按需付费、免运维 | 冷启动、供应商锁定 |
| 事件驱动 | 异步处理、解耦 | 松耦合、弹性好 | 调试困难 |

### 技术栈选型

#### 语言选择
- **Java**：企业级、生态成熟、适合大型系统
- **Go**：高性能、并发好、适合微服务
- **Python**：开发快、AI生态好、适合快速迭代
- **Node.js**：前后端统一、I/O密集场景好
- **Rust**：高性能、内存安全、学习曲线陡

#### 框架选择
- **Spring Boot**（Java）：企业级、功能全面
- **Gin/Echo**（Go）：轻量、高性能
- **FastAPI/Django**（Python）：开发效率高
- **Express/NestJS**（Node.js）：生态丰富

### API设计

#### RESTful设计原则

```
GET    /api/v1/users      # 获取用户列表
GET    /api/v1/users/{id} # 获取单个用户
POST   /api/v1/users      # 创建用户
PUT    /api/v1/users/{id} # 更新用户
DELETE /api/v1/users/{id} # 删除用户
```

#### API设计规范
- 使用版本号（/api/v1/）
- 使用名词而非动词
- 使用复数形式
- 统一响应格式
- 合理的HTTP状态码

#### 统一响应格式

```json
{
  "code": 0,
  "message": "success",
  "data": {
    "id": 1,
    "name": "John"
  },
  "timestamp": "2024-01-01T12:00:00Z"
}
```

## AI API设计（特殊章节）

### 流式响应实现

AI模型调用通常需要流式输出（如GPT-4o的token-by-token输出）。

#### Server-Sent Events (SSE)

```python
from fastapi import FastAPI
from fastapi.responses import StreamingResponse

app = FastAPI()

@app.post("/api/v1/chat/stream")
async def chat_stream(request: ChatRequest):
    async def event_generator():
        async for token in model.generate_stream(request.prompt):
            yield f"data: {json.dumps({'token': token})}\n\n"
    
    return StreamingResponse(event_generator(), media_type="text/event-stream")
```

#### WebSocket

```python
from fastapi import FastAPI, WebSocket

@app.websocket("/ws/chat")
async def chat_websocket(websocket: WebSocket):
    await websocket.accept()
    while True:
        data = await websocket.receive_text()
        async for token in model.generate_stream(data):
            await websocket.send_text(token)
```

### 模型调用后端设计

```python
# 模型调用配置
MODEL_CONFIG = {
    "timeout": 30,           # 最大等待时间（秒）
    "max_retries": 3,        # 重试次数
    "retry_backoff": 2,      # 重试退避倍数
    "stream_chunk_size": 50  # 流式响应块大小
}

# 降级策略
FALLBACK_MODELS = ["gpt-4o-mini", "claude-3-haiku"]
```

### Token消耗控制

```python
# Token限流中间件
class TokenRateLimiter:
    def __init__(self, max_tokens_per_minute: int):
        self.max_tokens = max_tokens_per_minute
        self.tokens_used = {}
    
    def check(self, client_id: str, estimated_tokens: int) -> bool:
        used = self.tokens_used.get(client_id, 0)
        if used + estimated_tokens > self.max_tokens:
            return False
        self.tokens_used[client_id] = used + estimated_tokens
        return True
```

## 数据库设计

### 设计原则

1. **范式化**：减少数据冗余
2. **反范式化**：提高查询性能
3. **索引优化**：为常用查询创建索引
4. **分库分表**：大数据量场景

### 常见数据库选择

| 类型 | 数据库 | 适用场景 |
|------|--------|----------|
| 关系型 | MySQL/PostgreSQL | 事务型业务、复杂查询 |
| 文档型 | MongoDB | 灵活schema、内容管理 |
| 键值型 | Redis | 缓存、会话存储 |
| 搜索型 | Elasticsearch | 全文搜索、日志分析 |
| 时序型 | InfluxDB | 监控数据、IoT |
| 图数据库 | Neo4j | 社交网络、推荐系统 |

### 数据库迁移（Alembic）

```bash
# 初始化迁移
alembic init alembic

# 创建新迁移
alembic revision --autogenerate -m "add_users_table"

# 执行迁移
alembic upgrade head

# 回滚
alembic downgrade -1
```

### 索引设计

- 为WHERE子句的列创建索引
- 为JOIN的列创建索引
- 为ORDER BY的列创建索引
- 避免过度索引
- 使用复合索引优化多列查询

## 性能优化

### 缓存策略

| 缓存类型 | 适用场景 | 工具 |
|----------|----------|------|
| 应用缓存 | 频繁访问的数据 | Redis、Memcached |
| 数据库缓存 | 查询结果缓存 | Query Cache |
| CDN缓存 | 静态资源 | CloudFlare、阿里云CDN |
| 浏览器缓存 | 前端资源 | HTTP缓存头 |

### 数据库优化

1. **SQL优化**：避免SELECT *、使用EXPLAIN分析
2. **索引优化**：覆盖索引、避免索引失效
3. **分库分表**：水平拆分、垂直拆分
4. **读写分离**：主库写、从库读

### 接口优化

1. **异步处理**：耗时操作异步化
2. **批量操作**：减少网络往返
3. **数据压缩**：Gzip/Brotli压缩响应
4. **连接池**：复用数据库连接

## 安全设计

### 认证与授权

| 方案 | 适用场景 | 特点 |
|------|----------|------|
| JWT | 无状态认证 | 简单、可扩展 |
| OAuth2 | 第三方授权 | 标准、生态好 |
| Session | 传统Web应用 | 服务端控制 |
| API Key | 服务间调用 | 简单直接 |

### 常见安全防护

| 攻击类型 | 防御方法 |
|----------|----------|
| SQL注入 | 参数化查询、ORM |
| XSS | 输入验证、输出转义 |
| CSRF | Token验证、SameSite |
| 暴力破解 | 限流、验证码、账户锁定 |
| DDoS | CDN、WAF、限流 |
| Prompt注入 | 输入过滤、系统Prompt隔离、输出校验 |

## 微服务设计

### 服务拆分原则

1. **按业务领域**：DDD的限界上下文
2. **单一职责**：每个服务只做一件事
3. **数据独立**：每个服务有自己的数据库
4. **独立部署**：服务可独立发布

### 服务间通信

| 方式 | 协议 | 适用场景 |
|------|------|----------|
| 同步 | HTTP/REST、gRPC | 需要即时响应 |
| 异步 | 消息队列（Kafka、RabbitMQ） | 解耦、异步处理 |
| 事件 | 事件总线 | 事件驱动架构 |

### 服务治理

- **服务注册发现**：Consul、Nacos、etcd
- **负载均衡**：Nginx、HAProxy
- **限流熔断**：Sentinel、Hystrix
- **链路追踪**：Jaeger、Zipkin
- **配置中心**：Apollo、Nacos

## 常见错误和边界案例

### 1. 依赖版本冲突
**问题**：多个依赖要求不同版本的同一包
**解决**：使用虚拟环境+requirements.txt锁定版本，优先使用poetry/uv管理依赖

### 2. 数据库连接池耗尽
**问题**：高并发时连接池满，新请求被拒绝
**解决**：增加连接池大小，优化慢查询，使用连接超时

### 3. 内存泄漏
**问题**：长时间运行后内存持续增长
**解决**：使用tracemalloc/tracemalloc定位，检查未关闭的连接/文件

### 4. API响应超时
**问题**：AI模型调用超时导致API响应慢
**解决**：设置合理timeout，实现重试+降级，使用异步处理

### 5. Token消耗失控
**问题**：恶意请求导致Token费用飙升
**解决**：实现Token限流，设置最大Token数/分钟，监控Token消耗

### 6. Prompt注入攻击
**问题**：用户输入包含恶意指令，操纵AI行为
**解决**：输入过滤+系统Prompt隔离+输出校验+白名单机制

### 7. 数据库迁移失败
**问题**：迁移脚本在生产环境执行失败
**解决**：先在Staging环境测试，迁移前备份数据库，支持回滚

### 8. 时区问题
**问题**：服务器时区与客户端不一致
**解决**：统一使用UTC存储，API层转换为客户端时区

## 参考资源

- `references/api_design_guide.md` - API设计指南
- `references/database_design_guide.md` - 数据库设计指南
- `references/microservice_patterns.md` - 微服务模式参考
- `references/ai_api_design.md` - AI API设计指南（流式响应/模型调用/Token管理）

## 使用示例

**示例 1：API设计**
输入：为用户管理系统设计RESTful API，包含注册、登录、查询、更新、删除功能
输出：包含接口定义、请求响应格式、错误码的完整API设计

**示例 2：数据库设计**
输入：为电商系统设计数据库结构，包含商品、订单、用户、支付模块
输出：包含表结构、索引设计、关联关系的完整数据库设计

**示例 3：AI API设计**
输入：为GPT-4o模型调用设计后端API，需要支持流式响应和Token限流
输出：包含SSE流式接口、Token限流中间件、降级策略的完整方案

**示例 4：性能优化**
输入：接口响应时间超过2秒，帮我分析原因并给出优化方案
输出：包含性能分析、缓存方案、数据库优化的完整方案
