# AGENT_SYNC.md — CS 112 PIT (Option B: COWD Water Billing & Management System)

## 1. Environment & Runtime
- **Python Version:** `Python 3.14.6`
- **Tkinter Availability:** Confirmed (`Tkinter 8.6` built-in)
- **Constraints:** Python Standard Library only (no external pip packages), Thonny-compatible, OOP with private `__` attributes, getters/setters, and `to_dict()` serialization.

---

## 2. Locked 5-Class OOP Contract & `data_store.py` Schema

All model classes live in `source/models/` and MUST use private `__` attributes, `@property` getters / setters (or explicit `get_*`/`set_*` where appropriate), and a `to_dict()` method.

1. **`Customer` (`source/models/customer.py`)**
   - Private attributes: `__account_id`, `__name`, `__address`, `__barangay`, `__contact`, `__classification` (`"Residential"` | `"Commercial"` | `"Government"`), `__status` (`"Active"` | `"Disconnected"` | `"Pending"`)
   - Methods: getters/setters, `to_dict() -> dict`

2. **`Meter` (`source/models/meter.py`)** *(M08 — normalized & locked)*
   - Private attributes: `__meter_id`, `__account_id`, `__utility_type`, `__meter_size`, `__multiplier`, `__prev_reading`, `__curr_reading`, `__reading_history`
   - Methods: getters/setters, `record_reading(...)`, `get_consumption()`, `to_dict() -> dict`

3. **`Tariff` (`source/models/tariff.py`)**
   - Private attributes: `__classification`, `__meter_size`, `__minimum_charge`, `__tier_rates` (or bracket schedule), `__environmental_fee`, `__vat_rate`
   - Methods: getters/setters, `compute_charge(consumption_m3) -> dict`, `to_dict() -> dict`

4. **`Billing` (`source/models/billing.py`)**
   - Private attributes: `__bill_id`, `__account_id`, `__meter_id`, `__period`, `__consumption`, `__water_charge`, `__env_fee`, `__vat`, `__total_due`, `__due_date`, `__status` (`"Unpaid"` | `"Partial"` | `"Paid"`)
   - Methods: getters/setters, `to_dict() -> dict`

5. **`Payment` (`source/models/payment.py`)** *(M09)*
   - Private attributes: `__bill_id`, `__account`, `__period`, `__rate`, `__balance`, `__history`
   - Properties/Methods: `balance`, `status`, `pay(cash) -> (applied, change)`, `to_dict() -> dict`

6. **`data_store.py` (`source/utils/data_store.py`)**
   - Shared in-memory + JSON persistence state schema:
     ```python
     {
         "customers": [],   # list[Customer]
         "meters": [],      # list[Meter]
         "tariffs": [],     # list[Tariff]
         "bills": [],       # list[Billing]
         "payments": [],    # list[Payment]
         "audit_log": []    # list[dict]
     }
     ```
   - Provides `load_data()`, `save_data()`, `seed_default_data()`.

---

## 3. Seed Data Compatibility Note
- Seed data in `data_store.py` MUST include **`ACC-101` / `MTR-101` / `B001`** (required by M08/M09 test cases **TC-08–11** and **TC-15–17**) alongside **`COWD-0001` through `COWD-0010`**.

---

## 4. Exact File Ownership Table (M01–M12)
*Rule: No two agents edit the same `.py` file.*

| Member | Role / Module | Files Owned |
|--------|---------------|-------------|
| **M01** | Lead Integrator & Main App Shell | `source/main.py`, `source/ui/main_window.py` |
| **M02** | Customer Model & Registry | `source/models/customer.py`, `source/ui/customer_frame.py` |
| **M03** | Tariff & Rate Engine | `source/models/tariff.py`, `source/ui/tariff_frame.py` |
| **M04** | Billing Engine & Invoice Generator | `source/models/billing.py`, `source/ui/billing_frame.py` |
| **M05** | Dashboard & Analytics | `source/ui/dashboard_frame.py` |
| **M06** | Shared Data Store & Persistence | `source/utils/data_store.py`, `source/utils/export_utils.py` |
| **M07** | Reports & Statement of Account | `source/ui/reports_frame.py` |
| **M08** | Meter & Reading Validation *(Done)* | `source/models/meter.py`, `source/utils/input_validation.py`, `source/ui/meter_reading_frame.py` |
| **M09** | Payments & Billing History | `source/models/payment.py`, `source/ui/payment_history_frame.py` |
| **M10** | Search, Filter & Audit Log | `source/ui/search_audit_frame.py` |
| **M11** | QA & Integration Test Suite | `tests/test_suite.py` |
| **M12** | Documentation & Presentation | `documentation/*`, `presentation/*` |

