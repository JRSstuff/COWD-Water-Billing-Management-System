"""
customer.py
CS 112 PIT - M06: Customer Model
Author: Joelay Mae A. Ubaub
Academic simulation only - not an official utility billing system.
"""


class Customer:
    """Represents a COWD water utility customer with private attributes."""

    VALID_CLASSIFICATIONS = (
        "Residential",
        "Commercial",
        "Government/Institutional",
        "Government",
    )

    def __init__(
        self,
        account_id: str,
        name: str,
        address: str,
        classification: str = "Residential",
        business_type: str = "N/A",
        active: bool = True,
    ):
        self.__account_id = ""
        self.__name = ""
        self.__address = ""
        self.__classification = "Residential"
        self.__business_type = "N/A"
        self.__active = True

        self.set_account_id(account_id)
        self.set_name(name)
        self.set_address(address)
        self.set_classification(classification)
        self.set_business_type(business_type)
        self.set_active(active)

    # --- Getters ---
    def get_account_id(self) -> str:
        return self.__account_id

    def get_name(self) -> str:
        return self.__name

    def get_address(self) -> str:
        return self.__address

    def get_classification(self) -> str:
        return self.__classification

    def get_business_type(self) -> str:
        return self.__business_type

    def is_active(self) -> bool:
        return self.__active

    # --- Setters ---
    def set_account_id(self, account_id: str) -> None:
        if not isinstance(account_id, str) or not account_id.strip():
            raise ValueError("Account ID must be a non-empty string.")
        self.__account_id = account_id.strip()

    def set_name(self, name: str) -> None:
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Customer name must be a non-empty string.")
        self.__name = name.strip()

    def set_address(self, address: str) -> None:
        if not isinstance(address, str) or not address.strip():
            raise ValueError("Address must be a non-empty string.")
        self.__address = address.strip()

    def set_classification(self, classification: str) -> None:
        if not isinstance(classification, str) or classification.strip() not in self.VALID_CLASSIFICATIONS:
            raise ValueError(
                f"Classification must be one of {self.VALID_CLASSIFICATIONS}."
            )
        self.__classification = classification.strip()

    def set_business_type(self, business_type: str) -> None:
        if not isinstance(business_type, str) or not business_type.strip():
            self.__business_type = "N/A"
        else:
            self.__business_type = business_type.strip()

    def set_active(self, active: bool) -> None:
        if not isinstance(active, bool):
            raise ValueError("Active status must be a boolean.")
        self.__active = active

    def to_dict(self) -> dict:
        return {
            "account_id": self.__account_id,
            "name": self.__name,
            "address": self.__address,
            "classification": self.__classification,
            "business_type": self.__business_type,
            "active": self.__active,
        }

    def __repr__(self) -> str:
        status = "Active" if self.__active else "Inactive"
        return (
            f"Customer(account_id={self.__account_id!r}, name={self.__name!r}, "
            f"classification={self.__classification!r}, status={status!r})"
        )
