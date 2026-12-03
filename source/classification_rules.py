"""
classification_rules.py
CS 112 PIT - M04: Official Tariffs & Classification Rules
Author: Agent M04
Academic simulation only – not an official utility billing system.
"""

from copy import deepcopy
from datetime import datetime


VALID_CLASSIFICATIONS = (
    "Residential",
    "Commercial/Industrial",
    "Government",
    "Bulk/Wholesale",
)

NON_BUSINESS_CLASSIFICATIONS = ("Residential", "Government")
BUSINESS_CLASSIFICATIONS = ("Commercial/Industrial", "Bulk/Wholesale")

VALID_METER_SIZES = ('1/2"', '3/4"', '1"', '1 1/2"', '2"')

CONSUMPTION_BRACKETS = ("0-10", "11-20", "21-30", "31-40", "41+")

# Only verified, publicly documented COWD rates are stored here.
# Unverified brackets/sizes are explicitly None ("Not Modeled") — never fabricated.
DOCUMENTED_TARIFF_SCHEDULES = {
    "Residential": {
        '1/2"': {
            "effective_date": "2014-01-01",
            "0-10": 218.40,  # Minimum charge for first 10 m³ (₱21.84/m³ base)
            "11-20": None,
            "21-30": None,
            "31-40": None,
            "41+": None,
            "modeled_status": "Partial (0-10 m³ minimum documented; 11+ m³ not modeled)",
            "source": "COWD / LWUA 2014 Baseline Disclosure (cowd.gov.ph)",
        },
    },
}

SENIOR_DISCOUNT_RATE = 0.05
SENIOR_MAX_CONSUMPTION_M3 = 30.0


class ClassificationRule:
    """Represents a COWD customer classification, business-type validation,
    and documented tariff/rate-snapshot lookup.
    """

    def __init__(
        self,
        classification="Residential",
        business_type="N/A",
        meter_size='1/2"',
        is_senior_citizen=False,
    ):
        self.__classification = None
        self.__business_type = "N/A"
        self.__meter_size = '1/2"'
        self.__is_senior_citizen = bool(is_senior_citizen)

        self.classification = classification
        self.business_type = business_type
        self.meter_size = meter_size

    @property
    def classification(self):
        return self.__classification

    @classification.setter
    def classification(self, value):
        if value not in VALID_CLASSIFICATIONS:
            raise ValueError(
                f"Invalid classification '{value}'. Must be one of {VALID_CLASSIFICATIONS}."
            )
        self.__classification = value
        # Enforce N/A for non-business classifications
        if value in NON_BUSINESS_CLASSIFICATIONS:
            self.__business_type = "N/A"

    @property
    def business_type(self):
        return self.__business_type

    @business_type.setter
    def business_type(self, value):
        cleaned = (value or "").strip()
        if self.__classification in NON_BUSINESS_CLASSIFICATIONS:
            # Non-business accounts must be "N/A"; business type never auto-overrides tariff
            self.__business_type = "N/A"
            return
        if not cleaned or cleaned.upper() == "N/A":
            raise ValueError(
                f"Business Type is required for '{self.__classification}' accounts."
            )
        self.__business_type = cleaned

    @property
    def meter_size(self):
        return self.__meter_size

    @meter_size.setter
    def meter_size(self, value):
        if value not in VALID_METER_SIZES:
            raise ValueError(
                f"Invalid meter size '{value}'. Must be one of {VALID_METER_SIZES}."
            )
        self.__meter_size = value

    @property
    def is_senior_citizen(self):
        return self.__is_senior_citizen

    @is_senior_citizen.setter
    def is_senior_citizen(self, value):
        self.__is_senior_citizen = bool(value)

    def get_tariff_schedule(self):
        """Returns the documented schedule dict for (classification, meter_size),
        or a Not Modeled descriptor if unverified.
        """
        class_map = DOCUMENTED_TARIFF_SCHEDULES.get(self.__classification, {})
        schedule = class_map.get(self.__meter_size)
        if schedule is None:
            return {
                "effective_date": "N/A",
                "0-10": None,
                "11-20": None,
                "21-30": None,
                "31-40": None,
                "41+": None,
                "modeled_status": "Not Modeled (no verified public COWD schedule)",
                "source": "COWD / LWUA (references/cowd_tariff_references.md)",
            }
        return deepcopy(schedule)

    def check_senior_discount(self, consumption_m3):
        """Evaluates RA 9994 Art. 12 Sec. 1 Senior Citizen 5% discount eligibility."""
        if not self.__is_senior_citizen:
            return {"eligible": False, "discount_rate": 0.0, "reason": "Not registered as Senior Citizen"}
        if self.__classification != "Residential":
            return {"eligible": False, "discount_rate": 0.0, "reason": "Residential accounts only"}
        if consumption_m3 > SENIOR_MAX_CONSUMPTION_M3:
            return {
                "eligible": False,
                "discount_rate": 0.0,
                "reason": f"Consumption ({consumption_m3} m³) exceeds {SENIOR_MAX_CONSUMPTION_M3} m³ cap",
            }
        return {
            "eligible": True,
            "discount_rate": SENIOR_DISCOUNT_RATE,
            "reason": "Qualified under RA 9994 (5% discount, <= 30 m³)",
        }

    def create_rate_snapshot(self):
        """Creates an immutable rate-snapshot dictionary (TC-18) for billing records."""
        schedule = self.get_tariff_schedule()
        return {
            "snapshot_timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "classification": self.__classification,
            "business_type": self.__business_type,
            "business_type_overrides_tariff": False,
            "meter_size": self.__meter_size,
            "effective_date": schedule["effective_date"],
            "minimum_charge_0_10": schedule["0-10"],
            "modeled_status": schedule["modeled_status"],
            "source": schedule["source"],
        }

    def to_dict(self):
        """Serializes the classification rule state to a dictionary."""
        return {
            "classification": self.__classification,
            "business_type": self.__business_type,
            "meter_size": self.__meter_size,
            "is_senior_citizen": self.__is_senior_citizen,
            "tariff_schedule": self.get_tariff_schedule(),
        }
