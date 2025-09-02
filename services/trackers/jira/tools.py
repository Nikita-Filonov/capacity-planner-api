import re


def get_jira_key(ref: str) -> str:
    pattern = re.compile(r"([A-Z][A-Z0-9]+-\d+)")
    match = pattern.search(ref.strip().upper())
    if not match:
        raise ValueError("Invalid Jira issue reference (expected ABC-123 or URL containing it)")

    return match.group(1)
