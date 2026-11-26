from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./expense_tracker.db"
    SECRET_KEY: str = "change-me-in-env-file"

    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()