import asyncio
from dataclasses import dataclass
from typing import Any, Awaitable, Callable

from cachetools import TTLCache

from libs.cache.tools import now, with_jitter


@dataclass(slots=True)
class CacheEntry:
    value: Any
    expires_at: float


class CacheClient:
    def __init__(
            self,
            ttl: int = 60 * 10,
            maxsize: int = 10_000,
            none_ttl: int = 60 * 3,
            ttl_jitter_ratio: float = 0.10,
    ) -> None:
        self.ttl = ttl
        self.none_ttl = none_ttl
        self.ttl_jitter_ratio = ttl_jitter_ratio

        self.locks: dict[str, asyncio.Lock] = {}
        self.store: TTLCache[str, CacheEntry] = TTLCache(maxsize=maxsize, ttl=10 ** 9)

    def lock_for(self, key: str) -> asyncio.Lock:
        return self.locks.setdefault(key, asyncio.Lock())

    def get_now(self, key: str, *, default: Any = None) -> Any:
        entry: CacheEntry | None = self.store.get(key)
        if not entry:
            return default

        if entry.expires_at <= now():
            self.store.pop(key, None)
            return default

        return entry.value

    def set_now(self, key: str, value: Any) -> None:
        base_ttl = self.none_ttl if value is None else self.ttl
        expires_at = now() + with_jitter(base_ttl, self.ttl_jitter_ratio)
        self.store[key] = CacheEntry(value=value, expires_at=expires_at)

    async def get_or_set(self, key: str, loader: Callable[[], Awaitable[Any]]) -> Any:
        value = self.get_now(key, default=None)
        if (value is not None) or (key in self.store):
            return value

        async with self.lock_for(key):
            value = self.get_now(key, default=None)
            if (value is not None) or (key in self.store):
                return value

            result = await loader()
            self.set_now(key, result)
            return result

    def delete(self, key: str) -> None:
        self.store.pop(key, None)
        self.locks.pop(key, None)
