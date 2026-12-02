from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    telegram_bot_token: str = ""
    telegram_chat_id: str = ""

    browser_base_url: str = "http://127.0.0.1:8765"
    browser_poll_seconds: float = 15.0
    browser_headless: bool = True
    browser_storage_state: str = "storage_state.json"

    api_endpoint: str = "http://127.0.0.1:8766/slots/next"
    api_poll_seconds: float = 20.0
    api_site_ids: str = "alpha,beta,gamma"

    def site_id_list(self) -> tuple[str, ...]:
        parts = [part.strip() for part in self.api_site_ids.split(",")]
        return tuple(part for part in parts if part)


@lru_cache
def get_settings() -> Settings:
    return Settings()
