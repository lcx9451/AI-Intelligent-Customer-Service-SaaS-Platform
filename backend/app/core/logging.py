"""日志配置工具。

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
"""

import logging
import sys
from functools import lru_cache
from typing import Optional


class LogFormatter(logging.Formatter):
    """统一日志格式器。

    输出示例：
        [INFO    ] [chat_service:45] Session created successfully
        [ERROR   ] [auth_service:120] Login failed: invalid credentials
    """

    COLOR_CODES = {
        logging.DEBUG: "\033[36m",
        logging.INFO: "\033[32m",
        logging.WARNING: "\033[33m",
        logging.ERROR: "\033[31m",
        logging.CRITICAL: "\033[35m",
    }
    RESET = "\033[0m"

    def __init__(self, use_color: bool = True):
        super().__init__()
        self.use_color = use_color

    def format(self, record: logging.LogRecord) -> str:
        level_color = ""
        reset_color = ""
        if self.use_color:
            level_color = self.COLOR_CODES.get(record.levelno, "")
            reset_color = self.RESET

        module = record.name.split(".")[-1]
        return (
            f"{level_color}[{record.levelname:<8}]{reset_color} "
            f"[{module}:{record.lineno}] {record.getMessage()}"
        )


def setup_logging(
    level: int = logging.INFO,
    use_color: bool = True,
) -> None:
    """配置应用全局日志（仅调用一次，在应用启动时）。"""
    root_logger = logging.getLogger()
    root_logger.setLevel(level)

    if not root_logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setLevel(level)
        handler.setFormatter(LogFormatter(use_color=use_color))
        root_logger.addHandler(handler)

    # 抑制第三方库的冗余日志
    for lib in ("uvicorn", "sqlalchemy.engine", "httpx", "httpcore"):
        logging.getLogger(lib).setLevel(logging.WARNING)


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """获取 logger 实例。

    用法：
        from app.core.logging import get_logger
        logger = get_logger()          # 自动推断调用方模块名
        logger = get_logger(__name__)  # 显式指定
    """
    if name is None:
        import inspect
        frame = inspect.currentframe()
        if frame and frame.f_back:
            name = frame.f_back.f_globals.get("__name__", "unknown")
    return logging.getLogger(name)
