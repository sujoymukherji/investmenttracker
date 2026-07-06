from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class StorageConfig:
    duckdb_path: Path
    data_dir: Path
    export_dir: Path
    backup_dir: Path


@dataclass(frozen=True)
class AppConfig:
    timezone: str
    base_currency: str
    retention_policy: str
    storage: StorageConfig
    document_max_size_mb: int
    allow_real_data_in_repository: bool
    pii_fingerprint_key: str


def _repo_path(value: str | os.PathLike[str]) -> Path:
    path = Path(value)
    if not path.is_absolute():
        path = REPO_ROOT / path
    return path.resolve()


def _get(mapping: dict[str, Any], section: str, key: str, default: Any) -> Any:
    return mapping.get(section, {}).get(key, default)


def load_config(config_path: str | os.PathLike[str] | None = None) -> AppConfig:
    """Load local app configuration.

    Tracked example config contains placeholders only. Real local values should
    be placed in ignored config/app.local.toml or environment variables.
    """

    default_path = REPO_ROOT / "config" / "app.local.toml"
    path = Path(config_path) if config_path else default_path
    data: dict[str, Any] = {}
    if path.exists():
        with path.open("rb") as handle:
            data = tomllib.load(handle)

    duckdb_path = os.getenv("DUCKDB_PATH", _get(data, "storage", "duckdb_path", "./data/investment_tracker.duckdb"))
    data_dir = os.getenv("DATA_DIR", _get(data, "storage", "data_dir", "./data/files"))
    export_dir = os.getenv("EXPORT_DIR", _get(data, "storage", "export_dir", "./data/exports"))
    backup_dir = os.getenv("BACKUP_DIR", _get(data, "storage", "backup_dir", "./data/backups"))

    return AppConfig(
        timezone=os.getenv("APP_TIMEZONE", _get(data, "app", "timezone", "Asia/Kolkata")),
        base_currency=os.getenv("BASE_CURRENCY", _get(data, "app", "base_currency", "INR")),
        retention_policy=os.getenv(
            "RETENTION_POLICY",
            _get(data, "app", "retention_policy", "current_indian_financial_year"),
        ),
        storage=StorageConfig(
            duckdb_path=_repo_path(duckdb_path),
            data_dir=_repo_path(data_dir),
            export_dir=_repo_path(export_dir),
            backup_dir=_repo_path(backup_dir),
        ),
        document_max_size_mb=int(os.getenv("DOCUMENT_MAX_SIZE_MB", _get(data, "documents", "max_size_mb", 25))),
        allow_real_data_in_repository=str(
            os.getenv(
                "ALLOW_REAL_DATA_IN_REPOSITORY",
                _get(data, "privacy", "allow_real_data_in_repository", False),
            )
        ).lower()
        in {"1", "true", "yes"},
        pii_fingerprint_key=os.getenv(
            "PII_FINGERPRINT_KEY",
            _get(data, "privacy", "pii_fingerprint_key", "local-development-placeholder-change-me"),
        ),
    )
