"""
tariff.py
CS 112 PIT - M07: Tariff Management Module
Author: Kirby Brian O. Suarez
Academic simulation only - not an official utility billing system.
"""

from typing import List, Dict, Optional


class Tariff:
    """Represents an approved COWD water tariff schedule with progressive brackets."""

    VALID_CLASSIFICATIONS = (
        "Residential",
        "Commercial",
        "Government",
        "Government/Institutional",
    )
    VALID_METER_SIZES = ("1/2 inch", "3/4 inch", "1 inch", "1.5 inch", "2 inch")

    def __init__(
        self,
        tariff_id: str,
        classification: str = "Residential",
        meter_size: str = "1/2 inch",
        effective_period: str = "2026-Q1",
        minimum_charge: float = 180.0,
        tier_rates: Optional[List[Dict]] = None,
        environmental_fee: float = 15.0,
        vat_rate: float = 0.12,
    ):
        self.__tariff_id = ""
        self.__classification = "Residential"
        self.__meter_size = "1/2 inch"
        self.__effective_period = ""
        self.__minimum_charge = 0.0
        self.__tier_rates: List[Dict] = []
        self.__environmental_fee = 0.0
        self.__vat_rate = 0.12

        self.set_tariff_id(tariff_id)
        self.set_classification(classification)
        self.set_meter_size(meter_size)
        self.set_effective_period(effective_period)
        self.set_minimum_charge(minimum_charge)
        if tier_rates is None:
            tier_rates = [
                {"min_m3": 0, "max_m3": 10, "rate_per_m3": 0.0},
                {"min_m3": 11, "max_m3": 20, "rate_per_m3": 20.50},
                {"min_m3": 21, "max_m3": 30, "rate_per_m3": 24.00},
                {"min_m3": 31, "max_m3": 40, "rate_per_m3": 28.50},
                {"min_m3": 41, "max_m3": None, "rate_per_m3": 33.00},
            ]
        self.set_tier_rates(tier_rates)
        self.set_environmental_fee(environmental_fee)
        self.set_vat_rate(vat_rate)

    # --- Getters ---
    def get_tariff_id(self) -> str:
        return self.__tariff_id

    def get_classification(self) -> str:
        return self.__classification

    def get_meter_size(self) -> str:
        return self.__meter_size

    def get_effective_period(self) -> str:
        return self.__effective_period

    def get_minimum_charge(self) -> float:
        return self.__minimum_charge

    def get_tier_rates(self) -> List[Dict]:
        return [dict(tier) for tier in self.__tier_rates]

    def get_environmental_fee(self) -> float:
        return self.__environmental_fee

    def get_vat_rate(self) -> float:
        return self.__vat_rate

    # --- Setters with validation (TC-03 & TC-12) ---
    def set_tariff_id(self, tariff_id: str) -> None:
        if not isinstance(tariff_id, str) or not tariff_id.strip():
            raise ValueError("Tariff ID must be a non-empty string.")
        self.__tariff_id = tariff_id.strip()

    def set_classification(self, classification: str) -> None:
        if (
            not isinstance(classification, str)
            or classification.strip() not in self.VALID_CLASSIFICATIONS
        ):
            raise ValueError(
                f"Classification must be one of {self.VALID_CLASSIFICATIONS}."
            )
        self.__classification = classification.strip()

    def set_meter_size(self, meter_size: str) -> None:
        if (
            not isinstance(meter_size, str)
            or meter_size.strip() not in self.VALID_METER_SIZES
        ):
            raise ValueError(f"Meter size must be one of {self.VALID_METER_SIZES}.")
        self.__meter_size = meter_size.strip()

    def set_effective_period(self, effective_period: str) -> None:
        if not isinstance(effective_period, str) or not effective_period.strip():
            raise ValueError("Effective period must be a non-empty string.")
        self.__effective_period = effective_period.strip()

    def set_minimum_charge(self, minimum_charge: float) -> None:
        try:
            val = float(minimum_charge)
        except (TypeError, ValueError) as exc:
            raise ValueError("Minimum charge must be a valid number.") from exc
        if val < 0:
            raise ValueError("Minimum charge cannot be negative.")
        self.__minimum_charge = round(val, 2)

    def set_environmental_fee(self, environmental_fee: float) -> None:
        try:
            val = float(environmental_fee)
        except (TypeError, ValueError) as exc:
            raise ValueError("Environmental fee must be a valid number.") from exc
        if val < 0:
            raise ValueError("Environmental fee cannot be negative.")
        self.__environmental_fee = round(val, 2)

    def set_vat_rate(self, vat_rate: float) -> None:
        try:
            val = float(vat_rate)
        except (TypeError, ValueError) as exc:
            raise ValueError("VAT rate must be a valid number.") from exc
        if val < 0 or val > 1:
            raise ValueError("VAT rate must be between 0.0 and 1.0.")
        self.__vat_rate = round(val, 4)

    def set_tier_rates(self, tier_rates: List[Dict]) -> None:
        if not isinstance(tier_rates, list) or len(tier_rates) == 0:
            raise ValueError("Tier rates must be a non-empty list of brackets.")

        validated: List[Dict] = []
        for idx, tier in enumerate(tier_rates):
            if not isinstance(tier, dict):
                raise ValueError(f"Tier bracket #{idx + 1} must be a dictionary.")
            if "min_m3" not in tier or "rate_per_m3" not in tier:
                raise ValueError(
                    f"Tier bracket #{idx + 1} is missing required keys ('min_m3', 'rate_per_m3')."
                )
            try:
                min_m3 = float(tier["min_m3"])
                max_val = tier.get("max_m3", None)
                max_m3 = None if max_val is None else float(max_val)
                rate = float(tier["rate_per_m3"])
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"Tier bracket #{idx + 1} contains non-numeric values."
                ) from exc

            if min_m3 < 0 or rate < 0 or (max_m3 is not None and max_m3 < 0):
                raise ValueError(
                    f"Tier bracket #{idx + 1} cannot contain negative values."
                )
            if max_m3 is not None and max_m3 < min_m3:
                raise ValueError(
                    f"Tier bracket #{idx + 1} has max_m3 ({max_m3}) < min_m3 ({min_m3})."
                )

            validated.append(
                {
                    "min_m3": min_m3,
                    "max_m3": max_m3,
                    "rate_per_m3": round(rate, 2),
                }
            )

        # Sort by min_m3 and check for overlaps
        validated.sort(key=lambda b: b["min_m3"])
        for i in range(1, len(validated)):
            prev = validated[i - 1]
            curr = validated[i]
            if prev["max_m3"] is None:
                raise ValueError(
                    "Unbounded bracket (max_m3=None) must be the final bracket; "
                    "subsequent brackets overlap."
                )
            if curr["min_m3"] <= prev["max_m3"]:
                raise ValueError(
                    f"Overlapping rate brackets detected: "
                    f"[{prev['min_m3']}-{prev['max_m3']}] overlaps with "
                    f"[{curr['min_m3']}-{curr['max_m3']}]."
                )

        self.__tier_rates = validated

    # --- Business Logic ---
    def compute_charge(self, consumption_m3: float) -> Dict:
        """Compute progressive water charge, environmental fee, VAT, and total due."""
        try:
            consumption = float(consumption_m3)
        except (TypeError, ValueError) as exc:
            raise ValueError("Consumption must be a valid number.") from exc
        if consumption < 0:
            raise ValueError("Consumption cannot be negative.")

        water_charge = self.__minimum_charge
        breakdown = []

        for tier in self.__tier_rates:
            t_min = tier["min_m3"]
            t_max = tier["max_m3"]
            rate = tier["rate_per_m3"]

            if consumption < t_min:
                continue

            if t_max is None:
                billable = consumption - max(t_min - 1, 0) if t_min > 0 else consumption
            else:
                upper = min(consumption, t_max)
                billable = upper - max(t_min - 1, 0) if t_min > 0 else upper

            billable = max(0.0, billable)
            tier_amount = round(billable * rate, 2)
            water_charge += tier_amount
            breakdown.append(
                {
                    "bracket": f"{t_min}-{t_max if t_max is not None else '+'} m³",
                    "billable_m3": round(billable, 2),
                    "rate_per_m3": rate,
                    "amount": tier_amount,
                }
            )

        water_charge = round(water_charge, 2)
        env_fee = round(self.__environmental_fee, 2)
        subtotal = water_charge + env_fee
        vat = round(subtotal * self.__vat_rate, 2)
        total_due = round(subtotal + vat, 2)

        return {
            "consumption_m3": round(consumption, 2),
            "water_charge": water_charge,
            "environmental_fee": env_fee,
            "vat": vat,
            "total_due": total_due,
            "breakdown": breakdown,
        }

    def to_dict(self) -> Dict:
        return {
            "tariff_id": self.__tariff_id,
            "classification": self.__classification,
            "meter_size": self.__meter_size,
            "effective_period": self.__effective_period,
            "minimum_charge": self.__minimum_charge,
            "tier_rates": self.get_tier_rates(),
            "environmental_fee": self.__environmental_fee,
            "vat_rate": self.__vat_rate,
        }
