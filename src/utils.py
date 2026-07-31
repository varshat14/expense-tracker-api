"""Small shared helpers."""
from datetime import date


def parse_iso_date(value: str) -> date:
    """Parse a YYYY-MM-DD string into a date, raising ValueError if invalid."""
    return date.fromisoformat(value)
