from typing import Final, Mapping

from apps.projects.schema.project_settings import ProjectSettingsSchema
from apps.projects.schema.projects import ProjectSchema
from apps.sprints.schema.sprint_tasks.base import SprintTaskSchema
from apps.sprints.schema.sprints.base import FullSprintSchema
from apps.sprints.schema.sprints.capacity import SprintCapacitySchema
from apps.users.constants.user_vacation_reason import UserVacationReason
from apps.users.schema.user_vacations import UserVacationSchema
from apps.users.schema.users import FullUserSchema
from libs.core.dates import get_overlap_days
from libs.core.estimate import format_estimate
from libs.core.frontend import build_frontend_sprint_url
from libs.core.percent import format_percent
from services.slack.builder.components import build_for_your_info_mentions_blocks
from services.slack.builder.format import (
    format_slack_url,
    format_slack_mention,
    format_slack_progress,
    format_slack_timestamp,
    format_slack_date_range,
)
from services.slack.builder.icons import SlackIcon
from services.slack.builder.schema import (
    Block,
    BlockType,
    BlockText,
    BlockField,
    BlockElement,
    BlocksPayload,
)
from services.trackers.tools import build_tracker_task_url

MAX_VISIBLE_TASKS = 19
TASKS_BLOCK_HEADER = f"{SlackIcon.PIN} *Tasks:*"


def get_overload_icon(delta: float) -> SlackIcon:
    if delta > 0:
        return SlackIcon.RED_CIRCLE
    if delta < 0:
        return SlackIcon.BLUE_CIRCLE

    return SlackIcon.GREEN_CIRCLE


def format_user_title(user: FullUserSchema) -> str:
    return f"{SlackIcon.USER} {format_slack_mention(user.slack_id)} — *{user.role.name}*"


def format_overload_text(delta: float) -> str:
    return f"{format_estimate(delta)} {get_overload_icon(delta)}"


def format_task_markdown_line(task: SprintTaskSchema) -> str:
    url = build_tracker_task_url(task.key, task.tracker)
    url_text = f"{task.key} {task.name}" if task.name else task.key
    result = f"• {format_slack_url(url, url_text)} — *{format_estimate(task.estimate)}*"

    if task.important:
        result += f" {SlackIcon.STAR}"

    return result


VACATION_REASON_TO_MARKDOWN: Final[Mapping[UserVacationReason, str]] = {
    UserVacationReason.OTHER: f"{SlackIcon.OTHER} *Other*",
    UserVacationReason.DAY_OFF: f"{SlackIcon.DAY_OFF} *Day off*",
    UserVacationReason.HOLIDAY: f"{SlackIcon.HOLIDAY} *Holiday*",
    UserVacationReason.VACATION: f"{SlackIcon.VACATION} *Vacation*",
    UserVacationReason.SICK_LEAVE: f"{SlackIcon.SICK_LEAVE} *Sick leave*",
    UserVacationReason.OUT_OF_OFFICE: f"{SlackIcon.OUT_OF_OFFICE} *OOO*",
}


def format_vacation_markdown_line(vacation: UserVacationSchema) -> str:
    reason = VACATION_REASON_TO_MARKDOWN[vacation.reason]
    date_range = format_slack_date_range(vacation.start_date, vacation.end_date)
    return f"• {reason} {date_range}"


def vacation_overlaps_sprint(vacation: UserVacationSchema, sprint: FullSprintSchema) -> bool:
    return get_overlap_days(vacation.start_date, vacation.end_date, sprint.start_date, sprint.end_date) > 0


def build_user_tasks_block(tasks: list[SprintTaskSchema]) -> Block:
    if not tasks:
        return Block(
            type=BlockType.SECTION,
            text=BlockText.build_markdown(f"{TASKS_BLOCK_HEADER}\n_No tasks assigned_"),
        )

    visible_tasks = tasks[:MAX_VISIBLE_TASKS]
    tasks_markdown = "\n".join(format_task_markdown_line(task) for task in visible_tasks)

    hidden_count = len(tasks) - len(visible_tasks)
    if hidden_count:
        tasks_markdown += f"\n_… and {hidden_count} more tasks hidden_"

    return Block(
        type=BlockType.SECTION,
        text=BlockText.build_markdown(f"{TASKS_BLOCK_HEADER}\n{tasks_markdown}"),
    )


def build_user_capacity_block(user: FullUserSchema, capacity: SprintCapacitySchema) -> Block:
    return Block(
        type=BlockType.SECTION,
        fields=[
            BlockField.build_markdown(format_user_title(user)),
            BlockField.build_markdown(f"*Utilization:* {format_percent(capacity.utilization)}"),
            BlockField.build_markdown(f"*Plan:* {format_estimate(capacity.plan)}"),
            BlockField.build_markdown(f"*Fact:* {format_estimate(capacity.fact)}"),
            BlockField.build_markdown(f"*Overload:* {format_overload_text(capacity.delta)}"),
        ],
    )


