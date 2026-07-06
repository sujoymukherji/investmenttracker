# Investment Tracker

Local personal investment tracker prototype for India-focused portfolio tracking. The app serves a FastAPI backend and a lightweight browser UI backed by DuckDB.

## Current Scope

- Local-only profile selection and profile registration.
- PAN values are not stored directly; the app stores a fingerprint and last four characters.
- Consolidated portfolio screen with add-investment flow.
- Transaction ledger, upcoming SIP/premium schedule list, and placeholder research screen.
- DuckDB-backed datastore with schema migrations applied at startup.

## Privacy Rules

Do not commit personal information, account data, PAN values, policy numbers, imports, generated reports, or real database files. The repository ignores local data paths such as `data/`, `.env`, `config/*.local.*`, DuckDB files, CSV/XLSX/PDF imports, reports, and backups.

Use tracked files only for structure:

- `config/app.example.toml`
- `.env.example`

Put real values in ignored local files:

- `.env`
- `config/app.local.toml`
- a mounted datastore directory

## Configuration

The datastore location is configurable through environment variables. For container deployment, keep database and generated files under `/app/data` and mount that path to a host directory.

| Variable | Default | Purpose |
| --- | --- | --- |
| `APP_PORT` | `8000` | Host port exposed by Docker Compose |
| `APP_TIMEZONE` | `Asia/Kolkata` | Application timezone |
| `BASE_CURRENCY` | `INR` | Default reporting currency |
| `RETENTION_POLICY` | `current_indian_financial_year` | Local retention policy label |
| `INVESTMENT_TRACKER_DATA_PATH` | `./data` | Host directory mounted into the container |
| `DUCKDB_PATH` | `/app/data/investment_tracker.duckdb` | DuckDB file path inside the container |
| `DATA_DIR` | `/app/data/files` | Uploaded/source file storage |
| `EXPORT_DIR` | `/app/data/exports` | Export/report placeholder directory |
| `BACKUP_DIR` | `/app/data/backups` | Backup directory |
| `PII_FINGERPRINT_KEY` | placeholder | Local secret used for PAN fingerprinting |

## Run With Docker Compose

1. Create local environment settings:

   ```powershell
   Copy-Item .env.example .env
   ```

2. Edit `.env` and set a private `PII_FINGERPRINT_KEY`. Optionally set `INVESTMENT_TRACKER_DATA_PATH` to an absolute host path, for example:

   ```text
   INVESTMENT_TRACKER_DATA_PATH=G:/private/investment-tracker-data
   ```

3. Build and start the app:

   ```powershell
   docker compose up --build
   ```

4. Open the UI:

   [http://127.0.0.1:8000/profile](http://127.0.0.1:8000/profile)

5. Check service health:

   [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

DuckDB migrations run automatically during application startup. When the container restarts, the app reopens the same database file from the mounted datastore path.

## Verify Persistence

1. Start the app with Docker Compose.
2. Create a profile from the UI.
3. Stop the container:

   ```powershell
   docker compose down
   ```

4. Start it again:

   ```powershell
   docker compose up
   ```

5. Open `/profile`; the profile should still appear because the DuckDB file remained in `INVESTMENT_TRACKER_DATA_PATH`.

## Local Python Run

1. Create and activate a virtual environment:

   ```powershell
   py -3.13 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

3. Initialize the local store:

   ```powershell
   python scripts/bootstrap_local_store.py
   ```

4. Run the API:

   ```powershell
   $env:APP_HOST = "127.0.0.1"
   $env:APP_PORT = "8000"
   python scripts/run_api.py
   ```

5. Open [http://127.0.0.1:8000/profile](http://127.0.0.1:8000/profile).

## Useful Commands

Compile-check Python files:

```powershell
python -m compileall -q src scripts
```

Verify initialized local datastore:

```powershell
python scripts/verify_local_store.py
```

Build the container image only:

```powershell
docker compose build
```

Run in the background:

```powershell
docker compose up -d
```

View logs:

```powershell
docker compose logs -f investment-tracker
```
