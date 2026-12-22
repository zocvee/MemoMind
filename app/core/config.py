from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import Literal

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        hide_input_in_errors=True
    )
        # 运行环境
    APP_ENV: Literal[
        "development",
        "testing",
        "production"
    ] = "development"
    #JWT 配置
    SECRET_KEY: str = Field(min_length=1)
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, gt=0)
    #redis设置
    REDIS_CONNECT_TIMEOUT: float = Field(default=0.2, gt=0)
    REDIS_URL: str = "redis://127.0.0.1:6379/0"
    REDIS_TIMEOUT: float = Field(default=0.3, gt=0)
    #数据库设置
    DATABASE_URL: str = Field(min_length=1)
    DB_POOL_SIZE: int = Field(default=5, gt=0)
    DB_MAX_OVERFLOW: int = Field(default=2, ge=0)
    DB_POOL_TIMEOUT: int = Field(default=3, gt=0)
    DB_CONNECT_TIMEOUT: int = Field(default=3, gt=0)

settings = Settings()