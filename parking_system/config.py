"""
config.py - All configurable values in one place.
Import from here in services and repositories — never hardcode values.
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
