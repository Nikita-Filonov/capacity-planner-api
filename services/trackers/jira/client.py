from httpx import AsyncClient, AsyncHTTPTransport

from config import settings
from libs.http.client.event_hooks.logger import LoggerEventHook
from libs.http.client.transports.retry import RetryTransport
from libs.logger import get_logger
from services.trackers.jira.issues.client import JiraIssuesHTTPClient
from services.trackers.jira.search.client import JiraSearchHTTPClient


class JiraHTTPClient:
    def __init__(self, client: AsyncClient):
        self.search = JiraSearchHTTPClient(client)
        self.issues = JiraIssuesHTTPClient(client)


def get_jira_http_client() -> JiraHTTPClient:
    logger = get_logger('JIRA_HTTP_CLIENT')
    logger_event_hook = LoggerEventHook(logger=logger)
    retry_transport = RetryTransport(transport=AsyncHTTPTransport())

    client = AsyncClient(
        auth=(settings.jira.email, settings.jira.api_token.get_secret_value()),
        base_url=str(settings.jira.api_url),
        transport=retry_transport,
        event_hooks={
            'request': [logger_event_hook.request],
            'response': [logger_event_hook.response]
        }
    )

    return JiraHTTPClient(client=client)
