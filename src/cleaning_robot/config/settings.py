from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    api_prefix: str = "/api/v1"
    db_url: str = "sqlite:///./cleaning_sessions.db"
    map_storage: str = "in_memory"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
