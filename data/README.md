# Data

Local data artifacts for development live here.

- `downloads/` holds raw annual reports fetched from NSE India, grouped by fiscal year.
- Downloaded payloads are gitignored because the corpus can get large.
- Fetch a sample corpus with `uv run data/download.py` (top 10 Indian companies by market cap)
