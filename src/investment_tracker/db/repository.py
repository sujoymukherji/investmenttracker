from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from typing import Any
from uuid import uuid4

import duckdb

from investment_tracker.api.errors import ApiError
from investment_tracker.db import DuckDbStore


def _json_default(value: Any) -> str:
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    raise TypeError(f"Unsupported JSON value: {type(value)!r}")


def to_db_value(value: Any) -> Any:
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, (dict, list)):
        return json.dumps(value, default=_json_default)
    return value


def from_db_value(value: Any) -> Any:
    if isinstance(value, str):
        stripped = value.strip()
        if stripped.startswith("{") or stripped.startswith("["):
            try:
                return json.loads(stripped)
            except json.JSONDecodeError:
                return value
    return value


@dataclass(frozen=True)
class ResourceSpec:
    name: str
    table: str
    create_columns: tuple[str, ...]
    update_columns: tuple[str, ...]
    read_columns: tuple[str, ...]
    default_order: str = "created_at DESC"


class CrudRepository:
    def __init__(self, store: DuckDbStore, spec: ResourceSpec) -> None:
        self.store = store
        self.spec = spec

    @property
    def connection(self) -> duckdb.DuckDBPyConnection:
        return self.store.connection

    def list(self, limit: int = 100, offset: int = 0) -> list[dict[str, Any]]:
        limit = min(max(limit, 1), 500)
        offset = max(offset, 0)
        sql = (
            f"SELECT {self._columns_sql(self.spec.read_columns)} "
            f"FROM {self.spec.table} ORDER BY {self.spec.default_order} LIMIT ? OFFSET ?"
        )
        rows = self.connection.execute(sql, [limit, offset]).fetchall()
        return [self._row_to_dict(row) for row in rows]

    def get(self, item_id: str) -> dict[str, Any]:
        sql = f"SELECT {self._columns_sql(self.spec.read_columns)} FROM {self.spec.table} WHERE id = ?"
        row = self.connection.execute(sql, [item_id]).fetchone()
        if row is None:
            raise ApiError(404, "NOT_FOUND", f"{self.spec.name} not found", {"id": item_id})
        return self._row_to_dict(row)

    def create(self, data: dict[str, Any]) -> dict[str, Any]:
        item_id = data.get("id") or str(uuid4())
        payload = {"id": item_id, **{key: data.get(key) for key in self.spec.create_columns if key in data}}
        columns = tuple(payload.keys())
        placeholders = ", ".join("?" for _ in columns)
        sql = f"INSERT INTO {self.spec.table} ({self._columns_sql(columns)}) VALUES ({placeholders})"
        try:
            self.connection.execute(sql, [to_db_value(payload[col]) for col in columns])
        except duckdb.ConstraintException as exc:
            raise ApiError(409, "CONSTRAINT_VIOLATION", f"Could not create {self.spec.name}", {"detail": str(exc)}) from exc
        return self.get(item_id)

    def update(self, item_id: str, data: dict[str, Any]) -> dict[str, Any]:
        self.get(item_id)
        payload = {key: value for key, value in data.items() if key in self.spec.update_columns}
        if not payload:
            return self.get(item_id)
        if "updated_at" in self.spec.read_columns:
            payload["updated_at"] = datetime.utcnow()
        assignments = ", ".join(f"{column} = ?" for column in payload)
        sql = f"UPDATE {self.spec.table} SET {assignments} WHERE id = ?"
        try:
            self.connection.execute(sql, [to_db_value(value) for value in payload.values()] + [item_id])
        except duckdb.ConstraintException as exc:
            raise ApiError(409, "CONSTRAINT_VIOLATION", f"Could not update {self.spec.name}", {"detail": str(exc)}) from exc
        return self.get(item_id)

    def delete(self, item_id: str) -> None:
        self.get(item_id)
        self.connection.execute(f"DELETE FROM {self.spec.table} WHERE id = ?", [item_id])

    def _row_to_dict(self, row: tuple[Any, ...]) -> dict[str, Any]:
        return {column: from_db_value(value) for column, value in zip(self.spec.read_columns, row, strict=True)}

    @staticmethod
    def _columns_sql(columns: tuple[str, ...]) -> str:
        return ", ".join(columns)

