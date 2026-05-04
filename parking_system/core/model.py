"""
core/models.py — Domain Entities
Pure data classes. No I/O, no business logic, no imports from other project layers.
"""

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


def _generate_txn_id() -> str:
    """Return a short, unique transaction ID."""
    return "TXN-" + uuid.uuid4().hex[:8].upper()


# ---------------------------------------------------------------------------
# Slot
# ---------------------------------------------------------------------------

@dataclass
class Slot:
    """
    Represents a single physical parking slot.

    Attributes:
        slot_id:     Unique identifier e.g. "A1", "B3".
        is_occupied: True when a vehicle is parked here.
        is_active:   False if the slot has been deactivated by admin (Phase 7).
        vehicle_no:  Plate of the currently parked vehicle, or None.
    """
    slot_id: str
    is_occupied: bool = False
    is_active: bool = True
    vehicle_no: Optional[str] = None

    def occupy(self, vehicle_no: str) -> None:
        """Mark slot as occupied by the given vehicle."""
        self.is_occupied = True
        self.vehicle_no = vehicle_no.strip().upper()

    def vacate(self) -> None:
        """Mark slot as free."""
        self.is_occupied = False
        self.vehicle_no = None

    def deactivate(self) -> None:
        """Admin: take slot out of service."""
        self.is_active = False

    def activate(self) -> None:
        """Admin: put slot back into service."""
        self.is_active = True

    def to_dict(self) -> dict:
        return {
            "slot_id": self.slot_id,
            "is_occupied": self.is_occupied,
            "is_active": self.is_active,
            "vehicle_no": self.vehicle_no if self.vehicle_no else "",
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Slot":
        """
        Build a Slot from a dict (e.g. a CSV row).
        Tolerates missing optional keys gracefully.
        """
        def _bool(val) -> bool:
            if isinstance(val, bool):
                return val
            return str(val).strip().lower() in ("true", "1", "yes")

        return cls(
            slot_id=str(data["slot_id"]).strip(),
            is_occupied=_bool(data.get("is_occupied", False)),
            is_active=_bool(data.get("is_active", True)),
            vehicle_no=str(data["vehicle_no"]).strip() or None
            if data.get("vehicle_no")
            else None,
        )


# ---------------------------------------------------------------------------
# VehicleRecord
# ---------------------------------------------------------------------------

@dataclass
class VehicleRecord:
    """
    Lightweight snapshot of a parked vehicle — used only for search results.
    Not persisted directly; derived from an active Transaction.

    Attributes:
        vehicle_no:  Plate number.
        phone:       Owner contact number.
        slot_id:     Slot where the vehicle is parked.
        entry_time:  Datetime of entry.
    """
    vehicle_no: str
    phone: str
    slot_id: str
    entry_time: datetime

    def to_dict(self) -> dict:
        return {
            "vehicle_no": self.vehicle_no,
            "phone": self.phone,
            "slot_id": self.slot_id,
            "entry_time": self.entry_time.isoformat(),
        }


# ---------------------------------------------------------------------------
# Transaction
# ---------------------------------------------------------------------------

@dataclass
class Transaction:
    """
    Record of a single parking session.
    Open (exit_time=None) while vehicle is parked; closed on exit.

    Attributes:
        transaction_id: Auto-generated unique ID e.g. "TXN-3F8A1C2D".
        vehicle_no:     Plate number.
        phone:          Owner contact number.
        slot_id:        Slot used.
        entry_time:     Datetime of entry.
        exit_time:      Datetime of exit — None while still parked.
        fee:            Amount charged — None until exit.
    """
    vehicle_no: str
    phone: str
    slot_id: str
    entry_time: datetime
    transaction_id: str = field(default_factory=_generate_txn_id)
    exit_time: Optional[datetime] = None
    fee: Optional[float] = None

    @property
    def is_active(self) -> bool:
        """True while the vehicle is still parked."""
        return self.exit_time is None

    def close(self, exit_time: datetime, fee: float) -> None:
        """
        Finalise the transaction on vehicle exit.
        Raises ValueError if already closed.
        """
        if not self.is_active:
            raise ValueError(
                f"Transaction {self.transaction_id} is already closed."
            )
        self.exit_time = exit_time
        self.fee = round(fee, 2)

    def duration_minutes(self) -> Optional[float]:
        """Return total parked duration in minutes, or None if still active."""
        if self.exit_time is None:
            return None
        return round((self.exit_time - self.entry_time).total_seconds() / 60, 1)

    def to_dict(self) -> dict:
        return {
            "transaction_id": self.transaction_id,
            "vehicle_no": self.vehicle_no,
            "phone": self.phone,
            "slot_id": self.slot_id,
            "entry_time": self.entry_time.isoformat(),
            "exit_time": self.exit_time.isoformat() if self.exit_time else "",
            "fee": self.fee if self.fee is not None else "",
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Transaction":
        """
        Reconstruct a Transaction from a dict (e.g. a CSV row).
        Raises KeyError if mandatory fields are missing.
        Raises ValueError if datetime fields cannot be parsed.
        """
        exit_time_raw = data.get("exit_time", "")
        fee_raw = data.get("fee", "")

        return cls(
            transaction_id=str(data["transaction_id"]).strip(),
            vehicle_no=str(data["vehicle_no"]).strip(),
            phone=str(data["phone"]).strip(),
            slot_id=str(data["slot_id"]).strip(),
            entry_time=datetime.fromisoformat(str(data["entry_time"]).strip()),
            exit_time=datetime.fromisoformat(str(exit_time_raw).strip())
            if exit_time_raw and str(exit_time_raw).strip()
            else None,
            fee=float(fee_raw)
            if fee_raw != "" and fee_raw is not None
            else None,
        )