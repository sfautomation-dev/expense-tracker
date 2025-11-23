"""
Tests for CSV parser and utilities.
"""
import tempfile
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from app.utils import (
    stream_csv,
    normalize_row,
    parse_date,
    parse_amount,
    normalize_string,
    validate_csv_headers,
)


class TestParseDate:
    """Test date parsing."""

    def test_parse_date_iso_format(self) -> None:
        """Test parsing ISO format date."""
        result = parse_date("2024-01-15")
        assert result == date(2024, 1, 15)

    def test_parse_date_us_format(self) -> None:
        """Test parsing US format date."""
        result = parse_date("01/15/2024")
        assert result == date(2024, 1, 15)

    def test_parse_date_eur_format(self) -> None:
        """Test parsing European format date."""
        result = parse_date("15/01/2024")
        assert result == date(2024, 1, 15)

    def test_parse_date_invalid(self) -> None:
        """Test parsing invalid date raises error."""
        with pytest.raises(ValueError):
            parse_date("invalid-date")

    def test_parse_date_empty(self) -> None:
        """Test parsing empty string raises error."""
        with pytest.raises(ValueError):
            parse_date("")


class TestParseAmount:
    """Test amount parsing."""

    def test_parse_amount_simple(self) -> None:
        """Test parsing simple amount."""
        result = parse_amount("100.50")
        assert result == Decimal("100.50")

    def test_parse_amount_with_currency_symbol(self) -> None:
        """Test parsing amount with currency symbol."""
        result = parse_amount("$100.50")
        assert result == Decimal("100.50")

    def test_parse_amount_with_thousands_separator(self) -> None:
        """Test parsing amount with thousands separator."""
        result = parse_amount("1,234.56")
        assert result == Decimal("1234.56")

    def test_parse_amount_negative(self) -> None:
        """Test parsing negative amount."""
        result = parse_amount("-50.25")
        assert result == Decimal("-50.25")

    def test_parse_amount_invalid(self) -> None:
        """Test parsing invalid amount raises error."""
        with pytest.raises(ValueError):
            parse_amount("not-a-number")


class TestNormalizeString:
    """Test string normalization."""

    def test_normalize_string_strips_whitespace(self) -> None:
        """Test whitespace stripping."""
        result = normalize_string("  hello world  ")
        assert result == "hello world"


    def test_normalize_string_truncate(self) -> None:
        """Test string truncation."""
        result = normalize_string("hello world", max_length=5)
        assert result == "hello"

    def test_normalize_string_empty(self) -> None:
        """Test empty string handling."""
        result = normalize_string("")
        assert result == ""


class TestNormalizeRow:
    """Test CSV row normalization."""

    def test_normalize_row_valid(self) -> None:
        """Test normalizing valid row."""
        row = {
            "date": "2024-01-15",
            "amount": "$100.50",
            "merchant": "Starbucks",
            "description": "Coffee",
            "currency": "USD",
        }
        result = normalize_row(row)

        assert result["txn_date"] == date(2024, 1, 15)
        assert result["amount"] == Decimal("100.50")
        assert result["merchant"] == "Starbucks"
        assert result["description"] == "Coffee"
        assert result["currency"] == "USD"

    def test_normalize_row_case_insensitive(self) -> None:
        """Test case-insensitive field names."""
        row = {
            "DATE": "2024-01-15",
            "AMOUNT": "50.00",
            "MERCHANT": "Coffee Shop",
        }
        result = normalize_row(row)

        assert result["txn_date"] == date(2024, 1, 15)
        assert result["amount"] == Decimal("50.00")
        assert result["merchant"] == "Coffee Shop"

    def test_normalize_row_missing_date(self) -> None:
        """Test missing date field raises error."""
        row = {
            "amount": "50.00",
            "merchant": "Coffee Shop",
        }
        with pytest.raises(ValueError, match="No date field found"):
            normalize_row(row)

    def test_normalize_row_missing_amount(self) -> None:
        """Test missing amount field raises error."""
        row = {
            "date": "2024-01-15",
            "merchant": "Coffee Shop",
        }
        with pytest.raises(ValueError, match="No amount field found"):
            normalize_row(row)

    def test_normalize_row_missing_merchant(self) -> None:
        """Test missing merchant field raises error."""
        row = {
            "date": "2024-01-15",
            "amount": "50.00",
        }
        with pytest.raises(ValueError, match="No merchant field found"):
            normalize_row(row)


class TestStreamCSV:
    """Test CSV streaming."""

    def test_stream_csv_valid(self) -> None:
        """Test streaming valid CSV."""
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = Path(tmpdir) / "test.csv"
            csv_path.write_text(
                "date,merchant,amount\n2024-01-15,Starbucks,5.50\n2024-01-16,Uber,18.75"
            )

            rows = list(stream_csv(str(csv_path)))
            assert len(rows) == 2
            assert rows[0]["merchant"] == "Starbucks"
            assert rows[1]["merchant"] == "Uber"

    def test_stream_csv_empty_file(self) -> None:
        """Test streaming empty CSV raises error."""
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = Path(tmpdir) / "test.csv"
            csv_path.write_text("")

            with pytest.raises(ValueError, match="empty or has no headers"):
                list(stream_csv(str(csv_path)))

    def test_stream_csv_file_not_found(self) -> None:
        """Test streaming non-existent file raises error."""
        with pytest.raises(FileNotFoundError):
            list(stream_csv("/nonexistent/file.csv"))


class TestValidateCSVHeaders:
    """Test CSV header validation."""

    def test_validate_csv_headers_valid(self) -> None:
        """Test validating valid headers."""
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = Path(tmpdir) / "test.csv"
            csv_path.write_text("date,merchant,amount\n2024-01-15,Starbucks,5.50")

            result = validate_csv_headers(str(csv_path))
            assert result is True

    def test_validate_csv_headers_missing_required(self) -> None:
        """Test validating missing required headers."""
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = Path(tmpdir) / "test.csv"
            csv_path.write_text("date,merchant\n2024-01-15,Starbucks")

            with pytest.raises(ValueError, match="Missing required field"):
                validate_csv_headers(str(csv_path))
