from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from investment_tracker.config import load_config
from investment_tracker.db import DuckDbStore
from investment_tracker.storage import EXPORT_FILES


REQUIRED_TABLES = {
    "users",
    "investors",
    "accounts",
    "instruments",
    "transactions",
    "holdings",
    "tax_lots",
    "documents",
    "import_batches",
    "price_observations",
    "payment_schedules",
    "payment_events",
    "research_observations",
    "recommendation_runs",
    "report_requests",
    "background_jobs",
    "audit_events",
}


def main() -> int:
    config = load_config()
    if not config.storage.duckdb_path.exists():
        raise SystemExit(f"DuckDB file does not exist: {config.storage.duckdb_path}")

    store = DuckDbStore(config.storage.duckdb_path)
    try:
        tables = {
            row[0]
            for row in store.connection.execute(
                """
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'main'
                """
            ).fetchall()
        }
        missing = sorted(REQUIRED_TABLES - tables)
        if missing:
            raise SystemExit(f"Missing required tables: {', '.join(missing)}")
        migration_count = store.connection.execute("SELECT COUNT(*) FROM schema_migrations").fetchone()[0]
        if migration_count < 1:
            raise SystemExit("No migrations recorded")
    finally:
        store.close()

    missing_exports = [name for name in EXPORT_FILES if not (config.storage.export_dir / name).exists()]
    if missing_exports:
        raise SystemExit(f"Missing export placeholders: {', '.join(missing_exports)}")

    print("Local store verification passed")
    print(f"  DuckDB: {config.storage.duckdb_path}")
    print(f"  Required tables: {len(REQUIRED_TABLES)}")
    print(f"  Export placeholders: {len(EXPORT_FILES)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

