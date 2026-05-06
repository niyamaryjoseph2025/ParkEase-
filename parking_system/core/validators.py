"""
core/validators.py — Input Validation (Phase 3)

ValidationService lives here as the canonical import.
The copy in services.py is kept only for convenience during Phase 1.
From Phase 3 onwards, import exclusively from this module.

Usage:
    from core.validators import ValidationService
    v = ValidationService()
    v.validate_vehicle("KL01AB1234")  # True
    v.validate_phone("9876543210")    # True
"""

import re
import logging

logger = logging.getLogger(__name__)


class ValidationService:
    """
    Stateless regex-based validators plus string sanitizer.

    All validate_* methods:
      - Accept any input without raising.
      - Return True (valid) or False (invalid).
      - Log a DEBUG message on failure for traceability.
    """

    # Standard Indian plate: 2 letters + 2 digits + 1–3 letters + 4 digits
    # Examples: KL01AB1234  MH12DE1433  DL3CAB1234
    _VEHICLE_RE = re.compile(r"^[A-Z]{2}\d{2}[A-Z]{1,3}\d{4}$")

    # Exactly 10 digits — no spaces, no country code
    _PHONE_RE = re.compile(r"^\d{10}$")

    # Characters that must not appear in stored strings (CSV injection, newlines)
    _UNSAFE_RE = re.compile(r'["\n\r,\\]')

    # ---------------------------------------------------------------------------
    # Validators
    # ---------------------------------------------------------------------------

    def validate_vehicle(self, vehicle_no: str) -> bool:
        """
        True if vehicle_no is a valid Indian plate number.

        Examples:
            "KL01AB1234" → True
            "kl01ab1234" → True  (case-insensitive)
            "KL01A123"   → False
            ""            → False
        """
        if not vehicle_no or not isinstance(vehicle_no, str):
            logger.debug("validate_vehicle: empty or non-string input")
            return False
        result = bool(self._VEHICLE_RE.match(vehicle_no.strip().upper()))
        if not result:
            logger.debug("validate_vehicle: '%s' failed regex", vehicle_no)
        return result

    def validate_phone(self, phone: str) -> bool:
        """
        True if phone is exactly 10 numeric digits.

        Examples:
            "9876543210" → True
            "987654321"  → False  (9 digits)
            "98765 3210" → False  (space)
            "+919876543" → False  (country code)
        """
        if not phone or not isinstance(phone, str):
            logger.debug("validate_phone: empty or non-string input")
            return False
        result = bool(self._PHONE_RE.match(phone.strip()))
        if not result:
            logger.debug("validate_phone: '%s' failed regex", phone)
        return result

    def validate_slot_id(self, slot_id: str) -> bool:
        """
        True if slot_id is a non-empty alphanumeric string (max 5 chars).
        Examples: "A1", "B12", "C3" → True.  "", "AA123456" → False.
        """
        if not slot_id or not isinstance(slot_id, str):
            return False
        stripped = slot_id.strip().upper()
        return bool(re.match(r"^[A-Z]\d{1,3}$", stripped))

    # ---------------------------------------------------------------------------
    # Sanitizer
    # ---------------------------------------------------------------------------

    def sanitize_string(self, value: str) -> str:
        """
        Remove characters that would break CSV storage or allow injection.
        
        Strips dangerous characters that could:
        - Break CSV format (commas, newlines, quotes)
        - Introduce escape injection (backslashes)
        - Corrupt data integrity
        
        Args:
            value: Input string to sanitize
        
        Returns:
            Cleaned string in uppercase, stripped of whitespace and unsafe chars
        """
        if not isinstance(value, str):
            return ""
        return self._UNSAFE_RE.sub("", value).strip().upper()

    # ---------------------------------------------------------------------------
    # Composite — validate a full entry payload in one call
    # ---------------------------------------------------------------------------

    def validate_entry_payload(self, vehicle_no: str, phone: str) -> dict:
        """
        Validate both vehicle number and phone in one call.
        
        Useful for pre-checks before initiating parking operations.
        Validates in order: vehicle first, then phone.
        
        Args:
            vehicle_no: Vehicle plate number
            phone: Owner contact number
        
        Returns:
            { "valid": True } if both fields are valid
            
            { "valid": False, "field": "vehicle_no"|"phone", "reason": str }
            if either field fails validation
        """
        if not self.validate_vehicle(vehicle_no):
            return {
                "valid": False,
                "field": "vehicle_no",
                "reason": f"'{vehicle_no}' is not a valid vehicle number.",
            }
        if not self.validate_phone(phone):
            return {
                "valid": False,
                "field": "phone",
                "reason": "Phone must be exactly 10 digits.",
            }
        return {"valid": True}