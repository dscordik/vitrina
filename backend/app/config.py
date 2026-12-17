from pathlib import Path
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str
    ACCESS_TOKEN_MINUTES: int = 1440
    ALGORITHM: str = 'HS256'
    MAX_BUSINESSES_PER_USER: int = 5

    model_config = SettingsConfigDict(env_file=Path(__file__).parent.parent / '.env', extra='ignore')

    @field_validator('DATABASE_URL')
    @classmethod
    def postgres_scheme(cls, value: str) -> str:
        if value.startswith('postgres://'):
            value = 'postgresql://' + value[len('postgres://'):]
        if value.startswith('postgresql://'):
            value = 'postgresql+psycopg2://' + value[len('postgresql://'):]
        return value

settings = Settings()