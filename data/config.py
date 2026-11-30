from typing import Annotated

from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    """Typed settings read from environment variables and the .env file."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    bot_token: SecretStr  # Token from @BotFather
    admins: Annotated[list[int], NoDecode] = []  # Telegram user IDs of admins
    redis_url: str | None = None  # e.g. redis://localhost:6379/0 (empty -> in-memory FSM)

    @field_validator("admins", mode="before")
    @classmethod
    def split_admins(cls, value: object) -> object:
        # ADMINS=123,456 -> [123, 456]
        if isinstance(value, str):
            return [int(item) for item in value.split(",") if item.strip()]
        return value

    @field_validator("redis_url", mode="before")
    @classmethod
    def empty_to_none(cls, value: object) -> object:
        return value or None


settings = Settings()

# Shortcuts kept for convenient imports: `from data.config import ADMINS`
BOT_TOKEN = settings.bot_token.get_secret_value()
ADMINS = settings.admins
REDIS_URL = settings.redis_url
