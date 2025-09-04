from enum import StrEnum


class Tracker(StrEnum):
    JIRA = "JIRA"
    YOUTRACK = "YOUTRACK"


class TrackerFieldType(StrEnum):
    ASSIGNEE = "assignee"
    ESTIMATE = "estimate"
