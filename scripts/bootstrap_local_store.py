from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from investment_tracker.config import load_config
from investment_tracker.db import DuckDbStore
from investment_tracker.storage import bootstrap_storage


def main() -> int:
    config = load_config()
    storage_result = bootstrap_storage(
        config.storage,
        allow_repo_private_data=config.allow_real_data_in_repository,
    )

    store = DuckDbStore(storage_result.duckdb_path)
    try:
        applied = store.initialize()
        health = store.health_check()
    finally:
        store.close()

    print("Storage initialized")
    print(f"  DuckDB: {storage_result.duckdb_path}")
    print(f"  Created directories: {len(storage_result.created_dirs)}")
    print(f"  Export placeholders: {len(storage_result.export_placeholders)}")
    print("Database initialized")
    print(f"  Applied migrations: {', '.join(applied) if applied else 'none'}")
    print(f"  Tables: {health['table_count']}")
    print(f"  Migrations: {health['migration_count']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

