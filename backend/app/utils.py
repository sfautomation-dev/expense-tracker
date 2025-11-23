"""
Utility functions for CSV parsing, normalization, and data processing.
"""
import csv
import logging
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Iterator, Dict, Any, Generator

logger = logging.getLogger(__name__)

# Date formats to try when parsing transaction dates
DATE_FORMATS = [
    "%Y-%m-%d",
    "%m/%d/%Y",
    "%d/%m/%Y",
    "%Y/%m/%d",
    "%m-%d-%Y",
    "%d-%m-%Y",
    "%Y%m%d",
]


def stream_csv(filepath: str) -> Generator[Dict[str, Any], None, None]:
    """
    Stream CSV file row by row.

    Yields dictionaries with field names as keys.

    Args:
        filepath: Path to CSV file

    Yields:
        Dictionary representing each row

    Raises:
        FileNotFoundError: If file doesn't exist
        csv.Error: If CSV is malformed
    """
    filepath = Path(filepath)
    if not filepath.exists():
        raise FileNotFoundError(f"CSV file not found: {filepath}")

    with open(filepath, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            raise ValueError("CSV file is empty or has no headers")

        for row_num, row in enumerate(reader, start=2):  # Start at 2 to account for header
            # Remove None keys and empty rows
            clean_row = {k: v for k, v in row.items() if k is not None and v}
            if clean_row:
                yield clean_row
            else:
                logger.warning(f"Skipping empty row at line {row_num}")


def parse_date(date_str: str) -> datetime.date:
    """
    Parse date string using multiple format attempts.

    Args:
        date_str: Date string to parse

    Returns:
        datetime.date object

    Raises:
        ValueError: If date cannot be parsed with any format
    """
    if not date_str:
        raise ValueError("Date string is empty")

    date_str = date_str.strip()

    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(date_str, fmt).date()
        except ValueError:
            continue

    raise ValueError(f"Could not parse date: {date_str}. Tried formats: {DATE_FORMATS}")


def parse_amount(amount_str: str) -> Decimal:
    """
    Parse amount string to Decimal.

    Handles:
    - Currency symbols ($, €, £, etc.)
    - Thousands separators (comma or period)
    - Negative numbers (-)

    Args:
        amount_str: Amount string to parse

    Returns:
        Decimal object

    Raises:
        ValueError: If amount cannot be parsed
    """
    if not amount_str:
        raise ValueError("Amount string is empty")

    # Remove common currency symbols
    amount_str = amount_str.strip()
    for symbol in ["$", "€", "£", "¥", "₹", ",", "R$"]:
        if symbol == ",":
            # Only remove commas used as thousands separator (keep decimal commas for some locales)
            pass
        else:
            amount_str = amount_str.replace(symbol, "")

    # Normalize decimal and thousands separators
    # Try to detect if comma or period is the decimal separator
    if amount_str.count(",") == 1 and amount_str.count(".") == 0:
        # Likely European format: 1.234,56
        amount_str = amount_str.replace(".", "").replace(",", ".")
    elif amount_str.count(",") > 1 or (amount_str.count(",") == 1 and amount_str.count(".") > 0):
        # Likely US format: 1,234.56
        amount_str = amount_str.replace(",", "")

    try:
        return Decimal(amount_str).quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError) as e:
        raise ValueError(f"Could not parse amount '{amount_str}': {e}")


def normalize_string(text: str, max_length: int = None) -> str:
    """
    Normalize text field.

    - Strip whitespace
    - Normalize quotes and special characters
    - Optionally truncate

    Args:
        text: Text to normalize
        max_length: Maximum length (optional)

    Returns:
        Normalized text
    """
    if not text:
        return ""

    text = text.strip()
    # Replace smart quotes with regular quotes
    text = text.replace(""", '"').replace(""", '"')
    text = text.replace("'", "'").replace("'", "'")

    if max_length:
        text = text[:max_length]

    return text


def normalize_row(row: Dict[str, Any]) -> Dict[str, Any]:
    """
    Normalize and validate a transaction row from CSV.

    Expected CSV columns (case-insensitive):
    - date or txn_date: Transaction date
    - amount or valor: Transaction amount
    - merchant or company: Merchant name
    - description or detail: Transaction description
    - currency (optional): Currency code (default USD)

    Args:
        row: Dictionary representing a CSV row

    Returns:
        Dictionary with normalized fields

    Raises:
        ValueError: If required fields are missing or invalid
    """
    # Create case-insensitive lookup
    row_lower = {k.lower().strip(): v for k, v in row.items()}

    # Extract and normalize date
    date_field = next(
        (row_lower.get(f) for f in ["date", "txn_date", "transaction_date"]),
        None,
    )
    if not date_field:
        raise ValueError("No date field found in row. Required: 'date' or 'txn_date'")

    txn_date = parse_date(date_field)

    # Extract and normalize amount
    amount_field = next(
        (row_lower.get(f) for f in ["amount", "valor", "value", "transaction amount"]),
        None,
    )
    if not amount_field:
        raise ValueError("No amount field found in row. Required: 'amount' or 'valor'")

    amount = parse_amount(amount_field)

    # Extract merchant
    merchant_field = next(
        (row_lower.get(f) for f in ["merchant", "company", "vendor", "payee"]),
        None,
    )
    if not merchant_field:
        raise ValueError("No merchant field found in row. Required: 'merchant' or 'company'")

    merchant = normalize_string(merchant_field, max_length=255)

    # Extract description (optional)
    description_field = next(
        (row_lower.get(f) for f in ["description", "detail", "notes", "memo"]),
        None,
    )
    description = normalize_string(description_field) if description_field else ""

    # Extract currency (optional)
    currency_field = next(
        (row_lower.get(f) for f in ["currency", "currency_code"]),
        None,
    )
    currency = normalize_string(currency_field) if currency_field else "USD"
    currency = currency.upper()[:3]  # Ensure 3-char code

    return {
        "txn_date": txn_date,
        "amount": amount,
        "merchant": merchant,
        "description": description,
        "currency": currency,
        "raw_row": row,  # Keep original for debugging
    }


def validate_csv_headers(filepath: str, required_fields: list = None) -> bool:
    """
    Validate that CSV has required headers.

    Args:
        filepath: Path to CSV file
        required_fields: List of required field names (case-insensitive)

    Returns:
        True if valid

    Raises:
        ValueError: If required fields are missing
    """
    if required_fields is None:
        required_fields = ["date", "amount", "merchant"]

    with open(filepath, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            raise ValueError("CSV file is empty or has no headers")

        headers_lower = [h.lower() for h in reader.fieldnames]

        for field in required_fields:
            if field.lower() not in headers_lower:
                raise ValueError(
                    f"Missing required field: {field}. "
                    f"Available fields: {', '.join(reader.fieldnames)}"
                )

    return True
