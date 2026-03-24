"""Base class for domain modules — OOP pattern for consistency."""
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastapi import APIRouter


class BaseModule(ABC):
    """Abstract base for domain modules. Each module is isolated and reusable."""

    name: str = ""
    prefix: str = ""

    @property
    @abstractmethod
    def router(self) -> "APIRouter":
        """Return the module's APIRouter."""
        ...