def build_footer_blocks() -> list[Block]:
    return [
        Block(type=BlockType.DIVIDER),
        Block(
            type=BlockType.CONTEXT,
            elements=[BlockElement.build_markdown(f"{SlackIcon.CLOCK} {format_slack_timestamp()}")],
        ),
    ]


class SprintCapacityReportBuilder:
    def __init__(
            self,
            *,
            sprint: FullSprintSchema,
            project: ProjectSchema,
            total_capacity: SprintCapacitySchema,
            project_settings: ProjectSettingsSchema,
            capacity_by_user: dict[int, SprintCapacitySchema],
            sprint_tasks_by_user: dict[int, list[SprintTaskSchema]],
    ):
        self.sprint = sprint
        self.project = project
        self.total_capacity = total_capacity
        self.project_settings = project_settings
        self.capacity_by_user = capacity_by_user
        self.sprint_tasks_by_user = sprint_tasks_by_user

    # ---------- header ----------

    def build_header_blocks(self) -> list[Block]:
        return [
            Block(
                type=BlockType.HEADER,
                text=BlockText.build_plain(
                    f"{SlackIcon.CHART} Planned capacity for project: {self.project.name}"
                ),
            )
        ]

    # ---------- mentions ----------

    def build_for_your_info_blocks(self) -> list[Block]:
        return build_for_your_info_mentions_blocks(self.project_settings.slack_mentions)

    # ---------- summary ----------

    def build_total_sprint_capacity_blocks(self) -> list[Block]:
        capacity = self.total_capacity
        return [
            Block(
                type=BlockType.SECTION,
                fields=[
                    BlockField.build_markdown(f"*Sprint:* {self.sprint.name}"),
                    BlockField.build_markdown(
                        f"*Dates:* {format_slack_date_range(self.sprint.start_date, self.sprint.end_date)}"
                    ),
                    BlockField.build_markdown(f"*Plan:* {format_estimate(capacity.plan)}"),
                    BlockField.build_markdown(f"*Fact:* {format_estimate(capacity.fact)}"),
                    BlockField.build_markdown(f"*Overload:* {format_overload_text(capacity.delta)}"),
                    BlockField.build_markdown(f"*Utilization:* {format_percent(capacity.utilization)}"),
                ],
            ),
            Block(
                type=BlockType.SECTION,
                text=BlockText.build_markdown(f"Progress: {format_slack_progress(capacity.utilization)}"),
            ),
        ]

    # ---------- actions ----------

    def build_actions_blocks(self) -> list[Block]:
        sprint_url = build_frontend_sprint_url(self.project.id, self.sprint.id)
        return [
            Block(
                type=BlockType.ACTIONS,
                elements=[BlockElement.build_button("📑 Open planner", sprint_url)],
            )
        ]

    # ---------- users ----------

    def build_users_blocks(self) -> list[Block]:
        blocks: list[Block] = []
        for user in self.sprint.users:
            user_capacity = self.capacity_by_user.get(user.id)
            if not user_capacity:
                continue

            blocks.extend(
                [
                    Block(type=BlockType.DIVIDER),
                    build_user_capacity_block(user, user_capacity),
                    build_user_tasks_block(self.sprint_tasks_by_user.get(user.id, [])),
                ]
            )

        return blocks

    # ---------- vacations ----------

    def build_user_vacations_blocks(self) -> list[Block]:
        vacation_lines: list[str] = []

        for user in self.sprint.users:
            user_vacations = [
                vacation
                for vacation in user.vacations
                if vacation_overlaps_sprint(vacation, self.sprint)
            ]
            if not user_vacations:
                continue

            vacation_lines.append(format_user_title(user))
            vacation_lines.extend(format_vacation_markdown_line(vacation) for vacation in user_vacations)
            vacation_lines.append("\n")

        if not vacation_lines:
            return []

        markdown_text = "\n".join(vacation_lines).strip()

        return [
            Block(type=BlockType.DIVIDER),
            Block(
                type=BlockType.SECTION,
                text=BlockText.build_markdown(f"{SlackIcon.VACATION} *Vacations & Time off:*\n\n{markdown_text}"),
            ),
        ]

    # ---------- entry point ----------

    def build(self) -> BlocksPayload:
        return BlocksPayload(
            blocks=[
                *self.build_header_blocks(),
                *self.build_for_your_info_blocks(),
                *self.build_total_sprint_capacity_blocks(),
                *self.build_actions_blocks(),
                *self.build_users_blocks(),
                *self.build_user_vacations_blocks(),
                *build_footer_blocks(),
            ]
        )
