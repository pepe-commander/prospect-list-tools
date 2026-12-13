# prospect-list-tools

Small utilities I use when building verified B2B prospect lists from public sources.

The rule behind all of them: a row only ships when it can be traced back to a source URL that was actually opened and checked.

## Contents

- `template.csv` — the column layout I deliver in: company, segment, address, contact person, role, business email, phone, website, LinkedIn, notes, and one source URL per row.
- `check_urls.py` — reads a CSV, visits every website and source URL, and writes back the HTTP status and final URL, so dead listings get caught before delivery instead of after.
- `dedupe.py` — finds duplicate companies by normalized website domain and by name, because the same builder shows up under three spellings more often than you'd think.

## Usage

```bash
python3 check_urls.py template.csv --out checked.csv
python3 dedupe.py checked.csv
```

Python 3.10+, standard library only.
