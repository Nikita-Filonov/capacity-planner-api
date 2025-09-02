from services.slack.builder.format import format_slack_mention
from services.slack.builder.icons import SlackIcon
from services.slack.builder.schema import Block, BlockType, BlockElement


def build_for_your_info_mentions_blocks(slack_ids: list[str]) -> list[Block]:
    if not slack_ids:
        return []

    mentions = " ".join(format_slack_mention(slack_id) for slack_id in slack_ids)
    return [
        Block(
            type=BlockType.CONTEXT,
            elements=[BlockElement.build_markdown(f"{SlackIcon.MEGAPHONE} *FYI:* {mentions}")]
        )
    ]
