from pydantic import BaseModel, SecretStr, ConfigDict


class PostgresConfig(BaseModel):
    model_config = ConfigDict(frozen=True)

    port: int = 5432
    host: str
    driver: str = "postgresql+asyncpg"
    database: str
    username: str
    password: SecretStr

    @property
    def url(self) -> str:
        password = self.password.get_secret_value()
        return f"{self.driver}://{self.username}:{password}@{self.host}:{self.port}/{self.database}"
