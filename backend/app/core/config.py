from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    app_name: str = "STRATOS"
    app_env: str = "development"
    debug: bool = True
    cors_origins: list[str] | str = ["http://localhost:3000"]
    database_url: str = (
        "postgresql+psycopg://stratos:stratos_dev_password@localhost:5432/stratos_db"
    )
    grid_api_key: SecretStr | None = None

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: list[str] | str) -> list[str]:
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v

    model_config = SettingsConfigDict(
        env_file="../.env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
