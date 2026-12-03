"""
input_validation.py
CS 112 PIT - M08: Meter Specifications & Reading Validation Module
Author: Ryan G. Romero
Academic simulation only - not an official utility billing system.
"""

ERROR_CATALOG = {
    "ERR_BLANK_PREV": "Previous reading is required and cannot be blank.",
    "ERR_BLANK_CURR": "Current reading is required and cannot be blank.",
    "ERR_NON_NUMERIC_PREV": "Previous reading must be a valid numeric value.",
    "ERR_NON_NUMERIC_CURR": "Current reading must be a valid numeric value.",
    "ERR_NEGATIVE_PREV": "Previous reading cannot be negative (must be >= 0).",
    "ERR_NEGATIVE_CURR": "Current reading cannot be negative (must be >= 0).",
    "ERR_REVERSED": "Current reading cannot be less than the previous reading.",
    "ERR_MULTIPLIER": "Meter multiplier must be a positive number greater than 0.",
    "ERR_DUPLICATE_METER": "Meter ID already exists. Each meter ID must be unique.",
    "ERR_BLANK_METER_ID": "Meter ID and Account ID are required.",
}


def validate_readings(prev_input, curr_input) -> tuple[float, float]:
    """
    Validates previous and current meter readings using try/except.
    Rejects blank, non-numeric, negative, and reversed (curr < prev) readings.
    Returns (prev_float, curr_float) on success or raises ValueError with a clear message.
    """
    prev_str = "" if prev_input is None else str(prev_input).strip()
    curr_str = "" if curr_input is None else str(curr_input).strip()

    if prev_str == "":
        raise ValueError(ERROR_CATALOG["ERR_BLANK_PREV"])
    if curr_str == "":
        raise ValueError(ERROR_CATALOG["ERR_BLANK_CURR"])

    try:
        prev_val = float(prev_str)
    except ValueError:
        raise ValueError(ERROR_CATALOG["ERR_NON_NUMERIC_PREV"])

    try:
        curr_val = float(curr_str)
    except ValueError:
        raise ValueError(ERROR_CATALOG["ERR_NON_NUMERIC_CURR"])

    if prev_val < 0:
        raise ValueError(ERROR_CATALOG["ERR_NEGATIVE_PREV"])
    if curr_val < 0:
        raise ValueError(ERROR_CATALOG["ERR_NEGATIVE_CURR"])

    if curr_val < prev_val:
        raise ValueError(ERROR_CATALOG["ERR_REVERSED"])

    return prev_val, curr_val


def validate_multiplier(mult_input, utility_type: str = "water") -> float:
    """
    Validates meter multiplier.
    Water meters enforce a 1.0 multiplier; electricity meters accept positive multipliers.
    """
    if str(utility_type).strip().lower() == "water":
        return 1.0

    mult_str = "" if mult_input is None else str(mult_input).strip()
    if mult_str == "":
        raise ValueError(ERROR_CATALOG["ERR_MULTIPLIER"])

    try:
        mult_val = float(mult_str)
    except ValueError:
        raise ValueError(ERROR_CATALOG["ERR_MULTIPLIER"])

    if mult_val <= 0:
        raise ValueError(ERROR_CATALOG["ERR_MULTIPLIER"])

    return mult_val


def is_duplicate_meter_id(meter_id: str, existing_meters: list) -> bool:
    """Checks via a loop whether a Meter ID already exists in the stored meter list."""
    target = str(meter_id).strip().upper()
    for meter in existing_meters:
        existing_id = (
            meter.get_meter_id()
            if hasattr(meter, "get_meter_id")
            else str(meter.get("meter_id", ""))
        )
        if existing_id.strip().upper() == target:
            return True
    return False