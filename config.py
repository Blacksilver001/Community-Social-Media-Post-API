from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Application configuration loaded from environment variables / .env file.
    Using pydantic-settings keeps secrets out of source code (12-factor app style).
    """
    database_url: str = "sqlite+aiosqlite:///./social.db"
    secret_key: str = "CHANGE_ME"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    class Config:
        env_file = ".env"


settings = Settings()
