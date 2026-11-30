#!/usr/bin/env python3
"""
Automated CSV Lead & Data Cleaner
---------------------------------
Cleans messy CSV exports by removing duplicates, trimming whitespace,
standardizing ISO dates (YYYY-MM-DD), normalizing emails/phone numbers,
and generating a structured audit summary.

Usage:
    python csv_cleaner.py input.csv output_cleaned.csv
"""

import csv
import json
import re
import sys
from datetime import datetime
from pathlib import Path

DATE_FORMATS = (
    "%Y-%m-%d",
    "%m/%d/%Y",
    "%d/%m/%Y",
    "%d-%m-%Y",
    "%Y/%m/%d",
    "%b %d, %Y",
    "%d %b %Y",
)

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def normalize_date(raw: str) -> tuple[str, bool]:
    """Convert common date formats to ISO YYYY-MM-DD."""
    text = raw.strip()
    if not text:
        return "", False
    for fmt in DATE_FORMATS:
        try:
            parsed = datetime.strptime(text, fmt)
            return parsed.strftime("%Y-%m-%d"), (text != parsed.strftime("%Y-%m-%d"))
        except ValueError:
            continue
    return text, False


def normalize_phone(raw: str) -> tuple[str, bool]:
    """Strip formatting noise and preserve leading '+' for international numbers."""
    text = raw.strip()
    if not text:
        return "", False
    has_plus = text.startswith("+")
    digits = re.sub(r"\D", "", text)
    if not digits:
        return "", True
    cleaned = f"+{digits}" if has_plus else digits
    return cleaned, (cleaned != text)


def clean_csv(input_path: Path, output_path: Path) -> dict:
    """Clean CSV rows and return an audit metrics dictionary."""
    stats = {
        "total_input_rows": 0,
        "clean_output_rows": 0,
        "duplicates_removed": 0,
        "empty_rows_removed": 0,
        "emails_normalized": 0,
        "invalid_emails_flagged": 0,
        "dates_standardized": 0,
        "phones_formatted": 0,
    }

    seen_keys = set()
    cleaned_rows = []

    with input_path.open("r", encoding="utf-8-sig", newline="") as infile:
        reader = csv.DictReader(infile)
        if not reader.fieldnames:
            raise ValueError("Input CSV has no header row.")
        fieldnames = [h.strip() for h in reader.fieldnames]
        output_fields = fieldnames + ["email_status"]

        for raw_row in reader:
            stats["total_input_rows"] += 1
            row = {k.strip(): (v or "").strip() for k, v in raw_row.items() if k is not None}

            # Skip completely empty rows
            if not any(row.values()):
                stats["empty_rows_removed"] += 1
                continue

            # Normalize name capitalization
            if "full_name" in row and row["full_name"]:
                row["full_name"] = " ".join(part.capitalize() for part in row["full_name"].split())

            # Normalize and validate email
            email = row.get("email", "")
            if email:
                lower_email = email.lower().replace(" ", "")
                if lower_email != email:
                    stats["emails_normalized"] += 1
                row["email"] = lower_email
                if EMAIL_REGEX.match(lower_email):
                    row["email_status"] = "valid"
                else:
                    row["email_status"] = "invalid"
                    stats["invalid_emails_flagged"] += 1
            else:
                row["email_status"] = "missing"

            # Standardize date
            if "signup_date" in row:
                iso_date, changed = normalize_date(row["signup_date"])
                if changed:
                    stats["dates_standardized"] += 1
                row["signup_date"] = iso_date

            # Normalize phone
            if "phone" in row:
                norm_phone, changed = normalize_phone(row["phone"])
                if changed:
                    stats["phones_formatted"] += 1
                row["phone"] = norm_phone

            # Deduplicate by email (or name + phone fallback)
            dedupe_key = row["email"] if row.get("email") else f"{row.get('full_name', '').lower()}|{row.get('phone', '')}"
            if dedupe_key in seen_keys:
                stats["duplicates_removed"] += 1
                continue
            seen_keys.add(dedupe_key)
            cleaned_rows.append(row)

    stats["clean_output_rows"] = len(cleaned_rows)

    with output_path.open("w", encoding="utf-8", newline="") as outfile:
        writer = csv.DictWriter(outfile, fieldnames=output_fields)
        writer.writeheader()
        writer.writerows(cleaned_rows)

    return stats


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python csv_cleaner.py <input.csv> <output_cleaned.csv>")
        sys.exit(1)

    in_file = Path(sys.argv[1])
    out_file = Path(sys.argv[2])
    summary = clean_csv(in_file, out_file)
    print(json.dumps(summary, indent=2))