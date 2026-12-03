# COWD Water Billing & Management System

**CS 112 Final Term Performance Innovative Task (PIT)** — University of Science and Technology of Southern Philippines (USTP), Cagayan de Oro, BSCS  
**Submitted to:** Mr. Kenneth C. Ampolitod | **Date:** December 2026

![Python 3.x](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)
![GUI: Tkinter](https://img.shields.io/badge/GUI-Tkinter%20(Standard%20Library)-4B8BBE)
![OOP: Encapsulation](https://img.shields.io/badge/OOP-Encapsulation%20(%5F%5Fprivate)-2EA44F)
![Tests: 20/20 Passing](https://img.shields.io/badge/Tests-20%2F20%20Passing-brightgreen)

> [!IMPORTANT]
> Academic simulation only – not an official utility billing system.

---

## Quick Start — How to Download, Run & Test

### Option A: Windows `.exe` (Recommended for Group Members / Testers — No Python Needed)

1. Download **`COWD_Billing_System.exe`** from [GitHub Releases (`releases/latest`)](releases/latest) or directly from [`dist/exe_test/COWD_Billing_System.exe`](dist/exe_test/COWD_Billing_System.exe).
2. Double-click `COWD_Billing_System.exe` (no console window, no installation required).
3. Follow the 9-step verification checklist in [`dist/exe_test/HOW_TO_TEST.txt`](dist/exe_test/HOW_TO_TEST.txt).

### Option B: Run from Python Source (Thonny / Terminal — For Defense & Code Edits)

Requires **Python 3.x** with built-in `tkinter` (zero third-party runtime dependencies).

```bash
git clone https://github.com/<your-username>/<your-repo>.git
cd COWD
python source/main_launcher.py
```

To run in **Thonny**: open `source/main_launcher.py` and press **F5** (Run).

---

## Tech Stack, Language & CS 112 PIT Requirements Matrix

**Why Python 3 + Tkinter?**  
Per CS 112 PIT Guide Sec. 7, the system uses **Python 3** and the built-in **Tkinter** GUI library so it runs out of the box in Thonny and standard Python installations with zero `pip` dependencies. All tariff and billing math lives in `source/models/tariff.py` and `source/models/billing.py`, cleanly separated from Tkinter event handlers in `source/ui/`.

### PIT Requirement-to-Implementation Matrix

| PIT Section | Requirement | Implementation in Repository |
| :--- | :--- | :--- |
| **Sec. 4** | COWD Tariff Research & 3+ Classifications | [`references/cowd_tariff_references.md`](references/cowd_tariff_references.md), `source/ui/classification_frame.py` (`Residential`, `Commercial`, `Government/Institutional`) |
| **Sec. 5** | Manual vs. System 0.00 PHP Match | [`documentation/manual_computations.md`](documentation/manual_computations.md), `source/models/tariff.py` (`compute_charge()`) |
| **Sec. 6 & 13** | All 10 Mandatory Modules | `source/ui/` (`dashboard_reports_frame.py`, `customer_frame.py`, `classification_frame.py`, `tariff_frame.py`, `meter_reading_frame.py`, `billing_frame.py`, `payment_history_frame.py`, `help_about.py`) |
| **Sec. 7** | 5 OOP Classes with `__private` Encapsulation, Loops, Conditionals, `try/except` | `source/models/` (`Customer`, `Meter`, `Tariff`, `Billing`, `Payment`), `source/utils/input_validation.py` |
| **Sec. 8** | 2 Innovations | **Innovation 1:** `source/ui/reports_innovation.py` (High-Consumption Alert & Tips); **Innovation 2:** `source/utils/exporter.py` (CSV & TXT Exporter) |
| **Sec. 9 & 15** | 20 Test Cases (TC-01 to TC-20) | [`tests/test_driver.py`](tests/test_driver.py), [`tests/gui_screenshot_tester.py`](tests/gui_screenshot_tester.py), [`tests/TEST_AND_SCREENSHOT_REPORT.md`](tests/TEST_AND_SCREENSHOT_REPORT.md) |

---

## System Architecture

### UML Class Diagram (5-Class OOP Contract)

```mermaid
classDiagram
    class Customer {
        -__account_id: str
        -__name: str
        -__address: str
        -__classification: str
        -__business_type: str
        -__active: bool
        +get_account_id() str
        +get_classification() str
        +is_active() bool
        +to_dict() dict
    }

    class Meter {
        -__meter_id: str
        -__account_id: str
        -__utility_type: str
        -__size_or_phase: str
        -__multiplier: float
        -__previous_reading: float
        -__current_reading: float
        +record_reading(curr) float
        +get_consumption() float
        +to_dict() dict
    }

    class Tariff {
        -__tariff_id: str
        -__classification: str
        -__meter_size: str
        -__minimum_charge: float
        -__tier_rates: list~dict~
        -__environmental_fee: float
        -__vat_rate: float
        +compute_charge(consumption_m3) dict
        +to_dict() dict
    }

    class Billing {
        -__bill_id: str
        -__account_id: str
        -__meter_id: str
        -__period: str
        -__consumption: float
        -__water_charge: float
        -__env_fee: float
        -__vat: float
        -__total_due: float
        -__status: str
        +to_dict() dict
    }

    class Payment {
        -__bill_id: str
        -__account: str
        -__period: str
        -__balance: float
        -__history: list~dict~
        +pay(cash) tuple
        +to_dict() dict
    }

    Customer "1" --> "1..*" Meter : owns
    Meter "1" --> "0..*" Billing : metered_for
    Tariff "1" --> "0..*" Billing : rates_applied
    Billing "1" --> "0..*" Payment : settled_by
```

### Billing & Payment Flow

```mermaid
flowchart TD
    Start(["Start COWD System"]) --> Load["Load DataStore (JSON / Seed Data)"]
    Load --> Menu{"Select Module"}

    Menu -->|Customer| Cust["Register / Update Customer"]
    Cust --> Save["Save to DataStore"]

    Menu -->|Meter| Meter["Record Meter Reading (curr >= prev)"]
    Meter --> Cons["Compute Consumption (m³)"]
    Cons --> Save

    Menu -->|Tariff| Tariff["Add / Update Tariff Schedule"]
    Tariff --> ValTariff{"Valid Brackets?"}
    ValTariff -->|No| ErrTariff["Raise ValueError & Reject"]
    ErrTariff --> Tariff
    ValTariff -->|Yes| Save

    Menu -->|Billing| Bill["Select Customer, Meter & Tariff"]
    Bill --> Calc["Tariff.compute_charge(consumption_m3)"]
    Calc --> GenBill["Create Billing Record (Status: Unpaid)"]
    GenBill --> Save

    Menu -->|Payment| Pay["Enter Cash Payment for Bill"]
    Pay --> ApplyPay["Payment.pay(cash) -> (applied, change)"]
    ApplyPay --> UpdateStat{"Balance == 0?"}
    UpdateStat -->|Yes| Paid["Status = Paid"]
    UpdateStat -->|No| Partial["Status = Partial"]
    Paid --> Save
    Partial --> Save
```

---

## Module-by-Module Walkthrough & Real Screenshots

### 1. Launcher & Dashboard (`01_launcher_dashboard.png`)
![Launcher and Dashboard](documentation/screenshots/01_launcher_dashboard.png)
- **What the screen shows:** The main `COWDApp` window with the academic disclaimer banner, left navigation sidebar, 4 KPI summary cards (active accounts, meters, bills, total revenue), and the **Innovation 1** High-Consumption Alert & Water Conservation Tips panel.
- **Buttons & validations tested:** `TC-01` (clean launch) and `TC-18` (KPI and alert rendering).
- **PIT rubric alignment:** Demonstrates centralized state loading from `data_store.py` and Innovation 1 integration.

### 2. Customers Registry (`02_customers_list_and_add.png`)
![Customers List and Add](documentation/screenshots/02_customers_list_and_add.png)
- **What the screen shows:** Seeded customer table (`ACC-101`, `COWD-0001` to `COWD-0010`) with Account ID, Name, Address, Classification, Business Type, and Active status, plus the Add/Edit/Deactivate form.
- **Buttons & validations tested:** `TC-04` (add `COWD-9999`), `TC-05` (edit), `TC-13` (blocks duplicate Account ID with `Duplicate Account ID` error popup), and `TC-20` (deactivate/reactivate rules).
- **PIT rubric alignment:** Enforces unique primary keys and `Customer` class `__private` encapsulation.

### 3. Classification Rules (`03_classification_rules.png`)
![Classification Rules](documentation/screenshots/03_classification_rules.png)
- **What the screen shows:** COWD consumer classification matrix (`Residential`, `Commercial`, `Government/Institutional`) and the separate `Business Type` metadata field rule (`"N/A"` for non-business accounts).
- **Buttons & validations tested:** `TC-02` (displays 3+ COWD classifications and enforces that `Business Type` does not auto-override official classification).
- **PIT rubric alignment:** Maps directly to Sec. 4 COWD/LWUA classification research.

### 4. Tariff Management (`04_tariff_management.png`)
![Tariff Management](documentation/screenshots/04_tariff_management.png)
- **What the screen shows:** Progressive consumption brackets (`0–10 m³` minimum charge, `11–20`, `21–30`, `31–40`, `41+ m³`), environmental fee, and VAT rate per classification and meter size.
- **Buttons & validations tested:** `TC-03`, `TC-06`, `TC-07`, `TC-12` (`update_tariff()` rejects empty Tariff IDs, negative rates, or overlapping brackets via `ValueError`).
- **PIT rubric alignment:** Implements progressive block tariff math in `Tariff.compute_charge()`.

### 5. Meter Specs & Valid Reading (`05_meter_specs_and_valid_reading.png`)
![Meter Specs and Valid Reading](documentation/screenshots/05_meter_specs_and_valid_reading.png)
- **What the screen shows:** Meter selection (`MTR-101` linked to `ACC-101`), meter size/multiplier, previous reading (`100 m³`), current reading (`145 m³`), and computed consumption (`45.00 m³`).
- **Buttons & validations tested:** `TC-08` valid reading computation (`_validate_and_compute()`).
- **PIT rubric alignment:** Demonstrates `Meter.record_reading()` and `get_consumption()` encapsulation.

### 6. Meter Invalid Reading Cases (`06_meter_invalid_reading_cases.png`)
![Meter Invalid Reading Cases](documentation/screenshots/06_meter_invalid_reading_cases.png)
- **What the screen shows:** Error popup triggered by `input_validation.py` when an invalid meter reading is submitted.
- **Buttons & validations tested:** `TC-08` (blank `""`), `TC-09` (non-numeric `"abc"`), `TC-10` (negative `"-25"`), and `TC-11` (reversed `curr 150 < prev 200`), all caught cleanly via `try/except`.
- **PIT rubric alignment:** Satisfies Sec. 7 defensive input validation and exception handling.

### 7. Billing Compute & Save (`07_billing_compute_and_save.png`)
![Billing Compute and Save](documentation/screenshots/07_billing_compute_and_save.png)
- **What the screen shows:** Itemized bracket breakdown for `ACC-101` (`45 m³` Residential: ₱210.00 min + ₱225.00 + ₱255.00 + ₱290.00 + ₱165.00 + ₱15.00 env fee = **₱1,160.00**) and saved bill confirmation (`B001`).
- **Buttons & validations tested:** `TC-12` (`on_compute()`) and `TC-14` (`on_save_bill()`).
- **PIT rubric alignment:** Matches manual computation to `0.00 PHP` (Sec. 5).

### 8. Payments — Partial & Full (`08_payments_partial_and_full.png`)
![Payments Partial and Full](documentation/screenshots/08_payments_partial_and_full.png)
- **What the screen shows:** Bill selection (`B001`), cash tendered input, remaining balance, and automatic status transition (`Unpaid` → `Partial` → `Paid`) with change calculation.
- **Buttons & validations tested:** `TC-15` (partial payment), `TC-16` (full payment), and `TC-17` (excess cash change calculation via `Payment.pay(cash)`).
- **PIT rubric alignment:** Verifies accurate balance tracking and transaction history logging.

### 9. Billing History Filter (`09_billing_history_filter.png`)
![Billing History Filter](documentation/screenshots/09_billing_history_filter.png)
- **What the screen shows:** Searchable/filterable billing history table by Account ID and Billing Period, preserving the immutable rate snapshot at the time of billing.
- **Buttons & validations tested:** `TC-19` (account and period filtering).
- **PIT rubric alignment:** Ensures historical bills remain unaffected by later tariff edits.

### 10. Reports & CSV Export (`10_reports_and_csv_export.png`)
![Reports and CSV Export](documentation/screenshots/10_reports_and_csv_export.png)
- **What the screen shows:** Classification revenue totals, consumption summaries, and **Innovation 2** export buttons for `.csv` and `.txt` files.
- **Buttons & validations tested:** `TC-20` (classification summary and file export).
- **PIT rubric alignment:** Demonstrates file I/O persistence and Innovation 2 reporting.

### 11. Help / About Modal (`11_help_about_modal.png`)
![Help About Modal](documentation/screenshots/11_help_about_modal.png)
- **What the screen shows:** Dedicated Help/About modal with system usage instructions, team credits, and the academic simulation disclaimer.
- **Buttons & validations tested:** `Open Detailed Help & About (M12)` button.
- **PIT rubric alignment:** Completes all 10 mandatory GUI modules.

---

## Innovations 1 & 2

1. **Innovation 1 — High-Consumption Alert & Water Conservation Tips (`source/ui/reports_innovation.py`):**  
   Flags accounts exceeding `30 m³` per billing cycle on the Dashboard and Reports screens, paired with actionable household/commercial water-saving tips.
2. **Innovation 2 — CSV & Text Bill/Report Exporter (`source/utils/exporter.py`):**  
   Exports itemized customer bills (`.txt` receipts) and classification revenue summaries (`.csv`) directly to the application directory (compatible with both Python source and frozen `.exe` builds).

---

## Testing & Verification

All **20/20** automated test cases (`TC-01` to `TC-20`) and **11/11** GUI screenshot verifications pass on Python `3.14.6` / Tkinter `8.6`.

<details>
<summary>Click to expand: TC-01 to TC-20 Test Matrix & Manual-vs-System Comparison</summary>

### Automated Test Matrix (TC-01 to TC-20)

| Test Case | Module | Action Tested | Result |
| :--- | :--- | :--- | :--- |
| **TC-01** | Dashboard | Launch app & render KPIs | **PASS** |
| **TC-02** | Classification | Display 3+ COWD classifications & Business Type rule | **PASS** |
| **TC-03 / TC-06 / TC-07** | Tariffs | Display brackets & reject empty/invalid tariff fields | **PASS** |
| **TC-04 / TC-05 / TC-13 / TC-20** | Customers | Add `COWD-9999`, edit, block duplicate ID, deactivate | **PASS** |
| **TC-08 (Valid)** | Meters | `MTR-101`: `100` → `145` computes `45.00 m³` | **PASS** |
| **TC-08 (Blank) – TC-11** | Meters | Reject `""`, `"abc"`, `"-25"`, and `150 < 200` | **PASS** |
| **TC-12 / TC-14** | Billing | Compute itemized breakdown & save `B001` | **PASS** |
| **TC-15 / TC-16 / TC-17** | Payments | Partial payment, full payment, excess cash change | **PASS** |
| **TC-18** | Dashboard | KPI & High-Consumption Alert display | **PASS** |
| **TC-19** | Billing History | Filter by Account & Period | **PASS** |
| **TC-20** | Reports | Classification totals & CSV/TXT export | **PASS** |

### Manual vs. System Computation Comparison (`0.00 PHP` Variance)

| Classification | Consumption | Manual Total | System Total | Variance |
| :--- | :---: | :---: | :---: | :---: |
| **Residential** (0 m³ boundary) | `0 m³` | ₱225.00 | ₱225.00 | **₱0.00** |
| **Residential** (10 m³ boundary) | `10 m³` | ₱225.00 | ₱225.00 | **₱0.00** |
| **Residential** (11 m³ boundary) | `11 m³` | ₱247.50 | ₱247.50 | **₱0.00** |
| **Residential** (Multi-bracket) | `45 m³` | ₱1,160.00 | ₱1,160.00 | **₱0.00** |
| **Commercial** (Multi-bracket) | `45 m³` | ₱2,320.00 | ₱2,320.00 | **₱0.00** |
| **Government/Institutional** | `25 m³` | ₱863.75 | ₱863.75 | **₱0.00** |

</details>

---

## Project Structure, Documentation & Team Contributions

```text
COWD/
├── source/                  # Python 3 + Tkinter application source
│   ├── main_launcher.py     # Entry point (source & frozen .exe)
│   ├── models/              # 5 OOP classes (Customer, Meter, Tariff, Billing, Payment)
│   ├── ui/                  # 10 Tkinter GUI modules + Innovation 1
│   └── utils/               # data_store.py, input_validation.py, exporter.py
├── documentation/           # System docs, manual computations, diagrams & screenshots
├── references/              # COWD & LWUA tariff references
├── tests/                   # Automated test driver & GUI screenshot tester
├── presentation/            # HTML defense presentation
└── dist/exe_test/           # Standalone Windows .exe & tester checklist
```

- **System Documentation:** [`documentation/System_Documentation.md`](documentation/System_Documentation.md)
- **Defense Presentation:** [`presentation/COWD_PIT_Presentation.html`](presentation/COWD_PIT_Presentation.html)
- **Tariff References:** [`references/cowd_tariff_references.md`](references/cowd_tariff_references.md)

### Team Contributions (Group 3 — `M01`–`M11`)

| ID | Member Name | Role / Module | Primary Deliverables |
| :--- | :--- | :--- | :--- |
| **M01** | **Danlord Farell A. Soriano** | Lead Integrator & Main App Shell | `source/main_launcher.py`, `README.txt`, `build_zip.py` |
| **M02** | **Justine Roy P. Salvador** | Core Billing Engine & OOP Base | `source/models/billing.py`, `billing_helpers.py` |
| **M03** | **Gabriel D. Razon** | Main Tkinter App Shell & Frame Template | `source/ui/app.py`, `source/ui/base_frame.py` |
| **M04** | **Raymar Ver Reyes** | Official Tariffs & Classification Module | `source/ui/classification_frame.py`, `classification_rules.py` |
| **M05** | **Glyza R. Sabarket** | Manual Computations & Billing Module | `source/ui/billing_frame.py`, `documentation/manual_computations.md` |
| **M06** | **Joelay Mae A. Ubaub** | Seed Data & Customer Registry | `source/models/customer.py`, `source/ui/customer_frame.py`, `source/data_store.py` |
| **M07** | **Kirby Brian O. Suarez** | Diagrams (IPO/UML) & Tariff Mgmt | `source/models/tariff.py`, `source/ui/tariff_frame.py`, `documentation/diagrams/*` |
| **M08** | **Ryan G. Romero** | Meter Specs & Reading Validation | `source/models/meter.py`, `input_validation.py`, `meter_reading_frame.py` |
| **M09** | **James Matthew G. Uba** | Payments & Billing History | `source/models/payment.py`, `source/ui/payment_history_frame.py` |
| **M10** | **Josh Vincent Y. Rombines** | Dashboard, Reports & Innovation 1 | `source/ui/reports_innovation.py`, `dashboard_reports_frame.py` |
| **M11** | **Axellpierce Dave G. Yamit** | QA Test Suite & Innovation 2 (Exporter) | `source/utils/exporter.py`, `tests/test_driver.py`, `tests/master_test_matrix.md` |
