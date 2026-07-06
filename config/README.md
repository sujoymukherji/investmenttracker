# Local Configuration Policy

Real personal information, PAN values, account numbers, policy numbers, email
addresses, tokens, API keys, local file paths that identify a person, and real
portfolio data must not be committed to this repository.

Use tracked example files for structure only. Put real values in ignored local
config files such as:

- `config/app.local.toml`
- `.env`
- files under `data/`

The application should treat `data/` as the local private workspace for the
DuckDB database, source documents, generated exports, reports, and backups.

