from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from investment_tracker.config import REPO_ROOT, StorageConfig


PRIVATE_SUBDIRS = (
    "imports",
    "documents",
    "raw-provider-payloads",
    "reports",
)

EXPORT_FILES = (
    "transactions.csv",
    "holdings.csv",
    "portfolio_summary.csv",
    "capital_gains_estimate.csv",
    "tax_estimate.csv",
    "market_prices.csv",
)


@dataclass(frozen=True)
class StorageBootstrapResult:
    duckdb_path: Path
    created_dirs: tuple[Path, ...]
    export_placeholders: tuple[Path, ...]


def _is_under(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def validate_private_paths(config: StorageConfig, allow_repo_private_data: bool = False) -> None:
    """Refuse unsafe local data paths.

    Data may live under the ignored ./data folder or outside the repository.
    It must not be placed in tracked source/config/output folders.
    """

    allowed_repo_data = (REPO_ROOT / "data").resolve()
    for path in (config.duckdb_path, config.data_dir, config.export_dir, config.backup_dir):
        resolved = path.resolve()
        if _is_under(resolved, REPO_ROOT) and not _is_under(resolved, allowed_repo_data):
            if not allow_repo_private_data:
                raise ValueError(
                    f"Private data path {resolved} must be under ignored {allowed_repo_data} "
                    "or outside the repository."
                )


def bootstrap_storage(config: StorageConfig, allow_repo_private_data: bool = False) -> StorageBootstrapResult:
    validate_private_paths(config, allow_repo_private_data)
    created_dirs: list[Path] = []
    for directory in (
        config.duckdb_path.parent,
        config.data_dir,
        config.export_dir,
        config.backup_dir,
        *(config.data_dir / name for name in PRIVATE_SUBDIRS),
    ):
        before = directory.exists()
        directory.mkdir(parents=True, exist_ok=True)
        if not before:
            created_dirs.append(directory)

    export_placeholders: list[Path] = []
    for filename in EXPORT_FILES:
        path = config.export_dir / filename
        if not path.exists():
            path.write_text("# generated export placeholder - do not edit directly\n", encoding="utf-8")
            export_placeholders.append(path)

    return StorageBootstrapResult(
        duckdb_path=config.duckdb_path,
        created_dirs=tuple(created_dirs),
        export_placeholders=tuple(export_placeholders),
    )

