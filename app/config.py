from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "XYJ Group13 AI Console"
    app_env: str = "dev"
    app_host: str = "127.0.0.1"
    app_port: int = 8090

    db_host: str = "127.0.0.1"
    db_port: int = 3306
    db_name: str = "xiangyijiadatabase"
    db_user: str = "root"
    db_password: str = "123456"

    ai_provider: str = "mock"
    ai_model: str = "demo-analyst"
    ai_base_url: str = "https://api.openai.com/v1"
    ai_api_key: str = ""
    ai_temperature: float = 0.2

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def database_url(self) -> str:
        return (
            f"mysql+pymysql://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}?charset=utf8mb4"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
