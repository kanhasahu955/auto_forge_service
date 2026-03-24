"""User repository — data access layer (isolated, swappable)."""
from abc import ABC, abstractmethod
from typing import Any

import bcrypt

from app.modules.users.schema import UserCreate


def _hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain.encode(), hashed.encode())
    except (ValueError, TypeError):
        return False


class UserRepository(ABC):
    """Abstract user repository — implement for DB, cache, etc."""

    @abstractmethod
    async def create(self, data: UserCreate) -> dict[str, Any]:
        """Create user and return stored record."""
        ...

    @abstractmethod
    async def get_by_id(self, user_id: str) -> dict[str, Any] | None:
        """Get user by ID."""
        ...

    @abstractmethod
    async def get_by_email(self, email: str) -> dict[str, Any] | None:
        """Get user by email (no password)."""
        ...

    @abstractmethod
    async def get_by_email_with_password(self, email: str) -> dict[str, Any] | None:
        """Get user by email including password_hash (for auth)."""
        ...


class InMemoryUserRepository(UserRepository):
    """In-memory implementation — for dev/testing, swap for PostgreSQL etc."""

    def __init__(self) -> None:
        self._store: dict[str, dict[str, Any]] = {}
        self._by_email: dict[str, str] = {}
        self._counter = 0

    async def create(self, data: UserCreate) -> dict[str, Any]:
        self._counter += 1
        uid = str(self._counter)
        record = {
            "id": uid,
            "email": data.email,
            "name": data.name,
            "password_hash": _hash_password(data.password),
        }
        self._store[uid] = record
        self._by_email[data.email.lower()] = uid
        return {k: v for k, v in record.items() if k != "password_hash"}

    async def get_by_id(self, user_id: str) -> dict[str, Any] | None:
        rec = self._store.get(user_id)
        if not rec:
            return None
        return {k: v for k, v in rec.items() if k != "password_hash"}

    async def get_by_email(self, email: str) -> dict[str, Any] | None:
        uid = self._by_email.get(email.lower())
        return await self.get_by_id(uid) if uid else None

    async def get_by_email_with_password(self, email: str) -> dict[str, Any] | None:
        uid = self._by_email.get(email.lower())
        return self._store.get(uid) if uid else None
