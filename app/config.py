from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict
import dotenv


dotenv.load_dotenv()


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    mode: str
    dev_email_listened_to: str

    google_client_id: str
    google_client_secret: str
    google_refresh_token: str

    db_url: str
    anthropic_api_key: str

    classifier_model: str
    assistant_model: str

    poll_interval_second: int
    poll_max_results: int

    message_handling_max_attempts: int


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()