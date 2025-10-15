from pathlib import Path
from pydantic import computed_field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    api_prefix: str = "/api/v1"
    db_name: str = "cleaning_sessions.db"
    db_dir: str = "./data"

    @computed_field
    @property
    def db_url(self) -> str:
        abs_file = (Path(self.db_dir) / self.db_name).absolute()
        return f"sqlite:///{abs_file.as_posix()}"

    def ensure_db_dir_exists(self) -> None:
        dir_path = Path(self.db_dir)
        if not dir_path.exists():
            dir_path.mkdir(parents=True, exist_ok=True)
        elif not dir_path.is_dir():
            raise RuntimeError(f"{dir_path} exists but it's not a folder")

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
