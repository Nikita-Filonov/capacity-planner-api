from datetime import date, datetime


def format_slack_url(url: str, text: str) -> str:
    return f"<{url}|{text}>"


def format_slack_mention(slack_id: str) -> str:
    return f"<@{slack_id}>"


def format_slack_progress(percent: float | None, width: int = 12) -> str:
    if percent is None:
        return "—"

    percent = max(0.0, min(1.0, percent))
    filled = int(round(percent * width))
    return f"{'▓' * filled}{'░' * (width - filled)} {int(round(percent * 100))}%"


def format_slack_timestamp() -> str:
    return f"{datetime.utcnow():%d %b %Y, %H:%M} UTC"


def format_slack_date_range(start_date: date, end_date: date) -> str:
    return f"{start_date:%d.%m} → {end_date:%d.%m}"
