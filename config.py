from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from libs.config.jira import JiraConfig
from libs.config.postgres import PostgresConfig


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        extra="allow",
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter=".",
    )

    app_url: str = Field(default="http://localhost:3000")
    app_name: str = Field(default="Capacity Planner API")
    app_logo_path: str = Field(default="/static/logo.png")

    jira: JiraConfig | None = None
    postgres: PostgresConfig


settings = Settings()
