"""
utils/time_utils.py — Time Helpers (Phase 4)

Pure utility functions. No I/O, no external dependencies beyond stdlib.
"""

from datetime import datetime, timedelta
from typing import Optional


class TimeUtils:
    """
    Stateless time helpers used by PricingService and MessagingService.
    All methods are static — no instantiation needed (but allowed).
    """

    @staticmethod
    def now() -> datetime:
        """Return current local datetime (no timezone)."""
        return datetime.now()

    @staticmethod
    def hours_between(start: datetime, end: datetime) -> float:
        """
        Return the number of hours between two datetimes.
        Result is negative if end < start.

        Example:
            hours_between(9:00, 11:30) → 2.5
        """
        delta: timedelta = end - start
        return delta.total_seconds() / 3600

    @staticmethod
    def minutes_between(start: datetime, end: datetime) -> float:
        """Return the number of minutes between two datetimes."""
        delta: timedelta = end - start
        return delta.total_seconds() / 60

    @staticmethod
    def format_datetime(dt: datetime, fmt: str = "%d-%m-%Y %H:%M:%S") -> str:
        """
        Format a datetime as a human-readable string.

        Default format: "28-04-2026 14:35:00"
        """
        return dt.strftime(fmt)

    @staticmethod
    def format_duration(minutes: float) -> str:
        """
        Convert a duration in minutes to a readable string.

        Examples:
            10   → "10 min"
            75   → "1 hr 15 min"
            120  → "2 hr 0 min"
        """
        minutes = max(0.0, minutes)
        hrs  = int(minutes // 60)
        mins = int(minutes % 60)
        if hrs == 0:
            return f"{mins} min"
        return f"{hrs} hr {mins} min"

    @staticmethod
    def parse_datetime(value: str, fmt: str = "%Y-%m-%dT%H:%M:%S.%f") -> Optional[datetime]:
        """
        Safely parse an ISO-format datetime string.
        Returns None instead of raising on bad input.

        Tries full ISO format first, then without microseconds.
        """
        for pattern in (fmt, "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"):
            try:
                return datetime.strptime(value.strip(), pattern)
            except (ValueError, AttributeError):
                continue
        return None