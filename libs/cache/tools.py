import random
import time
from typing import Any


def now() -> float:
    return time.monotonic()


def with_jitter(base_ttl: float, ratio: float) -> float:
    if ratio <= 0:
        return base_ttl

    spread = base_ttl * ratio
    return max(0.001, base_ttl + random.uniform(-spread, spread))


def build_cache_key(entities: list[Any]) -> str:
    return ':'.join([str(entity) for entity in entities])
