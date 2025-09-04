import re


def get_jira_key(ref: str) -> str:
    pattern = re.compile(r"([A-Z][A-Z0-9]+-\d+)")
    match = pattern.search(ref.strip().upper())
    if not match:
        raise ValueError("Invalid Jira issue reference (expected ABC-123 or URL containing it)")

    return match.group(1)


def get_safe_jira_value(value: str) -> str:
    return value if value.isdigit() else f'"{value}"'


def build_jira_jql(
        sprint_id: str | None = None,
        project_id: str | None = None,
        issue_type_ids: list[str] | None = None,
) -> str:
    clauses: list[str] = []
    if sprint_id:
        clauses.append(f"sprint = {get_safe_jira_value(sprint_id)}")

    if project_id:
        clauses.append(f"project = {get_safe_jira_value(project_id)}")

    if issue_type_ids:
        clauses.append(f"issuetype in ({','.join(issue_type_ids)})")

    return " AND ".join(clauses)
