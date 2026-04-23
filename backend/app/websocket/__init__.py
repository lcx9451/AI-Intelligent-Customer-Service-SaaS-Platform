"""AI 模型客户端接口定义。

定义统一的 AI 客户端协议：
- AIChatClient：聊天完成客户端协议
- 支持 Qwen/OpenAI/Anthropic 模型互换
"""

from app.websocket.manager import connection_manager, ConnectionManager

__all__ = ["connection_manager", "ConnectionManager"]
