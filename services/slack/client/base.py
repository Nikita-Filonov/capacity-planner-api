from httpx import AsyncHTTPTransport, AsyncClient

from libs.http.client.base import HTTPClient
from libs.http.client.event_hooks.logger import LoggerEventHook
from libs.http.client.handlers import HTTPClientError, handle_http_error
from libs.http.client.transports.retry import RetryTransport
from libs.logger import get_logger
from services.slack.builder.schema import BlocksPayload


class SlackHTTPClientError(HTTPClientError):
    pass


class SlackHTTPClient(HTTPClient):
    @handle_http_error(client='SlackHTTPClient', exception=SlackHTTPClientError)
    async def send_webhook_message(self, webhook_url: str, payload: BlocksPayload):
        return await self.post(webhook_url, json=payload.model_dump(by_alias=True, exclude_none=True))


def get_slack_http_client() -> SlackHTTPClient:
    logger = get_logger('SLACK_HTTP_CLIENT')
    logger_event_hook = LoggerEventHook(logger=logger)
    retry_transport = RetryTransport(transport=AsyncHTTPTransport())

    client = AsyncClient(
        transport=retry_transport,
        event_hooks={
            'request': [logger_event_hook.request],
            'response': [logger_event_hook.response]
        }
    )

    return SlackHTTPClient(client=client)
