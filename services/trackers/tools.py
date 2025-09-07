import re

from config import settings
from libs.constants.tracker import Tracker

GENERIC_TRACKER_TASK_REF_RE = re.compile(
    r"""^(
        https?://\S+                        # URL
      | [A-Za-z][A-Za-z0-9_]{1,49}-\d{1,10} # PROJ-123 / PROJ_ABC-123
      | \#\d{1,10}                          # #123
      | \d{1,10}                            # 123
    )$""",
    re.X,
)


def validate_tracker_task_ref(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError("Task reference must be non-empty")

    if not GENERIC_TRACKER_TASK_REF_RE.fullmatch(value):
        raise ValueError("Expected task key like ABC-123, #123, numeric ID, or a URL")

    return value


def build_tracker_task_url(key: str, tracker: Tracker) -> str:
    match tracker:
        case Tracker.JIRA:
            return f"{settings.jira.api_url}browse/{key}"
        case _:
            raise ValueError(f'Build task URL for "{tracker}" is not supported')
