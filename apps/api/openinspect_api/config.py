from __future__ import annotations

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="OPENINSPECT_", env_file=".env", extra="ignore")
    env: str = "development"
    database_url: str = "sqlite:///./openinspect.db"
    object_root: str = "./object-store"
    jwt_secret: str = "development-only-change-me-32-bytes-minimum"
    access_token_minutes: int = 60
    allowed_origins: str = "http://localhost:3000"

    def validate_runtime_security(self) -> None:
        """Fail closed for settings that would make a deployment public by default."""
        if self.env.lower() not in {"production", "prod"}:
            return
        secret = self.jwt_secret.strip()
        if (
            not secret
            or secret == "development-only-change-me-32-bytes-minimum"
            or len(secret) < 32
        ):
            raise ValueError(
                "OPENINSPECT_JWT_SECRET must be a unique value of at least 32 characters in production"
            )
        if not 1 <= self.access_token_minutes <= 60:
            raise ValueError(
                "OPENINSPECT_ACCESS_TOKEN_MINUTES must be between 1 and 60 in production"
            )
        origins = {origin.strip() for origin in self.allowed_origins.split(",") if origin.strip()}
        if not origins or "*" in origins:
            raise ValueError("OPENINSPECT_ALLOWED_ORIGINS must list explicit origins in production")

    @property
    def object_path(self) -> Path:
        path = Path(self.object_root)
        path.mkdir(parents=True, exist_ok=True)
        return path


settings = Settings()
settings.validate_runtime_security()
