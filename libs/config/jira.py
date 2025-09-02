from pydantic import BaseModel, HttpUrl, SecretStr, EmailStr


class JiraConfig(BaseModel):
    email: EmailStr
    api_url: HttpUrl
    api_token: SecretStr
    api_version: int
