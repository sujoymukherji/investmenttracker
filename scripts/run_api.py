from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import uvicorn


if __name__ == "__main__":
    # Runtime host/port are environment-driven so the same entrypoint works
    # for local development and container deployments.
    host = os.getenv("APP_HOST", "127.0.0.1")
    port = int(os.getenv("APP_PORT", "8000"))
    uvicorn.run(
        "investment_tracker.api.main:app",
        host=host,
        port=port,
        reload=False,
        app_dir=str(SRC),
    )
