# Data

Local data artifacts for development live here.

- `downloads/` holds raw annual reports fetched from NSE India, grouped by fiscal year.
- `markdown/` holds Docling-converted Markdown versions of those PDFs, mirrored by year.
- Downloaded payloads and converted Markdown are gitignored because the corpus can get large.

## Fetch the sample corpus

```bash
uv run data/download.py
```

## Convert PDFs to Markdown

```bash
uv run data/convert.py
```

Add `--force` to re-convert PDFs that already have Markdown output.
