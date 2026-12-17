from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="ORDER_API_", env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./order_api.db"
    log_level: str = "INFO"


def get_settings() -> Settings:
    return Settings()
