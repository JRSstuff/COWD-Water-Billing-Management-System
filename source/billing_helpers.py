"""
billing_helpers.py
CS 112 PIT - M05: Manual Computations & Billing Helpers
Author: Glyza R. Sabarket (Agent M05)
Academic simulation only - not an official utility billing system.
"""

from __future__ import annotations

from typing import Any


TARIFF_SCHEDULE: dict[str, dict[str, Any]] = {
    "Residential": {
        "min_charge": 210.00,
        "brackets": [
            ("11-20 m3", 10.0, 22.50),
            ("21-30 m3", 10.0, 25.50),
            ("31-40 m3", 10.0, 29.00),
            ("41+ m3", None, 33.00),
        ],
        "env_fee": 15.00,
    },
    "Commercial": {
        "min_charge": 420.00,
        "brackets": [
            ("11-20 m3", 10.0, 45.00),
            ("21-30 m3", 10.0, 51.00),
            ("31-40 m3", 10.0, 58.00),
            ("41+ m3", None, 66.00),
        ],
        "env_fee": 30.00,
    },
    "Government/Institutional": {
        "min_charge": 315.00,
        "brackets": [
            ("11-20 m3", 10.0, 33.75),
            ("21-30 m3", 10.0, 38.25),
            ("31-40 m3", 10.0, 43.50),
            ("41+ m3", None, 49.50),
        ],
        "env_fee": 20.00,
    },
}

CLASSIFICATION_ALIASES: dict[str, str] = {
    "residential": "Residential",
    "commercial": "Commercial",
    "government": "Government/Institutional",
    "government/institutional": "Government/Institutional",
    "institutional": "Government/Institutional",
}


def normalize_classification(classification: str) -> str:
    """Normalize classification string to a canonical TARIFF_SCHEDULE key."""
    key = (classification or "").strip().lower()
    if key in CLASSIFICATION_ALIASES:
        return CLASSIFICATION_ALIASES[key]
    raise ValueError(f"Unsupported COWD classification: {classification!r}")


def format_php(amount: float) -> str:
    """Format a numeric amount as PHP currency with 2 decimal places."""
    return f"PHP {amount:,.2f}"


def compute_consumption(prev_reading: float, curr_reading: float) -> float:
    """Compute water consumption in cubic meters with boundary validation."""
    if prev_reading < 0 or curr_reading < 0:
        raise ValueError("Meter readings cannot be negative.")
    if curr_reading < prev_reading:
        raise ValueError("Current reading cannot be less than previous reading.")
    return round(curr_reading - prev_reading, 2)


def compute_itemized_bill(classification: str, consumption_m3: float) -> dict[str, Any]:
    """Compute itemized COWD water bill breakdown for a classification and consumption."""
    if consumption_m3 < 0:
        raise ValueError("Consumption cannot be negative.")

    canonical = normalize_classification(classification)
    tariff = TARIFF_SCHEDULE[canonical]
    min_charge = float(tariff["min_charge"])
    env_fee = float(tariff["env_fee"])

    brackets_out: list[dict[str, Any]] = [
        {
            "label": "0-10 m3 (Minimum Charge)",
            "cubic_meters": min(consumption_m3, 10.0),
            "rate": min_charge,
            "amount": round(min_charge, 2),
        }
    ]

    remaining = max(0.0, consumption_m3 - 10.0)
    basic_charge = min_charge

    for label, capacity, rate in tariff["brackets"]:
        if remaining <= 0:
            used = 0.0
        elif capacity is None:
            used = remaining
        else:
            used = min(remaining, capacity)
        amount = round(used * rate, 2)
        brackets_out.append(
            {
                "label": label,
                "cubic_meters": round(used, 2),
                "rate": rate,
                "amount": amount,
            }
        )
        basic_charge = round(basic_charge + amount, 2)
        remaining = round(remaining - used, 2)

    total_due = round(basic_charge + env_fee, 2)
    return {
        "classification": canonical,
        "consumption_m3": round(consumption_m3, 2),
        "brackets": brackets_out,
        "basic_charge": basic_charge,
        "env_fee": env_fee,
        "total_due": total_due,
    }


def _extract_field(record: Any, attr_name: str, getter_name: str) -> str:
    """Extract a string field from a dict or model object."""
    if isinstance(record, dict):
        return str(record.get(attr_name, "")).strip()
    getter = getattr(record, getter_name, None)
    if callable(getter):
        return str(getter()).strip()
    return str(getattr(record, attr_name, "")).strip()


def has_duplicate_period_bill(bills: list[Any], account_id: str, period: str) -> bool:
    """Return True if a bill already exists for the given account_id and billing period."""
    target_acc = (account_id or "").strip().upper()
    target_period = (period or "").strip().upper()
    if not target_acc or not target_period:
        return False

    for bill in bills:
        acc = _extract_field(bill, "account_id", "get_account_id").upper()
        per = _extract_field(bill, "period", "get_period").upper()
        if acc == target_acc and per == target_period:
            return True
    return False
