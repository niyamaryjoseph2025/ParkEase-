"""
core/services.py - Business Logic (Phases 1-7)

Rules:
  - No print(), no input(), no file I/O.
  - Every public method returns a dict with "status" + data keys.
  - Validation always runs before any logic.
"""

import math
import logging
from datetime import datetime
from typing import Optional

from parking_system.core.model import Slot, Transaction
from parking_system.core.validators import ValidationService

logger = logging.getLogger(__name__)


# ── PricingService ────────────────────────────────────────────────────────────

class PricingService:
    """Calculates parking fees. Configured via config.py or direct args."""

    def __init__(self, rate_per_hour: float = 20.0, grace_minutes: int = 15):
        self.rate_per_hour = rate_per_hour
        self.grace_minutes = grace_minutes

    def calculate_fee(self, entry_time: datetime, exit_time: datetime) -> float:
        """
        Fee = 0 if parked within grace period.
        After that, rounds up to the nearest full hour.
        """
        total_minutes = (exit_time - entry_time).total_seconds() / 60
        if total_minutes <= self.grace_minutes:
            return 0.0
        billable = total_minutes - self.grace_minutes
        hours = math.ceil(billable / 60)
        return round(hours * self.rate_per_hour, 2)

    def estimate_fee(self, entry_time: datetime) -> float:
        """Fee if the vehicle were to exit right now."""
        return self.calculate_fee(entry_time, datetime.now())


# ── ParkingService ────────────────────────────────────────────────────────────

class ParkingService:
    """
    Main service — assign, exit, find vehicles.
    Repositories are injected so Phase 1 (in-memory) and Phase 2 (CSV) use the same code.

    Phase 1 (no CSV needed):
        ps = ParkingService()

    Phase 2+ (CSV-backed):
        ps = ParkingService(slot_repo=SlotRepository(), txn_repo=TransactionRepository())
    """

    def __init__(self, slot_repo=None, txn_repo=None, pricing=None, validator=None):
        self._slots    = slot_repo or _MemorySlotRepo()
        self._txns     = txn_repo  or _MemoryTxnRepo()
        self._pricing  = pricing   or PricingService()
        self._validate = validator or ValidationService()

    # ── assign_slot ───────────────────────────────────────────────────────────

    def assign_slot(self, vehicle_no: str, phone: str) -> dict:
        """Park a vehicle. Returns { status, slot_id, entry_time, transaction_id } on success."""
        vehicle_no = self._validate.sanitize_string(vehicle_no)
        phone = phone.strip()

        if not self._validate.validate_vehicle(vehicle_no):
            return {"status": "error", "reason": "Invalid vehicle number format."}
        if not self._validate.validate_phone(phone):
            return {"status": "error", "reason": "Phone must be exactly 10 digits."}
        if self._txns.get_active(vehicle_no):
            return {"status": "error", "reason": f"{vehicle_no} is already parked."}

        free_slot = next((s for s in self._slots.all() if not s.is_occupied and s.is_active), None)
        if not free_slot:
            return {"status": "error", "reason": "Parking lot is full."}

        entry_time = datetime.now()
        free_slot.occupy(vehicle_no)
        self._slots.save(free_slot)

        txn = Transaction(vehicle_no=vehicle_no, phone=phone,
                          slot_id=free_slot.slot_id, entry_time=entry_time)
        self._txns.save(txn)

        logger.info("ASSIGN | %s → %s | %s", vehicle_no, free_slot.slot_id, txn.transaction_id)
        return {
            "status":         "assigned",
            "slot_id":        free_slot.slot_id,
            "vehicle_no":     vehicle_no,
            "phone":          phone,
            "entry_time":     entry_time.isoformat(),
            "transaction_id": txn.transaction_id,
        }

    # ── exit_vehicle ──────────────────────────────────────────────────────────

    def exit_vehicle(self, vehicle_no: str) -> dict:
        """Exit a vehicle. Returns { status, fee, duration_minutes, ... } on success."""
        vehicle_no = self._validate.sanitize_string(vehicle_no)
        txn = self._txns.get_active(vehicle_no)

        if not txn:
            return {"status": "error", "reason": f"{vehicle_no} is not currently parked."}

        exit_time = datetime.now()
        fee = self._pricing.calculate_fee(txn.entry_time, exit_time)
        txn.close(exit_time, fee)
        self._txns.update(txn)

        slot = self._slots.get(txn.slot_id)
        if slot:
            slot.vacate()
            self._slots.save(slot)

        logger.info("EXIT | %s ← %s | ₹%.2f | %s min", vehicle_no, txn.slot_id, fee, txn.duration_minutes())
        return {
            "status":           "exited",
            "slot_id":          txn.slot_id,
            "vehicle_no":       vehicle_no,
            "entry_time":       txn.entry_time.isoformat(),
            "exit_time":        exit_time.isoformat(),
            "duration_minutes": txn.duration_minutes(),
            "fee":              fee,
            "transaction_id":   txn.transaction_id,
        }

    # ── find_vehicle ──────────────────────────────────────────────────────────

    def find_vehicle(self, query: str) -> dict:
        """Search by plate or phone. Returns vehicle info + estimated fee."""
        query = self._validate.sanitize_string(query)
        if not query:
            return {"status": "error", "reason": "Search query cannot be empty."}

        match = next(
            (t for t in self._txns.all_active()
             if t.vehicle_no == query.upper() or t.phone == query),
            None,
        )
        if not match:
            return {"status": "not_found", "reason": f"No active record for '{query}'."}

        return {
            "status":        "found",
            "vehicle_no":    match.vehicle_no,
            "phone":         match.phone,
            "slot_id":       match.slot_id,
            "entry_time":    match.entry_time.isoformat(),
            "estimated_fee": self._pricing.estimate_fee(match.entry_time),
            "transaction_id": match.transaction_id,
        }

    # ── slot_summary ──────────────────────────────────────────────────────────

    def get_slot_summary(self) -> dict:
        """Snapshot of slot occupancy."""
        all_slots = self._slots.all()
        active    = [s for s in all_slots if s.is_active]
        occupied  = [s for s in active if s.is_occupied]
        return {
            "status":    "ok",
            "total":     len(all_slots),
            "active":    len(active),
            "occupied":  len(occupied),
            "available": len(active) - len(occupied),
            "slots":     [s.to_dict() for s in all_slots],
        }

    # ── admin helpers (Phase 7) ───────────────────────────────────────────────

    def add_slot(self, slot_id: str) -> dict:
        slot_id = slot_id.strip().upper()
        if self._slots.get(slot_id):
            return {"status": "error", "reason": f"Slot '{slot_id}' already exists."}
        self._slots.save(Slot(slot_id=slot_id))
        return {"status": "ok", "slot_id": slot_id, "action": "added"}

    def deactivate_slot(self, slot_id: str) -> dict:
        slot = self._slots.get(slot_id.strip().upper())
        if not slot:
            return {"status": "error", "reason": f"Slot '{slot_id}' not found."}
        if slot.is_occupied:
            return {"status": "error", "reason": f"Slot '{slot_id}' is occupied."}
        slot.is_active = False
        self._slots.save(slot)
        return {"status": "ok", "slot_id": slot_id, "action": "deactivated"}


