#!/usr/bin/env python3
"""
sheet-cleaner-cli: Deterministic CSV data cleaner & QA validator.
"""
import argparse
import csv
import json
import re
from pathlib import Path

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
WS_RE = re.compile(r"\s+")


def read_csv_safely(path: Path):
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            with path.open("r", encoding=enc, newline="") as f:
                rows = list(csv.DictReader(f))
                headers = list(rows[0].keys()) if rows else []
                return headers, rows, enc
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Could not decode {path}")


def clean_value(val: str) -> str:
    return "" if val is None else WS_RE.sub(" ", str(val)).strip()


def normalize_phone(val: str) -> str:
    return re.sub(r"[^\d+]", "", val)


def process(input_path: Path, output_path: Path, dedupe_col, email_col, phone_col):
    headers, rows, detected_enc = read_csv_safely(input_path)
    seen_keys, cleaned_rows = set(), []
    duplicates_removed = invalid_emails = 0

    for row in rows:
        clean_row = {clean_value(k): clean_value(v) for k, v in row.items() if k is not None}
        if email_col and clean_row.get(email_col):
            clean_row[email_col] = clean_row[email_col].lower()
            if not EMAIL_RE.match(clean_row[email_col]):
                invalid_emails += 1
        if phone_col and clean_row.get(phone_col):
            clean_row[phone_col] = normalize_phone(clean_row[phone_col])

        key = clean_row.get(dedupe_col, "").lower() if dedupe_col and dedupe_col in clean_row else tuple(clean_row.values())
        if key in seen_keys:
            duplicates_removed += 1
            continue
        seen_keys.add(key)
        cleaned_rows.append(clean_row)

    clean_headers = [clean_value(h) for h in headers if h is not None]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=clean_headers)
        writer.writeheader()
        writer.writerows(cleaned_rows)

    report = {
        "input_file": str(input_path),
        "output_file": str(output_path),
        "detected_encoding": detected_enc,
        "input_rows": len(rows),
        "output_rows": len(cleaned_rows),
        "duplicates_removed": duplicates_removed,
        "invalid_emails_flagged": invalid_emails,
        "columns": clean_headers,
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return report


def main():
    parser = argparse.ArgumentParser(description="Clean, deduplicate, and QA-validate CSV datasets.")
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--dedupe-col", default=None)
    parser.add_argument("--email-col", default=None)
    parser.add_argument("--phone-col", default=None)
    args = parser.parse_args()
    process(args.input, args.output, args.dedupe_col, args.email_col, args.phone_col)


if __name__ == "__main__":
    main()
