from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file="../../.env", extra="ignore")

    database_url: str = "postgresql+psycopg://vendortrust:vendortrust_dev@127.0.0.1:5432/vendortrust"
    test_database_url: str = "postgresql+psycopg://vendortrust:vendortrust_dev@127.0.0.1:5432/vendortrust_test"
    redis_url: str = "redis://127.0.0.1:6381/2"
    jwt_secret: str = "vendortrust-dev-secret-key-min-32-chars-change-prod"
    jwt_algorithm: str = "HS256"
    api_port: int = 5102
    cors_origins: str = "http://localhost:5103"


settings = Settings()
