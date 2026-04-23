"""Router factory and route registration utilities."""

from typing import Sequence, Optional

from fastapi import APIRouter


class RouteRegistry:
    """路由注册器。统一管理所有模块路由的注册。

    用法：
        registry = RouteRegistry()
        registry.add(auth.router, prefix="/auth", tags=["Authentication"])
        ...
        api_router = registry.build()
    """

    def __init__(self):
        self._routes: list[dict] = []

    def add(
        self,
        router: APIRouter,
        prefix: str = "",
        tags: Optional[Sequence[str]] = None,
    ) -> "RouteRegistry":
        """注册一个子路由。

        Args:
            router: FastAPI APIRouter 实例
            prefix: URL 路径前缀
            tags: OpenAPI 文档标签

        Returns:
            self（支持链式调用）
        """
        self._routes.append({
            "router": router,
            "prefix": prefix,
            "tags": list(tags or []),
        })
        return self

    def build(self) -> APIRouter:
        """构建并返回聚合后的 APIRouter。"""
        api_router = APIRouter()
        for route in self._routes:
            api_router.include_router(
                route["router"],
                prefix=route["prefix"],
                tags=route["tags"],
            )
        return api_router
