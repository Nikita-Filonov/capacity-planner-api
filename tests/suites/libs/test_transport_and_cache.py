import asyncio
from logging import getLogger
from unittest.mock import AsyncMock

import pytest
from httpx import AsyncClient, MockTransport, Response

from libs.cache.client import CacheClient
from libs.http.client.event_hooks.logger import LoggerEventHook
from libs.http.client.transports.retry import RetryTransport
from libs.logger import get_logger
from services.slack.client.base import SlackHTTPClient, SlackHTTPClientError
from services.slack.builder.schema import BlocksPayload


@pytest.mark.parametrize(("statuses", "expected", "calls"), [([503, 502, 200], 200, 3), ([503, 503, 503], 503, 3), ([400], 400, 1)])
async def test_retry_transport_only_retries_transient_statuses(statuses, expected, calls):
    replies = iter(statuses)
    seen = []

    def respond(request):
        seen.append(request.url.path)
        return Response(next(replies))

    transport = RetryTransport(MockTransport(respond), max_retries=3, retry_delay=0)
    async with AsyncClient(transport=transport) as client:
        response = await client.get("https://example.com/issues")
    assert response.status_code == expected
    assert seen == ["/issues"] * calls


async def test_client_reports_empty_http_errors_and_logs_request_lifecycle(monkeypatch, capsys):
    name = "test.capacity.client"
    logger = getLogger(name)
    monkeypatch.setattr(logger, "handlers", [])
    monkeypatch.setattr(logger, "propagate", False)
    hook = LoggerEventHook(get_logger(name))
    assert get_logger(name) is logger
    assert len(logger.handlers) == 1
    async with AsyncClient(
        transport=MockTransport(lambda _: Response(403)),
        event_hooks={"request": [hook.request], "response": [hook.response]},
    ) as client:
        with pytest.raises(SlackHTTPClientError) as error:
            await SlackHTTPClient(client).send_webhook_message(
                "https://example.com/hook", BlocksPayload(blocks=[]),
            )
    assert error.value.status_code == 403
    assert error.value.details.endswith("SlackHTTPClient returned error")
    assert "Waiting for response" in capsys.readouterr().err


async def test_concurrent_cache_reads_share_the_loader_and_expire_none_values(monkeypatch):
    time = [0.0]
    monkeypatch.setattr("libs.cache.client.now", lambda: time[0])
    cache = CacheClient(ttl=10, none_ttl=2, ttl_jitter_ratio=0)
    started = asyncio.Event()
    release = asyncio.Event()

    async def load():
        started.set()
        await release.wait()
        return None

    loader = AsyncMock(side_effect=load)
    first = asyncio.create_task(cache.get_or_set("issue", loader))
    await started.wait()
    second = asyncio.create_task(cache.get_or_set("issue", loader))
    await asyncio.sleep(0)
    release.set()
    assert await asyncio.gather(first, second) == [None, None]
    assert loader.await_count == 1
    assert await cache.get_or_set("issue", loader) is None
    assert loader.await_count == 1
    time[0] = 2
    assert await cache.get_or_set("issue", loader) is None
    assert loader.await_count == 2
