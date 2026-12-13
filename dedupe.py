#!/usr/bin/env python3
"""Find duplicate companies in a prospect-list CSV.

Two rows are flagged as likely duplicates when they share a normalized
website domain, or when their company names match after lowercasing and
dropping legal suffixes (Inc, Ltd, Corp, ...). Prints the row numbers of
each duplicate group; it never deletes anything on its own.

Usage:
    python3 dedupe.py input.csv
"""
import csv
import re
import sys
from urllib.parse import urlparse

SUFFIXES = {"inc", "ltd", "corp", "corporation", "llc", "co", "company", "group", "holdings"}


def domain(url: str) -> str:
    url = (url or "").strip()
    if not url:
        return ""
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    host = urlparse(url).netloc.lower()
    return host[4:] if host.startswith("www.") else host


def norm_name(name: str) -> str:
    words = re.findall(r"[a-z0-9]+", (name or "").lower())
    while words and words[-1] in SUFFIXES:
        words.pop()
    return " ".join(words)


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 1
    with open(sys.argv[1], newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    groups: dict[str, list[int]] = {}
    for i, row in enumerate(rows, start=2):  # +1 for header, 1-based
        for key in (("domain", domain(row.get("website", ""))),
                    ("name", norm_name(row.get("company", "")))):
            if key[1]:
                groups.setdefault(f"{key[0]}:{key[1]}", []).append(i)

    found = False
    for key, lines in sorted(groups.items()):
        if len(lines) > 1:
            found = True
            print(f"possible duplicates ({key}): rows {', '.join(map(str, lines))}")
    if not found:
        print("no duplicates found")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
