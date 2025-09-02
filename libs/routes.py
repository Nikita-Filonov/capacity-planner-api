from enum import Enum


class APIRoutes(str, Enum):
    USERS = '/users'
    ROLES = '/roles'
    SPRINTS = '/sprints'
    PROJECTS = '/projects'
    SPRINT_TASKS = '/sprint-tasks'
    USER_VACATIONS = '/user-vacations'
    PROJECT_SETTINGS = '/project-settings'
    ROLE_TRACKER_RULES = '/role-tracker-rules'

    def as_tag(self) -> str:
        return self[1:]
