from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import duckdb


MIGRATIONS_DIR = Path(__file__).resolve().parent / "migrations"


@dataclass(frozen=True)
class Migration:
    version: str
    path: Path
    sql: str


class DuckDbStore:
    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._connection: duckdb.DuckDBPyConnection | None = None

    @property
    def connection(self) -> duckdb.DuckDBPyConnection:
        if self._connection is None:
            self._connection = duckdb.connect(str(self.database_path))
        return self._connection

    def close(self) -> None:
        if self._connection is not None:
            self._connection.close()
            self._connection = None

    def initialize(self) -> list[str]:
        self._ensure_migration_table()
        applied: list[str] = []
        existing = {
            row[0]
            for row in self.connection.execute(
                "SELECT version FROM schema_migrations ORDER BY version"
            ).fetchall()
        }
        for migration in self._load_migrations():
            if migration.version in existing:
                continue
            self.connection.execute("BEGIN TRANSACTION")
            try:
                self.connection.execute(migration.sql)
                self.connection.execute(
                    "INSERT INTO schema_migrations (version, name) VALUES (?, ?)",
                    [migration.version, migration.path.name],
                )
                self.connection.execute("COMMIT")
                applied.append(migration.version)
            except Exception:
                self.connection.execute("ROLLBACK")
                raise
        return applied

    def health_check(self) -> dict[str, object]:
        table_count = self.connection.execute(
            """
            SELECT COUNT(*)
            FROM information_schema.tables
            WHERE table_schema = 'main'
            """
        ).fetchone()[0]
        migration_count = self.connection.execute("SELECT COUNT(*) FROM schema_migrations").fetchone()[0]
        return {
            "database_path": str(self.database_path),
            "table_count": table_count,
            "migration_count": migration_count,
        }

    def _ensure_migration_table(self) -> None:
        self.connection.execute(
            """
            CREATE TABLE IF NOT EXISTS schema_migrations (
                version VARCHAR PRIMARY KEY,
                name VARCHAR NOT NULL,
                applied_at TIMESTAMP NOT NULL DEFAULT current_timestamp
            )
            """
        )

    def _load_migrations(self) -> list[Migration]:
        migrations: list[Migration] = []
        for path in sorted(MIGRATIONS_DIR.glob("*.sql")):
            version = path.name.split("_", 1)[0]
            migrations.append(Migration(version=version, path=path, sql=path.read_text(encoding="utf-8")))
        return migrations