---

## 5. Live Status Board

| ID | Member / Module | Files Owned | Test Cases | Status |
|----|-----------------|-------------|------------|--------|
| **M01** | Main App Shell | `main_launcher.py`, `README.txt`, `build_zip.py` | TC-01–03 | **READY FOR SUBMISSION** |
| **M02** | Customer Registry | `customer.py`, `customer_frame.py` | TC-04–05 | Ready (Wave 1) |
| **M03** | Tariff Engine | `tariff.py`, `tariff_frame.py` | TC-06–07 | **DONE** (App Shell: `base_frame.py`, `app.py`, `data_store.py`) |
| **M04** | Billing Engine | `billing.py`, `billing_frame.py` | TC-12–14 | **DONE** |
| **M05** | Dashboard | `dashboard_frame.py` | TC-18 | **DONE** |
| **M06** | Data Store | `data_store.py`, `export_utils.py` | TC-19–20 | **DONE** |
| **M07** | Reports & SOA | `reports_frame.py` | TC-21 | **DONE** |
| **M08** | Meter & Validation | `meter.py`, `input_validation.py`, `meter_reading_frame.py` | TC-08–11 | **DONE** |
| **M09** | Payments & History | `payment.py`, `payment_history_frame.py` | TC-15–17 | **DONE** |
| **M10** | Search & Audit | `search_audit_frame.py` | TC-22 | **DONE** (M10 Dashboard/Reports/Innovation 1: `reports_innovation.py`, `dashboard_reports_frame.py`) |
| **M11** | QA Test Suite | `source/utils/exporter.py`, `tests/test_driver.py`, `tests/master_test_matrix.md` | TC-01–TC-20 | **DONE** |
| **M12** | Docs & Presentation | `documentation/`, `presentation/` | N/A | **DONE** (No-AI-Slop audit complete: `logs/AgentB_NoAISlop.txt`) |

---

## 6. M03 App Shell Integration Guide (for M04–M10)
- Subclass `BaseModuleFrame` (`source/ui/base_frame.py`), build widgets inside `self.content`, and override `refresh(self)` to reload from `self.store`.
- Mount into `COWDApp` (`source/ui/app.py`) via `app.register_module("<Nav Name>", YourFrame(app.container, store=app.store))`.
- Valid `<Nav Name>` keys: `"Dashboard"`, `"Customers"`, `"Classification"`, `"Tariffs"`, `"Meters & Readings"`, `"Billing"`, `"Payments & History"`, `"Reports"`, `"Help/About"`.


---

## 7. QA-Screenshot Verification
- **Agent QA-Screenshot**: **DONE** — Created `tests/gui_screenshot_tester.py`, captured 11/11 non-blank screenshots in `documentation/screenshots/`, generated `tests/TEST_AND_SCREENSHOT_REPORT.md`, embedded screenshots in `documentation/System_Documentation.md`, and saved run log to `logs/AgentA_GUI_Screenshot_Tester.txt`.

---

## 8. Standalone Windows `.exe` Build
- **Agent Build-EXE**: **DONE** — Added frozen-app path handling (`sys.frozen` / `sys._MEIPASS` / `os.path.dirname(sys.executable)`) in `source/main_launcher.py`, `source/data_store.py`, and `source/utils/exporter.py`; compiled `dist/exe_test/COWD_Billing_System.exe` with PyInstaller 6.22.1 (`--onefile --windowed`); smoke-tested launch; created `dist/exe_test/HOW_TO_TEST.txt`; and logged details in `logs/Agent_EXE_Build.txt`.

---

## 9. GitHub Documentation & Release Prep
- **Agent GitHub-Docs**: **DONE** — Created `README.md` (with Shields.io badges, Quick Start for `.exe` & Python source, PIT Requirements Matrix, native Mermaid UML & Flowchart diagrams, all 11 verified screenshots, Innovations 1 & 2, collapsible TC-01–TC-20 & manual-vs-system tables, and M01–M12 contributions), `.gitignore`, `GITHUB_RELEASE_GUIDE.txt`, and `logs/Agent_GitHub_README.txt`.
