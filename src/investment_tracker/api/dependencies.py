from __future__ import annotations

from collections.abc import Generator

from fastapi import Request

from investment_tracker.db import DuckDbStore


def get_store(request: Request) -> DuckDbStore:
    return request.app.state.store


def lifespan_store(app) -> Generator[DuckDbStore, None, None]:
    store = app.state.store
    try:
        yield store
    finally:
        store.close()

