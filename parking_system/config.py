"""
config.py - Centralized Configuration

All configurable values are defined in this module to enable easy customization
without modifying core business logic or repositories.

Best Practice:
    Always import configuration from this module instead of hardcoding values.
    This ensures consistency across the application and simplifies future changes.

Usage:
    from parking_system.config import RATE_PER_HOUR, GRACE_MINUTES
"""

# Pricing
RATE_PER_HOUR  = 20.0   # ₹ per hour
GRACE_MINUTES  = 15     # free window before billing starts

# Slot layout — used by in-memory repo (Phase 1)
SLOT_ROWS      = ["A", "B"]
SLOTS_PER_ROW  = 5      # gives A1–A5, B1–B5

# File paths (override if needed)
from pathlib import Path
DATA_DIR         = Path(__file__).parent / "data"
SLOTS_CSV        = DATA_DIR / "slots.csv"
TRANSACTIONS_CSV = DATA_DIR / "transactions.csv"
LOG_FILE         = DATA_DIR / "parkease.log"