# ── Phase-1 in-memory repos (replaced by CSV repos in Phase 2) ───────────────

class _MemorySlotRepo:
    """
    In-memory slot repository for Phase 1 testing.
    
    Stores slots in a dictionary for fast access without file I/O.
    Replaced by SlotRepository in Phase 2 for persistent CSV storage.
    """
    
    def __init__(self):
        """
        Initialize with predefined slot layout (A1-A5, B1-B5).
        """
        self._data = {f"{r}{n}": Slot(slot_id=f"{r}{n}")
                      for r in ("A", "B") for n in range(1, 6)}

    def all(self):
        """Retrieve all slots."""
        return list(self._data.values())
    
    def get(self, sid):
        """Retrieve a single slot by ID."""
        return self._data.get(sid)
    
    def save(self, slot):
        """Update a slot in memory."""
        self._data[slot.slot_id] = slot


class _MemoryTxnRepo:
    """
    In-memory transaction repository for Phase 1 testing.
    
    Maintains separate lists for active and closed transactions.
    Replaced by TransactionRepository in Phase 2 for persistent CSV storage.
    """
    
    def __init__(self):
        """
        Initialize with empty active and closed transaction lists.
        """
        self._active = {}   # vehicle_no → Transaction
        self._closed = []

    def get_active(self, v):
        """Retrieve active transaction for a vehicle."""
        return self._active.get(v.upper())
    
    def all_active(self):
        """Retrieve all active transactions."""
        return list(self._active.values())
    
    def save(self, txn):
        """Save a new transaction as active."""
        self._active[txn.vehicle_no] = txn
    
    def update(self, txn):
        """
        Update transaction status.
        
        If transaction is closed (has exit_time), move to closed list.
        Otherwise, update in active dict.
        """
        if not txn.is_active:
            self._closed.append(self._active.pop(txn.vehicle_no, txn))
        else:
            self._active[txn.vehicle_no] = txn