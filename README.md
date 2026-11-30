# Automated CSV & Excel Lead Data Cleaner

A zero-dependency Python 3 CLI utility that cleans, standardizes, and audits messy CSV/Excel exports in seconds.

## What It Does
- Strips leading/trailing whitespace and removes completely blank rows
- Normalizes name capitalization and lowercases/trims email addresses
- Validates email syntax and flags invalid or missing addresses (`email_status`)
- Standardizes mixed date formats (`MM/DD/YYYY`, `DD-MM-YYYY`, `Aug 09, 2025`, etc.) into ISO-8601 (`YYYY-MM-DD`)
- Cleans phone formatting while preserving international `+` prefixes
- Deduplicates records and prints a structured JSON audit summary

## Sample Audit Results (130-Row Test Dataset)
<img src="CSV%20RESULTS.png" alt="Sample Audit Results" width="750">



## Quick Start

Requires Python 3.10+ (standard library only — no `pip install` needed).

```bash
python csv_cleaner.py input.csv output_cleaned.csv
```

### Example JSON Output

```json
{
  "total_input_rows": 130,
  "clean_output_rows": 110,
  "duplicates_removed": 15,
  "empty_rows_removed": 5,
  "emails_normalized": 50,
  "invalid_emails_flagged": 25,
  "dates_standardized": 100,
  "phones_formatted": 125
}
```
