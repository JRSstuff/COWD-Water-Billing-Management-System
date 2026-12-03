"""
meter.py
CS 112 PIT - M08: Meter Specifications & Reading Validation Module
Author: Ryan G. Romero
Academic simulation only - not an official utility billing system.
"""


class Meter:
    """Represents a utility meter with private attributes and consumption calculation."""

    VALID_UTILITY_TYPES = ("water", "electricity")
    VALID_WATER_SIZES = ("1/2 inch", "3/4 inch", "1 inch", "1.5 inch", "2 inch")
    VALID_ELECTRIC_PHASES = ("Single-Phase", "Three-Phase")

    def __init__(
        self,
        meter_id: str,
        account_id: str,
        utility_type: str = "water",
        size_or_phase: str = "1/2 inch",
        multiplier: float = 1.0,
        previous_reading: float = 0.0,
    ):
        self.__meter_id = ""
        self.__account_id = ""
        self.__utility_type = "water"
        self.__size_or_phase = "1/2 inch"
        self.__multiplier = 1.0
        self.__previous_reading = 0.0
        self.__current_reading = 0.0

        self.set_meter_id(meter_id)
        self.set_account_id(account_id)
        self.set_utility_type(utility_type)
        self.set_size_or_phase(size_or_phase)
        self.set_multiplier(multiplier)
        self.set_readings(previous_reading, previous_reading)

    # --- Getters ---
    def get_meter_id(self) -> str:
        return self.__meter_id

    def get_account_id(self) -> str:
        return self.__account_id

    def get_utility_type(self) -> str:
        return self.__utility_type

    def get_size_or_phase(self) -> str:
        return self.__size_or_phase

    def get_multiplier(self) -> float:
        return self.__multiplier

    def get_previous_reading(self) -> float:
        return self.__previous_reading

    def get_current_reading(self) -> float:
        return self.__current_reading

    def get_unit(self) -> str:
        return "m³" if self.__utility_type == "water" else "kWh"

    # --- Setters with validation ---
    def set_meter_id(self, meter_id: str) -> None:
        cleaned = str(meter_id).strip()
        if not cleaned:
            raise ValueError("Meter ID cannot be blank.")
        self.__meter_id = cleaned

    def set_account_id(self, account_id: str) -> None:
        cleaned = str(account_id).strip()
        if not cleaned:
            raise ValueError("Account ID cannot be blank.")
        self.__account_id = cleaned

    def set_utility_type(self, utility_type: str) -> None:
        cleaned = str(utility_type).strip().lower()
        if cleaned not in self.VALID_UTILITY_TYPES:
            raise ValueError("Utility type must be 'water' or 'electricity'.")
        self.__utility_type = cleaned

    def set_size_or_phase(self, size_or_phase: str) -> None:
        cleaned = str(size_or_phase).strip()
        if not cleaned:
            raise ValueError("Meter size or phase cannot be blank.")
        self.__size_or_phase = cleaned

    def set_multiplier(self, multiplier: float) -> None:
        try:
            val = float(multiplier)
        except (TypeError, ValueError):
            raise ValueError("Multiplier must be a valid number.")
        if val <= 0:
            raise ValueError("Multiplier must be greater than 0.")
        self.__multiplier = val

    def set_readings(self, previous_reading: float, current_reading: float) -> None:
        try:
            from utils.input_validation import validate_readings
        except ImportError:
            try:
                from source.utils.input_validation import validate_readings
            except ImportError:
                from input_validation import validate_readings

        prev_val, curr_val = validate_readings(previous_reading, current_reading)
        self.__previous_reading = prev_val
        self.__current_reading = curr_val

    # --- Core Computation ---
    def calculate_consumption(self) -> float:
        """
        Calculates consumption:
        - Water: (current - previous) in m³ (multiplier fixed at 1.0)
        - Electricity: (current - previous) * multiplier in kWh
        """
        raw_diff = self.__current_reading - self.__previous_reading
        if self.__utility_type == "water":
            return round(raw_diff, 2)
        return round(raw_diff * self.__multiplier, 2)

    def to_dict(self) -> dict:
        return {
            "meter_id": self.__meter_id,
            "account_id": self.__account_id,
            "utility_type": self.__utility_type,
            "size_or_phase": self.__size_or_phase,
            "multiplier": self.__multiplier,
            "previous_reading": self.__previous_reading,
            "current_reading": self.__current_reading,
            "consumption": self.calculate_consumption(),
            "unit": self.get_unit(),
        }

    def __str__(self) -> str:
        return (
            f"Meter({self.__meter_id}, Acc={self.__account_id}, "
            f"Spec={self.__size_or_phase}, Mult={self.__multiplier}, "
            f"Prev={self.__previous_reading}, Curr={self.__current_reading}, "
            f"Consumption={self.calculate_consumption()} {self.get_unit()})"
        )