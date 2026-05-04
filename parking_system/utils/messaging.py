"""
utils/messaging.py - Messaging & Logs (Phase 6)
Formats human-readable messages and saves them to a log file.
No print() here — the GUI/CLI calls these and decides what to display.
"""

from datetime import datetime
from pathlib import Path

LOG_FILE = Path(__file__).parent.parent / "data" / "parkease.log"


class MessagingService:

    @staticmethod
    def format_assign(result: dict) -> str:
        """Confirmation message shown after a vehicle is parked."""
        return (
            f"✅ Slot Assigned!\n"
            f"   Vehicle : {result['vehicle_no']}\n"
            f"   Slot    : {result['slot_id']}\n"
            f"   Phone   : {result['phone']}\n"
            f"   Entry   : {result['entry_time']}\n"
            f"   Txn ID  : {result['transaction_id']}"
        )

    @staticmethod
    def format_exit(result: dict) -> str:
        """Receipt shown when a vehicle exits."""
        return (
            f"🚗 Vehicle Exited!\n"
            f"   Vehicle  : {result['vehicle_no']}\n"
            f"   Slot     : {result['slot_id']}\n"
            f"   Duration : {result['duration_minutes']} min\n"
            f"   Fee      : ₹{result['fee']:.2f}\n"
            f"   Txn ID   : {result['transaction_id']}"
        )

    @staticmethod
    def format_find(result: dict) -> str:
        """Info shown when a vehicle is found."""
        return (
            f"🔍 Vehicle Found!\n"
            f"   Vehicle       : {result['vehicle_no']}\n"
            f"   Slot          : {result['slot_id']}\n"
            f"   Entry         : {result['entry_time']}\n"
            f"   Estimated Fee : ₹{result['estimated_fee']:.2f}"
        )

    @staticmethod
    def format_error(result: dict) -> str:
        return f"❌ Error: {result.get('reason', 'Unknown error')}"

    @staticmethod
    def save_log(operation: str, details: dict):
        """
        Append a single log line to parkease.log.
        Format: [2026-04-28 14:35:00] ASSIGN | KL01AB1234 → A1 | TXN-3F8A1C2D
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        summary   = " | ".join(f"{k}={v}" for k, v in details.items())
        line      = f"[{timestamp}] {operation.upper()} | {summary}\n"

        LOG_FILE.parent.mkdir(exist_ok=True)
        with open(LOG_FILE, "a") as f:
            f.write(line)