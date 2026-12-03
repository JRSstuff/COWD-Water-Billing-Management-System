================================================================================
COWD Water Billing & Management System (Academic Simulation)
CS 112 PIT – Option B
================================================================================

DISCLAIMER:
Academic simulation only – not an official utility billing system.
All customer names, addresses, and account numbers in seed_data.py are fictional.

--------------------------------------------------------------------------------
1. ENVIRONMENT & REQUIREMENTS
--------------------------------------------------------------------------------
- Python Version : Python 3.14.6 (compatible with Python 3.10+ & Thonny IDE)
- GUI Framework  : Tkinter 8.6 (built-in Python Standard Library)
- Dependencies   : Python Standard Library only (no external pip packages)

--------------------------------------------------------------------------------
2. HOW TO RUN
--------------------------------------------------------------------------------
From the project root (`COWD/`):
    python source/main_launcher.py

Or open `source/main_launcher.py` in Thonny and click Run (F5).

To run the automated test suite:
    python tests/test_driver.py

--------------------------------------------------------------------------------
3. FOLDER GUIDE
--------------------------------------------------------------------------------
- source/           : Application source code
  - main_launcher.py: Single entry point, seed loader, and frame integrator (M01)
  - data_store.py   : Shared in-memory DataStore & JSON persistence
  - seed_data.py    : Fictional Cagayan de Oro seed accounts & billing records
  - models/         : OOP domain models (Customer, Meter, Tariff, Payment)
  - ui/             : Tkinter frames (app.py, base_frame.py, module frames)
  - utils/          : Input validation & CSV/TXT export utilities
- documentation/    : Project documentation & user manual (M12)
- presentation/     : Slide deck & presentation materials (M12)
- references/       : Reference materials & rate schedules
- tests/            : Automated test driver (`test_driver.py`)
- dist/             : Final submission ZIP package
- logs/             : Agent execution logs

--------------------------------------------------------------------------------
4. CONTRIBUTION SUMMARY (M01–M12)
--------------------------------------------------------------------------------
- M01 (Danlord Farell A. Soriano): App Launcher (`main_launcher.py`), Seed Loader,
                                   README.txt, `build_zip.py`, & Final ZIP Packager
- M02: Customer Model & Registry (`customer.py`, `customer_frame.py`)
- M03: App Shell, Base Frame, Tariff Engine (`app.py`, `base_frame.py`, `tariff.py`)
- M04: Billing Helpers & Billing Frame (`billing_helpers.py`, `billing_frame.py`)
- M05: Dashboard & Analytics
- M06: Seed Data, DataStore & Export Utilities (`seed_data.py`, `exporter.py`)
- M07: Reports & Statement of Account
- M08: Meter & Reading Validation (`meter.py`, `input_validation.py`, `meter_reading_frame.py`)
- M09: Payments & Billing History (`payment.py`, `payment_history_frame.py`)
- M10: Dashboard/Reports & Innovation 1 (`reports_innovation.py`, `dashboard_reports_frame.py`)
- M11: QA & Integration Test Suite (`tests/test_driver.py`)
- M12: Documentation, Presentation & Help/About (`documentation/`, `presentation/`, `help_about.py`)
