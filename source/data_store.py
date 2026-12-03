"""
data_store.py
CS 112 PIT - M03: Shared In-Memory DataStore & Optional JSON Persistence
Author: Agent M03
Academic simulation only – not an official utility billing system.
"""

import json
import os
import sys
from datetime import datetime


def _default_data_file() -> str:
    """Return the default JSON persistence path for frozen (.exe) or source runs."""
    if getattr(sys, "frozen", False):
        return os.path.join(os.path.dirname(sys.executable), "cowd_data.json")
    return os.path.join("source", "cowd_data.json")


class DataStore:
    """Centralized in-memory state store for the COWD Billing & Management System.

    Holds shared collections (`customers`, `meters`, `tariffs`, `bills`,
    `payments`, `audit_log`) with uniform CRUD & lookup helpers and optional
    JSON persistence. Works with both OOP model instances (supporting
    `to_dict()`, properties, or `get_*` methods) and plain dictionaries.
    """

    DEFAULT_DATA_FILE = _default_data_file()

    def __init__(self, data_file=None, auto_seed=True):
        self.data_file = data_file or self.DEFAULT_DATA_FILE
        self.customers = []
        self.meters = []
        self.tariffs = []
        self.bills = []
        self.payments = []
        self.audit_log = []

        if auto_seed:
            self.seed_default_data()

    # ------------------------------------------------------------------
    # Internal Helpers (uniform across model objects and dicts)
    # ------------------------------------------------------------------

    @staticmethod
    def _get_field(item, field_name):
        """Extracts a field value from a dict or an OOP model instance."""
        if isinstance(item, dict):
            return item.get(field_name)
        if hasattr(item, field_name):
            attr = getattr(item, field_name)
            return attr() if callable(attr) else attr
        getter_name = f"get_{field_name}"
        if hasattr(item, getter_name):
            return getattr(item, getter_name)()
        return None

    @staticmethod
    def _serialize_item(item):
        """Converts an OOP model instance or dict into a JSON-serializable dict."""
        if isinstance(item, dict):
            return dict(item)
        if hasattr(item, "to_dict") and callable(item.to_dict):
            return item.to_dict()
        return dict(vars(item))

    def _get_collection(self, name):
        if not hasattr(self, name):
            raise ValueError(f"Unknown collection: {name}")
        return getattr(self, name)

    def _find_index(self, collection_name, id_field, target_id):
        items = self._get_collection(collection_name)
        for idx, item in enumerate(items):
            if self._get_field(item, id_field) == target_id:
                return idx
        return -1

    # ------------------------------------------------------------------
    # Generic CRUD & Lookup Helpers
    # ------------------------------------------------------------------

    def find_by_id(self, collection_name, id_field, target_id):
        """Returns the first item matching `target_id`, or None."""
        idx = self._find_index(collection_name, id_field, target_id)
        if idx == -1:
            return None
        return self._get_collection(collection_name)[idx]

    def find_all_by(self, collection_name, field_name, value):
        """Returns all items in `collection_name` where `field_name == value`."""
        items = self._get_collection(collection_name)
        return [item for item in items if self._get_field(item, field_name) == value]

    def add_item(self, collection_name, item, id_field=None):
        """Appends `item` to `collection_name`. Raises ValueError on duplicate ID."""
        items = self._get_collection(collection_name)
        if id_field is not None:
            item_id = self._get_field(item, id_field)
            if item_id is not None and self._find_index(collection_name, id_field, item_id) != -1:
                raise ValueError(f"Duplicate {id_field}: {item_id}")
        items.append(item)
        return item

    def update_item(self, collection_name, id_field, target_id, updated_item):
        """Replaces the item matching `target_id` with `updated_item`. Returns bool."""
        idx = self._find_index(collection_name, id_field, target_id)
        if idx == -1:
            return False
        self._get_collection(collection_name)[idx] = updated_item
        return True

    def delete_item(self, collection_name, id_field, target_id):
        """Removes the item matching `target_id`. Returns bool."""
        idx = self._find_index(collection_name, id_field, target_id)
        if idx == -1:
            return False
        self._get_collection(collection_name).pop(idx)
        return True

    # ------------------------------------------------------------------
    # Domain-Specific Helpers
    # ------------------------------------------------------------------

    def add_customer(self, customer):
        return self.add_item("customers", customer, id_field="account_id")

    def get_customer(self, account_id):
        return self.find_by_id("customers", "account_id", account_id)

    def update_customer(self, account_id, updated_customer):
        return self.update_item("customers", "account_id", account_id, updated_customer)

    def delete_customer(self, account_id):
        return self.delete_item("customers", "account_id", account_id)

    def add_meter(self, meter):
        return self.add_item("meters", meter, id_field="meter_id")

    def get_meter(self, meter_id):
        return self.find_by_id("meters", "meter_id", meter_id)

    def get_meters_by_account(self, account_id):
        return self.find_all_by("meters", "account_id", account_id)

    def update_meter(self, meter_id, updated_meter):
        return self.update_item("meters", "meter_id", meter_id, updated_meter)

    def delete_meter(self, meter_id):
        return self.delete_item("meters", "meter_id", meter_id)

    def add_tariff(self, tariff):
        return self.add_item("tariffs", tariff)

    def get_tariff(self, classification, meter_size=None):
        for tariff in self.tariffs:
            if self._get_field(tariff, "classification") == classification:
                if meter_size is None or self._get_field(tariff, "meter_size") == meter_size:
                    return tariff
        return None

    def add_bill(self, bill):
        return self.add_item("bills", bill, id_field="bill_id")

    def get_bill(self, bill_id):
        return self.find_by_id("bills", "bill_id", bill_id)

    def get_bills_by_account(self, account_id):
        return self.find_all_by("bills", "account_id", account_id)

    def update_bill(self, bill_id, updated_bill):
        return self.update_item("bills", "bill_id", bill_id, updated_bill)

    def delete_bill(self, bill_id):
        return self.delete_item("bills", "bill_id", bill_id)

    def add_payment(self, payment):
        return self.add_item("payments", payment)

    def get_payments_by_bill(self, bill_id):
        return self.find_all_by("payments", "bill_id", bill_id)

    def log_event(self, action, details=""):
        """Appends a timestamped entry to `audit_log`."""
        self.audit_log.append({
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "action": action,
            "details": details,
        })

    # ------------------------------------------------------------------
    # JSON Persistence & Seed Data
    # ------------------------------------------------------------------

    def to_dict(self):
        """Returns a JSON-serializable snapshot of all collections."""
        return {
            "customers": [self._serialize_item(c) for c in self.customers],
            "meters": [self._serialize_item(m) for m in self.meters],
            "tariffs": [self._serialize_item(t) for t in self.tariffs],
            "bills": [self._serialize_item(b) for b in self.bills],
            "payments": [self._serialize_item(p) for p in self.payments],
            "audit_log": list(self.audit_log),
        }

    def save_to_json(self, filepath=None):
        """Persists the current store state to a JSON file."""
        target = filepath or self.data_file
        parent = os.path.dirname(target)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(target, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2)
        return target

    def load_from_json(self, filepath=None):
        """Loads store collections from a JSON file if it exists. Returns bool."""
        target = filepath or self.data_file
        if not os.path.exists(target):
            return False
        with open(target, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.customers = data.get("customers", [])
        self.meters = data.get("meters", [])
        self.tariffs = data.get("tariffs", [])
        self.bills = data.get("bills", [])
        self.payments = data.get("payments", [])
        self.audit_log = data.get("audit_log", [])
        return True

    def seed_default_data(self):
        """Populates minimal baseline records if the store is empty."""
        if not self.customers:
            self.customers = [
                {
                    "account_id": "ACC-101",
                    "name": "Juan Dela Cruz",
                    "address": "123 Rizal St.",
                    "barangay": "Carmen",
                    "contact": "0917-000-0101",
                    "classification": "Residential",
                    "status": "Active",
                }
            ]
        if not self.meters:
            self.meters = [
                {
                    "meter_id": "MTR-101",
                    "account_id": "ACC-101",
                    "utility_type": "water",
                    "meter_size": "1/2 inch",
                    "multiplier": 1.0,
                    "prev_reading": 100.0,
                    "curr_reading": 115.0,
                }
            ]
        if not self.bills:
            self.bills = [
                {
                    "bill_id": "B001",
                    "account_id": "ACC-101",
                    "meter_id": "MTR-101",
                    "period": "2026-11",
                    "consumption": 15.0,
                    "water_charge": 225.0,
                    "env_fee": 25.0,
                    "vat": 30.0,
                    "total_due": 280.0,
                    "due_date": "2026-12-15",
                    "status": "Unpaid",
                }
            ]
        if not self.audit_log:
            self.log_event("SYSTEM_INIT", "DataStore initialized with default seed records.")
