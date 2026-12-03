"""
payment.py
CS 112 PIT - M09: Payments & Billing History Model
Author: James Matthew G. Uba (M09)
Academic simulation only – not an official utility billing system.
"""

from datetime import datetime


class Payment:
    """Represents a bill payment ledger with private balance and transaction history."""

    def __init__(self, bill_id, account, period, rate, amount_due, history=None):
        self.__bill_id = str(bill_id)
        self.__account = str(account)
        self.__period = str(period)
        self.__rate = float(rate)
        self.__amount_due = float(amount_due)
        self.__balance = float(amount_due)
        self.__history = list(history) if history is not None else []

    # ------------------------------------------------------------------
    # Properties (Getters / Setters)
    # ------------------------------------------------------------------

    @property
    def bill_id(self):
        return self.__bill_id

    @property
    def account(self):
        return self.__account

    @property
    def account_id(self):
        return self.__account

    @property
    def period(self):
        return self.__period

    @property
    def rate(self):
        return self.__rate

    @property
    def amount_due(self):
        return self.__amount_due

    @property
    def balance(self):
        return self.__balance

    @property
    def history(self):
        return list(self.__history)

    @property
    def status(self):
        if self.__balance <= 0:
            return "Paid"
        return "Partial" if self.__history else "Unpaid"

    # ------------------------------------------------------------------
    # Core Payment Logic
    # ------------------------------------------------------------------

    def pay(self, cash):
        """Apply cash payment to the remaining balance.

        Returns:
            tuple[float, float]: (amount_applied, change)
        Raises:
            ValueError: If bill is already settled or cash <= 0.
        """
        cash = float(cash)
        if self.__balance <= 0:
            raise ValueError("Bill is already settled.")
        if cash <= 0:
            raise ValueError("Payment must be greater than 0.")

        applied = min(cash, self.__balance)
        change = cash - applied
        self.__balance -= applied

        self.__history.append((
            datetime.now().strftime("%Y-%m-%d %H:%M"),
            self.__bill_id,
            self.__account,
            self.__period,
            self.__rate,
            f"{applied:,.2f}",
            f"{change:,.2f}",
            f"{self.__balance:,.2f}",
            self.status,
        ))
        return applied, change

    # ------------------------------------------------------------------
    # Serialization
    # ------------------------------------------------------------------

    def to_dict(self):
        """Serialize Payment state for DataStore / JSON persistence."""
        return {
            "bill_id": self.__bill_id,
            "account": self.__account,
            "account_id": self.__account,
            "period": self.__period,
            "rate": self.__rate,
            "amount_due": self.__amount_due,
            "balance": self.__balance,
            "status": self.status,
            "history": [list(row) for row in self.__history],
        }

    @classmethod
    def from_dict(cls, data):
        """Reconstruct a Payment instance from a serialized dict."""
        obj = cls(
            bill_id=data["bill_id"],
            account=data.get("account") or data.get("account_id", ""),
            period=data.get("period", ""),
            rate=data.get("rate", 0.0),
            amount_due=data.get("amount_due", data.get("balance", 0.0)),
            history=[tuple(r) for r in data.get("history", [])],
        )
        if "balance" in data:
            obj._Payment__balance = float(data["balance"])
        return obj


if __name__ == "__main__":  # quick console test: 1000 -> pay 400 -> pay 700 (change 100)
    p = Payment("B001", "ACC-101", "2026-10", 12.5, 1000)
    print(p.pay(400), p.balance, p.status)
    print(p.pay(700), p.balance, p.status)
