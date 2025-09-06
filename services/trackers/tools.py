from config import settings
from libs.constants.tracker import Tracker


def build_tracker_task_url(key: str, tracker: Tracker) -> str:
    match tracker:
        case Tracker.JIRA:
            return f"{settings.jira.api_url}browse/{key}"
        case _:
            raise ValueError(f'Build task URL for "{tracker}" is not supported')
