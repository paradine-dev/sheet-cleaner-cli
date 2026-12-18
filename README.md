# sheet-cleaner-cli

Zero-dependency Python CLI utility for deterministic CSV data cleaning, encoding recovery, deduplication, and QA reporting.

## Features
- Auto-detects `UTF-8-BOM`, `UTF-8`, `CP1252`, and `Latin-1` encodings without corrupting international text
- Normalizes extra whitespace across headers and cells
- Removes exact or key-column duplicates (`--dedupe-col`)
- Lowercases and syntax-checks email columns (`--email-col`)
- Normalizes phone strings (`--phone-col`)
- Prints a machine-readable JSON QA report (`input_rows`, `output_rows`, `duplicates_removed`, `invalid_emails_flagged`)

## Usage
```bash
python clean_sheets.py raw_contacts.csv cleaned_contacts.csv --dedupe-col Email --email-col Email --phone-col Phone
```

## License
MIT
