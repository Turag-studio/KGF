from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "sqlite:///./ai_commander.db"

    jwt_secret_key: str = "change-me-to-a-random-secret"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 30

    cors_origins: str = "http://localhost:5173"

    google_sheets_webapp_url: str = ""
    google_sheets_sync_interval_minutes: int = 3
    google_sheets_sync_enabled: bool = False

    seed_business_name: str = "Turag Studio"
    seed_owner_email: str = "owner@turag.com"
    seed_owner_password: str = "change-me"
    seed_packing_email: str = "packing@turag.com"
    seed_packing_password: str = "change-me"
    seed_inventory_email: str = "inventory@turag.com"
    seed_inventory_password: str = "change-me"

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
