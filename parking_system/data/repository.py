"""
data/repository.py - CSV Persistence (Phase 2)
Uses pandas for all reads/writes. Creates backups before every write.

Install: pip install pandas
"""

import shutil
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

import pandas as pd

from parking_system.core.model import Slot, Transaction

logger = logging.getLogger(__name__)

# ── Paths ─────────────────────────────────────────────────────────────────────

_DATA_DIR        = Path(__file__).parent
SLOTS_CSV        = _DATA_DIR / "slots.csv"
TRANSACTIONS_CSV = _DATA_DIR / "transactions.csv"
BACKUP_DIR       = _DATA_DIR / "backups"

SLOT_COLS = ["slot_id", "is_occupied", "is_active", "vehicle_no"]
TXN_COLS  = ["transaction_id", "vehicle_no", "phone", "slot_id",
              "entry_time", "exit_time", "fee"]


# ── Helpers ───────────────────────────────────────────────────────────────────

def _backup(path: Path):
    """Copy the CSV to backups/ before overwriting it."""
    if not path.exists():
        return
    BACKUP_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    shutil.copy2(path, BACKUP_DIR / f"{path.stem}_{stamp}{path.suffix}")


def _read_csv(path: Path, cols: list) -> pd.DataFrame:
    """Read CSV; return empty DataFrame with correct columns if file is empty."""
    df = pd.read_csv(path, dtype=str).fillna("")
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise RuntimeError(f"CSV '{path.name}' is missing columns: {missing}")
    return df


def _write_csv(path: Path, df: pd.DataFrame):
    """Backup then write."""
    _backup(path)
    df.to_csv(path, index=False)


# ── SlotRepository ────────────────────────────────────────────────────────────

class SlotRepository:
    def __init__(self, csv_path: Path = SLOTS_CSV):
        self._path = csv_path
        if not self._path.exists():
            pd.DataFrame(columns=SLOT_COLS).to_csv(self._path, index=False)

    def all(self) -> list[Slot]:
        df = _read_csv(self._path, SLOT_COLS)
        return [Slot.from_dict(row.to_dict()) for _, row in df.iterrows()]

    def get(self, slot_id: str) -> Optional[Slot]:
        df = _read_csv(self._path, SLOT_COLS)
        match = df[df["slot_id"] == slot_id.strip().upper()]
        return Slot.from_dict(match.iloc[0].to_dict()) if not match.empty else None

    def save(self, slot: Slot):
        df = _read_csv(self._path, SLOT_COLS)
        df = df[df["slot_id"] != slot.slot_id]          # drop old row if exists
        df = pd.concat([df, pd.DataFrame([slot.to_dict()])], ignore_index=True)
        _write_csv(self._path, df)

    def add_slot(self, slot_id: str):
        df = _read_csv(self._path, SLOT_COLS)
    
        slot_id = slot_id.strip().upper()
    
        if slot_id in df["slot_id"].values:
            return False
    
        new_row = {
            "slot_id": slot_id,
            "is_occupied": "False",
            "is_active": "True",
            "vehicle_no": ""
        }
    
        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
        _write_csv(self._path, df)
        return True
    
    
    def remove_slot(self, slot_id: str):
        df = _read_csv(self._path, SLOT_COLS)
    
        slot_id = slot_id.strip().upper()
    
        if slot_id not in df["slot_id"].values:
            return False
    
        # prevent deleting occupied slot (IMPORTANT)
        row = df[df["slot_id"] == slot_id]
        if not row.empty and row.iloc[0]["is_occupied"] == "True":
            return "occupied"
    
        df = df[df["slot_id"] != slot_id]
        _write_csv(self._path, df)
        return True


# ── TransactionRepository ─────────────────────────────────────────────────────

class TransactionRepository:
    def __init__(self, csv_path: Path = TRANSACTIONS_CSV):
        self._path = csv_path
        if not self._path.exists():
            pd.DataFrame(columns=TXN_COLS).to_csv(self._path, index=False)

    def get_active(self, vehicle_no: str) -> Optional[Transaction]:
        df = _read_csv(self._path, TXN_COLS)
        active = df[(df["vehicle_no"] == vehicle_no.upper()) & (df["exit_time"] == "")]
        return Transaction.from_dict(active.iloc[0].to_dict()) if not active.empty else None

    def all_active(self) -> list[Transaction]:
        df = _read_csv(self._path, TXN_COLS)
        return [Transaction.from_dict(row.to_dict())
                for _, row in df[df["exit_time"] == ""].iterrows()]

    def save(self, txn: Transaction):
        df = _read_csv(self._path, TXN_COLS)
        df = pd.concat([df, pd.DataFrame([txn.to_dict()])], ignore_index=True)
        _write_csv(self._path, df)

    def update(self, txn: Transaction):
        df = _read_csv(self._path, TXN_COLS)
        df = df[df["transaction_id"] != txn.transaction_id]  # drop old
        df = pd.concat([df, pd.DataFrame([txn.to_dict()])], ignore_index=True)
        _write_csv(self._path, df)

    def all(self) -> list[Transaction]:
        """All transactions (active + closed) — used for reports."""
        df = _read_csv(self._path, TXN_COLS)
        return [Transaction.from_dict(row.to_dict()) for _, row in df.iterrows()]