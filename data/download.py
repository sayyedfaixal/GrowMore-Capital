# /// script
# requires-python = ">=3.12"
# ///
from __future__ import annotations

import json
import shutil
import time
import zipfile
from datetime import UTC, datetime
from http.cookiejar import CookieJar
from pathlib import Path
from urllib import error, parse, request


# Params: edit these, then run `uv run data/download.py`
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)
# Top 10 Indian companies by market cap (Nifty 50 subset for the dev corpus).
TICKERS = [
    "RELIANCE", "TCS", "HDFCBANK", "INFY", "ICICIBANK",
    "BHARTIARTL", "SBIN", "ITC", "LT", "HINDUNILVR",
]
REPORTS_PER_COMPANY = 5
OUTPUT_DIR = Path(__file__).resolve().parent / "downloads"
CLEAR_OUTPUT_DIR = True
REQUEST_DELAY = 0.5  # seconds between requests (NSE is stricter than EDGAR)

NSE_HOME = "https://www.nseindia.com"
NSE_AR_API = "https://www.nseindia.com/api/annual-reports"
NSE_QUOTE_REFERER = "https://www.nseindia.com/get-quotes/equity"


def build_opener() -> request.OpenerDirector:
    """Build a urllib opener with a cookie jar for the NSE session.

    NSE sits behind Cloudflare, which rejects requests missing browser-like
    headers (Sec-Fetch-*, Accept-Encoding, Connection). Mirror a real Chrome
    request closely enough to pass the basic bot check.
    """
    cookie_jar = CookieJar()
    opener = request.build_opener(request.HTTPCookieProcessor(cookie_jar))
    opener.addheaders = [
        ("User-Agent", USER_AGENT),
        ("Accept", "text/html,application/xhtml+xml,application/xml;q=0.9,"
                   "image/avif,image/webp,image/apng,*/*;q=0.8,"
                   "application/signed-exchange;v=b3;q=0.7"),
        ("Accept-Language", "en-US,en;q=0.9"),
        ("Connection", "keep-alive"),
        ("Upgrade-Insecure-Requests", "1"),
        ("Sec-Fetch-Dest", "document"),
        ("Sec-Fetch-Mode", "navigate"),
        ("Sec-Fetch-Site", "none"),
        ("Sec-Fetch-User", "?1"),
        ("sec-ch-ua", '"Chromium";v="124", "Google Chrome";v="124", '
                      '"Not-A.Brand";v="99"'),
        ("sec-ch-ua-mobile", "?0"),
        ("sec-ch-ua-platform", '"Windows"'),
    ]
    return opener


def init_session(opener: request.OpenerDirector) -> None:
    """Hit the NSE homepage first to seed Cloudflare/session cookies."""
    try:
        opener.open(NSE_HOME, timeout=30).read()
    except error.URLError as exc:
        raise RuntimeError(
            f"Failed to bootstrap NSE session (Cloudflare may be blocking this UA). "
            f"Cause: {exc}"
        ) from exc


