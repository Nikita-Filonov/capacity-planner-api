from enum import Enum
from typing import Self

from pydantic import BaseModel


class ContentType(str, Enum):
    MARKDOWN = "mrkdwn"
    PLAIN_TEXT = "plain_text"


class BlockType(str, Enum):
    HEADER = "header"
    SECTION = "section"
    CONTEXT = "context"
    ACTIONS = "actions"
    DIVIDER = "divider"


class BlockElementType(str, Enum):
    BUTTON = "button"
    MARKDOWN = "mrkdwn"


class BlockText(BaseModel):
    type: ContentType
    text: str
    emoji: bool | None = None

    @classmethod
    def build_plain(cls, text: str, emoji: bool = True) -> Self:
        return BlockText(type=ContentType.PLAIN_TEXT, text=text, emoji=emoji)

    @classmethod
    def build_markdown(cls, text: str) -> Self:
        return BlockText(type=ContentType.MARKDOWN, text=text)


class BlockField(BaseModel):
    type: ContentType
    text: str

    @classmethod
    def build_markdown(cls, text: str) -> Self:
        return BlockField(type=ContentType.MARKDOWN, text=text)


class BlockElement(BaseModel):
    url: str | None = None
    type: BlockElementType
    text: BlockText | str | None = None

    @classmethod
    def build_button(cls, text: str, url: str) -> Self:
        return BlockElement(
            url=url,
            type=BlockElementType.BUTTON,
            text=BlockText.build_plain(text),
        )

    @classmethod
    def build_markdown(cls, text: str) -> Self:
        return BlockElement(type=BlockElementType.MARKDOWN, text=text)


class Block(BaseModel):
    type: BlockType
    text: BlockText | None = None
    fields: list[BlockField] | None = None
    elements: list[BlockElement] | None = None


class BlocksPayload(BaseModel):
    blocks: list[Block]
