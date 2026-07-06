from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from investment_tracker.api.errors import add_error_handlers
from investment_tracker.api.profile_routes import router as profile_router
from investment_tracker.api.routes import register_crud_routes
from investment_tracker.config import load_config
from investment_tracker.db import DuckDbStore
from investment_tracker.storage import bootstrap_storage


WEB_DIR = __import__("pathlib").Path(__file__).resolve().parents[1] / "web" / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    config = load_config()
    bootstrap_storage(config.storage, allow_repo_private_data=config.allow_real_data_in_repository)
    store = DuckDbStore(config.storage.duckdb_path)
    store.initialize()
    app.state.config = config
    app.state.store = store
    try:
        yield
    finally:
        store.close()


def create_app() -> FastAPI:
    app = FastAPI(
        title="Investment Tracker API",
        version="0.1.0",
        description="Local personal investment tracker CRUD API backed by DuckDB.",
        lifespan=lifespan,
    )
    add_error_handlers(app)
    app.include_router(profile_router)
    register_crud_routes(app)
    if WEB_DIR.exists():
        app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")

    @app.get("/health")
    def health():
        store: DuckDbStore = app.state.store
        config = app.state.config
        db_health = store.health_check()
        return {
            "status": "ok",
            "database": db_health,
            "storage": {
                "duckdb_path": str(config.storage.duckdb_path),
                "data_dir": str(config.storage.data_dir),
                "export_dir": str(config.storage.export_dir),
                "backup_dir": str(config.storage.backup_dir),
            },
        }

    @app.get("/", include_in_schema=False)
    def root():
        return RedirectResponse(url="/profile")

    @app.get("/profile", include_in_schema=False)
    def profile_screen():
        return FileResponse(WEB_DIR / "profile.html")

    @app.get("/profile.css", include_in_schema=False)
    def profile_css():
        return FileResponse(WEB_DIR / "profile.css")

    @app.get("/profile.js", include_in_schema=False)
    def profile_js():
        return FileResponse(WEB_DIR / "profile.js")

    return app


app = create_app()