def get_json(opener: request.OpenerDirector, url: str, referer: str) -> dict:
    req = request.Request(url, headers={"Accept": "application/json", "Referer": referer})
    with opener.open(req, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def get_bytes(opener: request.OpenerDirector, url: str, referer: str) -> bytes:
    req = request.Request(
        url,
        headers={
            "Accept": "application/pdf,*/*;q=0.8",
            "Referer": referer,
        },
    )
    with opener.open(req, timeout=60) as response:
        return response.read()


def extract_zip(zip_path: Path, dest_dir: Path) -> Path:
    """Extract the annual-report PDF from an NSE zip into dest_dir.

    NSE wraps older annual reports in zips. Most contain a single PDF, but
    some (e.g. Reliance FY22) contain the annual report plus a duplicate
    audit-report PDF. We extract the largest file (the annual report proper),
    delete the zip, and return the path to the extracted PDF so the manifest
    always points at a directly-parseable document.
    """
    with zipfile.ZipFile(zip_path) as zf:
        members = zf.infolist()
        if not members:
            raise RuntimeError(f"No files inside {zip_path.name}")
        member = max(members, key=lambda m: m.file_size)
        target = dest_dir / Path(member.filename).name
        with zf.open(member) as src, open(target, "wb") as dst:
            shutil.copyfileobj(src, dst)
    zip_path.unlink(missing_ok=True)
    return target


def get_annual_reports(opener: request.OpenerDirector, symbol: str) -> list[dict]:
    """Fetch the annual-reports list for a single NSE symbol.

    NSE's annual-reports JSON shape (not officially documented):
      {"data": [{"companyName": "...", "fromYr": "2024", "toYr": "2025",
                 "fileName": "https://nsearchives.nseindia.in/...", ...}]}
    Each entry in `data` is one report. We read defensively and fail loudly
    if the shape is unexpected.
    """
    encoded = parse.quote(symbol, safe="")
    api_url = f"{NSE_AR_API}?index=equities&symbol={encoded}"
    referer = f"{NSE_QUOTE_REFERER}?symbol={encoded}"
    payload = get_json(opener, api_url, referer)

    data = payload.get("data")
    if not isinstance(data, list):
        raise RuntimeError(
            f"Unexpected NSE annual-reports payload for {symbol}: "
            f"missing 'data' list. Got keys: {list(payload)}"
        )
    return data


def extract_annual_reports(
    reports: list[dict], target_years: set[str]
) -> list[dict[str, str]]:
    """Filter NSE annual-report entries by fiscal year.

    NSE report entries use `fromYr`/`toYr` (e.g. "2024"/"2025"). We match on
    `toYr` (the year the fiscal period closed) so each report lands once.
    """
    filings = []
    for report in reports:
        to_year = str(report.get("toYr") or "").strip()
        from_year = str(report.get("fromYr") or "").strip()
        if not to_year or to_year not in target_years:
            continue
        file_name = report.get("fileName")
        if not file_name:
            continue
        filings.append(
            {
                "year": to_year,
                "from_year": from_year,
                "to_year": to_year,
                "file_name": file_name,
            }
        )
    return filings


def download_reports() -> dict:
    if CLEAR_OUTPUT_DIR and OUTPUT_DIR.exists():
        shutil.rmtree(OUTPUT_DIR)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    target_years = {
        str(year)
        for year in range(
            datetime.now(UTC).year - REPORTS_PER_COMPANY, datetime.now(UTC).year
        )
    }
    manifest = {
        "source": "NSE India",
        "generated_at_utc": datetime.now(UTC).isoformat(),
        "form": "Annual Report",
        "downloaded_count": 0,
        "filings": [],
        "failures": [],
    }

    opener = build_opener()
    init_session(opener)

    for ticker in TICKERS:
        print(f"Downloading {ticker} annual reports...")
        encoded = parse.quote(ticker, safe="")
        referer = f"{NSE_QUOTE_REFERER}?symbol={encoded}"
        try:
            reports = get_annual_reports(opener, ticker)
        except Exception as exc:  # noqa: BLE001 - log and continue per ticker
            print(f"  ! failed to fetch report list: {exc}")
            manifest["failures"].append(
                {"ticker": ticker, "stage": "list", "reason": str(exc)}
            )
            time.sleep(REQUEST_DELAY)
            continue

        filings = extract_annual_reports(reports, target_years)
        if not filings:
            print(f"  - no annual reports for target years {sorted(target_years)}")

        for filing in filings[:REPORTS_PER_COMPANY]:
            source_url = filing["file_name"]
            if not source_url.startswith("http"):
                source_url = f"https://{source_url.lstrip('/')}"
            year_dir = OUTPUT_DIR / filing["year"]
            year_dir.mkdir(parents=True, exist_ok=True)
            safe_ticker = ticker.replace("&", "and").replace("-", "_").lower()
            suffix = Path(parse.urlparse(source_url).path).suffix or ".pdf"
            local_path = year_dir / f"{safe_ticker}_annual_report_{filing['year']}{suffix}"
            try:
                local_path.write_bytes(get_bytes(opener, source_url, referer))
            except Exception as exc:  # noqa: BLE001 - log and continue per report
                print(f"  ! failed to download {source_url}: {exc}")
                manifest["failures"].append(
                    {
                        "ticker": ticker,
                        "stage": "download",
                        "reason": str(exc),
                        "source_url": source_url,
                    }
                )
                time.sleep(REQUEST_DELAY)
                continue

            # NSE ships older reports as zips containing a single PDF.
            # Extract so downstream ingestion only ever sees PDFs.
            if local_path.suffix == ".zip":
                try:
                    local_path = extract_zip(local_path, year_dir)
                except Exception as exc:  # noqa: BLE001 - keep the zip if extraction fails
                    print(f"  ! failed to extract {local_path.name}: {exc}")
                    manifest["failures"].append(
                        {
                            "ticker": ticker,
                            "stage": "extract",
                            "reason": str(exc),
                            "source_url": source_url,
                        }
                    )
                    time.sleep(REQUEST_DELAY)
                    continue

            manifest["filings"].append(
                {
                    "ticker": ticker,
                    "symbol": ticker,
                    "form": "Annual Report",
                    "fiscal_year": filing["year"],
                    "fiscal_year_from": filing["from_year"],
                    "fiscal_year_to": filing["to_year"],
                    "source_url": source_url,
                    "local_path": str(local_path.relative_to(OUTPUT_DIR)),
                }
            )
            manifest["downloaded_count"] += 1
            print(f"  + {local_path.name}")
            time.sleep(REQUEST_DELAY)

    manifest_path = OUTPUT_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


if __name__ == "__main__":
    result = download_reports()
    print(f"Downloaded {result['downloaded_count']} annual report(s) to {OUTPUT_DIR}")
    if result["failures"]:
        print(f"Failures: {len(result['failures'])} (see manifest.json)")
    print(f"Manifest: {OUTPUT_DIR / 'manifest.json'}")
