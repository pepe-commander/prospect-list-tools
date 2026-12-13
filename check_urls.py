#!/usr/bin/env python3
"""Check every URL in a prospect-list CSV and record what actually answers.

Reads a CSV with `website` and `source_url` columns, requests each unique
URL, and writes a new CSV with `website_status` and `source_status` columns
(HTTP status code, or the error). A row whose website is dead does not ship.

Usage:
    python3 check_urls.py input.csv --out checked.csv
"""
import argparse
import csv
import sys
import urllib.request
import urllib.error

UA = {"User-Agent": "Mozilla/5.0 (compatible; prospect-list-check/1.0)"}


def check(url: str, timeout: int = 15) -> str:
    if not url or not url.strip():
        return "empty"
    url = url.strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    req = urllib.request.Request(url, headers=UA, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return str(resp.status)
    except urllib.error.HTTPError as e:
        return str(e.code)
    except Exception as e:  # DNS, TLS, timeout, redirect loops...
        return f"error:{type(e).__name__}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    with open(args.input, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        print("no rows", file=sys.stderr)
        return 1

    cache: dict[str, str] = {}
    for row in rows:
        for col, out_col in (("website", "website_status"), ("source_url", "source_status")):
            url = row.get(col, "")
            if url not in cache:
                cache[url] = check(url)
            row[out_col] = cache[url]

    fields = list(rows[0].keys())
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    dead = sum(1 for r in rows if not r["website_status"].startswith(("2", "3")))
    print(f"{len(rows)} rows checked, {dead} with a dead or redirected website")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
