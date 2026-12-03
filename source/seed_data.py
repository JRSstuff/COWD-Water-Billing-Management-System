"""
seed_data.py
CS 112 PIT - M06: Fictional Seed Data for COWD Simulation
Author: Joelay Mae A. Ubaub
Academic simulation only - all names, addresses, and accounts are fictional.
"""

from source.models.customer import Customer


def get_seed_customers() -> list[Customer]:
    """Return 11 fictional Cagayan de Oro customers (ACC-101 + COWD-0001..0010)."""
    return [
        Customer(
            account_id="ACC-101",
            name="Juan Dela Cruz",
            address="123 Corrales Ave, Brgy. 24, Cagayan de Oro City",
            classification="Residential",
            business_type="N/A",
            active=True,
        ),
        Customer(
            account_id="COWD-0001",
            name="Maria Clara Santos",
            address="45 Velez St, Brgy. 11, Cagayan de Oro City",
            classification="Residential",
            business_type="N/A",
            active=True,
        ),
        Customer(
            account_id="COWD-0002",
            name="Roberto Villanueva",
            address="88 Carmen Market Rd, Brgy. Carmen, Cagayan de Oro City",
            classification="Commercial",
            business_type="Retail Store",
            active=True,
        ),
        Customer(
            account_id="COWD-0003",
            name="Elena Mendoza",
            address="19 Masterson Ave, Upper Carmen, Cagayan de Oro City",
            classification="Residential",
            business_type="N/A",
            active=True,
        ),
        Customer(
            account_id="COWD-0004",
            name="Kagay-an Grill & Resto",
            address="210 Divisoria Plaza, Brgy. 1, Cagayan de Oro City",
            classification="Commercial",
            business_type="Restaurant",
            active=True,
        ),
        Customer(
            account_id="COWD-0005",
            name="Brgy. Lapasan Health Center",
            address="Lapasan National Hwy, Brgy. Lapasan, Cagayan de Oro City",
            classification="Government/Institutional",
            business_type="N/A",
            active=True,
        ),
        Customer(
            account_id="COWD-0006",
            name=" Danilo Macapagal",
            address="72 Hayes St, Brgy. 40, Cagayan de Oro City",
            classification="Residential",
            business_type="N/A",
            active=True,
        ),
        Customer(
            account_id="COWD-0007",
            name="Oro Aqua Carwash",
            address="305 Kauswagan Hwy, Brgy. Kauswagan, Cagayan de Oro City",
            classification="Commercial",
            business_type="Carwash",
            active=True,
        ),
        Customer(
            account_id="COWD-0008",
            name="CDO City Central School",
            address="Velez-Gomez St, Brgy. 15, Cagayan de Oro City",
            classification="Government/Institutional",
            business_type="N/A",
            active=True,
        ),
        Customer(
            account_id="COWD-0009",
            name="Teresita Bautista",
            address="14 Macasandig Hills, Brgy. Macasandig, Cagayan de Oro City",
            classification="Residential",
            business_type="N/A",
            active=True,
        ),
        Customer(
            account_id="COWD-0010",
            name="Pabayo Artisan Bakery",
            address="56 Pabayo St, Brgy. 13, Cagayan de Oro City",
            classification="Commercial",
            business_type="Bakery",
            active=True,
        ),
    ]


def get_seed_meters() -> list[dict]:
    """Return sample meter records compatible with M08 Meter specs."""
    return [
        {
            "meter_id": "MTR-101",
            "account_id": "ACC-101",
            "utility_type": "water",
            "size_or_phase": "1/2 inch",
            "multiplier": 1.0,
            "previous_reading": 120.0,
            "current_reading": 135.0,
        },
        {
            "meter_id": "MTR-0001",
            "account_id": "COWD-0001",
            "utility_type": "water",
            "size_or_phase": "1/2 inch",
            "multiplier": 1.0,
            "previous_reading": 45.0,
            "current_reading": 58.0,
        },
        {
            "meter_id": "MTR-0002",
            "account_id": "COWD-0002",
            "utility_type": "water",
            "size_or_phase": "3/4 inch",
            "multiplier": 1.0,
            "previous_reading": 210.0,
            "current_reading": 248.0,
        },
        {
            "meter_id": "MTR-0005",
            "account_id": "COWD-0005",
            "utility_type": "water",
            "size_or_phase": "1 inch",
            "multiplier": 1.0,
            "previous_reading": 500.0,
            "current_reading": 540.0,
        },
    ]


def get_seed_bills() -> list[dict]:
    """Return sample bills including B001 (PHP 1,000.00) for M09 compatibility."""
    return [
        {
            "bill_id": "B001",
            "account_id": "ACC-101",
            "meter_id": "MTR-101",
            "period": "2026-11",
            "consumption": 15.0,
            "total_due": 1000.00,
            "due_date": "2026-12-15",
            "status": "Unpaid",
        },
        {
            "bill_id": "B002",
            "account_id": "COWD-0001",
            "meter_id": "MTR-0001",
            "period": "2026-11",
            "consumption": 13.0,
            "total_due": 310.50,
            "due_date": "2026-12-15",
            "status": "Paid",
        },
        {
            "bill_id": "B003",
            "account_id": "COWD-0002",
            "meter_id": "MTR-0002",
            "period": "2026-11",
            "consumption": 38.0,
            "total_due": 1450.00,
            "due_date": "2026-12-15",
            "status": "Unpaid",
        },
    ]


def get_seed_payments() -> list[dict]:
    """Return sample payment records."""
    return [
        {
            "payment_id": "PAY-001",
            "bill_id": "B002",
            "account_id": "COWD-0001",
            "amount_paid": 310.50,
            "date": "2026-11-28",
        }
    ]


def get_seed_data() -> dict:
    """Return complete seed data bundle."""
    customers = get_seed_customers()
    bills = get_seed_bills()
    return {
        "customers": customers,
        "meters": get_seed_meters(),
        "bills": bills,
        "payments": get_seed_payments(),
        "billed_accounts": {b["account_id"] for b in bills},
    }
