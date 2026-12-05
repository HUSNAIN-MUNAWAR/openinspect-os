from __future__ import annotations

import pytest

from openinspect_api.config import Settings


def test_production_settings_reject_known_secret() -> None:
    settings = Settings(env="production")
    with pytest.raises(ValueError, match="unique value"):
        settings.validate_runtime_security()


def test_production_settings_accept_explicit_secure_values() -> None:
    settings = Settings(
        env="production",
        jwt_secret="a" * 48,
        access_token_minutes=30,
        allowed_origins="https://inspect.example.com",
    )
    settings.validate_runtime_security()


def test_production_settings_reject_wildcard_origin() -> None:
    settings = Settings(
        env="production",
        jwt_secret="a" * 48,
        allowed_origins="*",
    )
    with pytest.raises(ValueError, match="explicit origins"):
        settings.validate_runtime_security()
