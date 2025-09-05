from enum import StrEnum


class SlackIcon(StrEnum):
    # circles
    RED_CIRCLE = "🔴"
    BLUE_CIRCLE = "🔵"
    GREEN_CIRCLE = "🟢"

    # symbols / UI
    PIN = "📌"
    BOX = "📦"
    STAR = "⭐"
    CHART = "📊"
    CLOCK = "🕒"
    LABEL = "🏷"
    MEGAPHONE = "📣"

    # people
    USER = "👤"

    # vacation / absence reasons
    OTHER = "📎"
    DAY_OFF = "🏷"
    HOLIDAY = "🎉"
    VACATION = "🏝"
    SICK_LEAVE = "🤒"
    OUT_OF_OFFICE = "📌"
