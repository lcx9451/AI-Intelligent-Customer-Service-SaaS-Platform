"""批量转换后端代码注释为中文。

此脚本会：
1. 将英文文档字符串转换为中文
2. 将常见行内注释转换为中文
3. 添加缺失的模块级文档字符串

注意：复杂的技术逻辑注释需要人工审查，此脚本仅处理通用模式。
"""

import os
import re

BACKEND_APP_DIR = os.path.join(os.path.dirname(__file__), "..", "app")

# 模块级文档字符串模板（按文件类型分类）
MODULE_DOCSTRINGS = {
    "config.py": '''"""配置管理模块。

提供应用配置的环境感知加载：
- 本地开发：使用 SQLite + Mock 服务
- 生产环境：使用 PostgreSQL + 真实服务
- 自动识别部署模式并切换配置
''',
    "security.py": '''"""安全工具模块。

提供 JWT RS256 令牌签发/验证和密码哈希功能：
- RSA 密钥对管理（支持密钥轮换）
- 访问令牌和刷新令牌
- bcrypt 密码加密
''',
    "errors.py": '''"""错误码和异常定义。

提供统一的错误处理机制：
- ErrorCode 枚举：定义所有业务错误码
- AppException：应用级异常类
- register_exception_handlers：全局异常注册
''',
    "dependencies.py": '''"""依赖注入基础设施。

提供服务容器和依赖获取：
- ServiceContainer：服务注册和懒加载
- get_service：FastAPI 依赖注入函数
''',
    "logging.py": '''"""日志配置工具。

提供统一的日志格式和颜色输出：
- LogFormatter：自定义日志格式器
- setup_logging：全局日志初始化
- get_logger：获取 logger 实例
''',
    "router.py": '''"""路由注册器。

统一管理所有 API 路由的注册：
- RouteRegistry：链式路由注册
- build：构建聚合后的 APIRouter
''',
    "session.py": '''"""数据库会话管理。

提供异步 SQLAlchemy 引擎和会话工厂：
- 自动识别 SQLite/PostgreSQL
- 连接池配置
- 异步会话工厂
''',
    "redis.py": '''"""Redis 客户端管理。

提供 Redis 连接和 Mock 降级：
- get_redis：获取 Redis 客户端
- is_redis_available：检查连接状态
- MockRedis：内存模拟（本地开发）
''',
    "types.py": '''"""跨数据库类型适配器。

提供 SQLite 和 PostgreSQL 的类型兼容：
- DbUUID：UUID 类型适配
- DbJSON：JSON 类型适配
- DbEnum：枚举类型适配
- DbARRAY：数组类型适配
''',
    "auth.py": '''"""认证中间件。

提供 JWT 令牌验证和用户上下文：
- get_current_user：获取当前用户
- CurrentUser：用户上下文数据类
- Cookie-first + Bearer fallback
''',
    "audit.py": '''"""审计日志中间件。

记录关键操作到数据库：
- 创建/更新/删除操作
- 用户行为追踪
- 合规审计支持
''',
    "rate_limit.py": '''"""限流中间件。

防止接口被滥用：
- 基于 IP 的限流
- 基于用户的限流
- 滑动窗口算法
''',
}

# 英文注释 → 中文注释的常见替换
COMMENT_REPLACEMENTS = {
    # 通用注释
    "# noqa: F401": "# noqa: F401 (导入用于模型注册)",
    "# Create engine": "# 创建数据库引擎",
    "# Create session factory": "# 创建会话工厂",
    "# Auto-detect environment": "# 自动检测环境",
    "# Local development": "# 本地开发",
    "# Production": "# 生产环境",
    "# Mock Redis": "# Mock Redis（内存模拟）",
    "# Mock Kafka": "# Mock Kafka（内存队列）",
    "# Mock Milvus": "# Mock Milvus（内存向量库）",
    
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
}


def convert_file(filepath: str) -> bool:
    """转换单个文件的注释。
    
    Args:
        filepath: 文件路径
        
    Returns:
        是否发生了修改
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
        lines = content.splitlines()
    
    original = content
    filename = os.path.basename(filepath)
    
    # 1. 添加/替换模块级文档字符串
    if filename in MODULE_DOCSTRINGS:
        # 查找文件开头的文档字符串
        match = re.match(r'^("""[^"]*""")', content, re.DOTALL)
        if match:
            old_doc = match.group(1)
            new_doc = MODULE_DOCSTRINGS[filename].rstrip() + '"""'
            content = content.replace(old_doc, new_doc, 1)
        else:
            # 没有文档字符串，添加一个
            new_doc = MODULE_DOCSTRINGS[filename].rstrip() + '"""\n\n'
            content = new_doc + content
    
    # 2. 替换行内注释
    for eng, chi in COMMENT_REPLACEMENTS.items():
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
