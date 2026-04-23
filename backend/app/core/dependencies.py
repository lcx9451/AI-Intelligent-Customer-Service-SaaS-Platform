"""Dependency injection infrastructure for service layer."""

from functools import lru_cache
from typing import TypeVar, Type

T = TypeVar("T")


class ServiceContainer:
    """Simple service container for dependency injection.
    
    Provides:
    - Service registration
    - Lazy initialization
    - Singleton lifecycle
    - Test-friendly mock replacement
    """

    def __init__(self):
        self._services: dict[type, object] = {}
        self._factories: dict[type, callable] = {}

    def register(self, service_type: Type[T], instance: T) -> None:
        """Register a service instance directly."""
        self._services[service_type] = instance

    def register_factory(self, service_type: Type[T], factory: callable) -> None:
        """Register a factory function for lazy initialization."""
        self._factories[service_type] = factory

    def get(self, service_type: Type[T]) -> T:
        """Get or create a service instance."""
        if service_type in self._services:
            return self._services[service_type]

        if service_type in self._factories:
            instance = self._factories[service_type]()
            self._services[service_type] = instance
            return instance

        raise KeyError(f"Service {service_type.__name__} not registered")

    def reset(self, service_type: Type[T] = None) -> None:
        """Reset service(s) for testing."""
        if service_type:
            self._services.pop(service_type, None)
        else:
            self._services.clear()


container = ServiceContainer()


def get_service(service_type: Type[T]) -> T:
    """FastAPI dependency: get a service from the container."""
    return container.get(service_type)
