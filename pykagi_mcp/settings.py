from __future__ import annotations

import os
from pprint import pprint

from pydantic_settings import BaseSettings
from pydantic_settings import SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env file."""

    model_config = SettingsConfigDict(
        extra='ignore',
        env_file=os.getenv('PYKAGI_MCP_ENV', '.env'),
    )

    # Logging configuration
    LOGGING_LEVEL: str = 'DEBUG'
    LOGGING_FORMAT: str = '[%(asctime)s] {%(filename)s:%(lineno)d} %(levelname)s - %(message)s'

    # Database configuration
    SQLALCHEMY_ECHO: bool = False
    SQLALCHEMY_DATABASE_URI: str = 'sqlite+aiosqlite:///db.sqlite3'

    # Security configuration
    SECRET_KEY: str = 'PYKAGI_MCP'
    PERMANENT_SESSION_LIFETIME_MINUTES: int = 10
    ALGORITHM: str = 'HS256'

    # Kagi API configuration
    # Get your session token from https://kagi.com (DevTools → Application → Cookies → kagi_session)
    # Set this in your .env file or as an environment variable
    KAGI_SESSION_TOKEN: str = ''


settings = Settings()

if __name__ == '__main__':
    print(f'{os.getcwd()=}\n')

    pprint(settings.model_dump(), width=120)
