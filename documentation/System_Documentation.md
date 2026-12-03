# COWD Water Billing & Management System — System Documentation

**University of Science and Technology of Southern Philippines (USTP CDO)**  
**Bachelor of Science in Computer Science (BSCS)**  
**Course:** CS 112 — Programming / Software Engineering PIT  
**Instructor:** Mr. Kenneth C. Ampolitod  
**Date:** December 2026  

> **Academic simulation only – not an official utility billing system.**

---

## 1. System Overview
The **COWD Water Billing & Management System** is an academic desktop application built with **Python 3.14** and **Tkinter 8.6** (Python Standard Library only, Thonny-compatible). It simulates the end-to-end water utility billing workflow of the Cagayan de Oro Water District (COWD): customer registration, meter reading validation, tiered water charge computation, duplicate-period bill prevention, payment processing, reporting, and audit logging.

---

## 2. Billing Analysis & Manual Computations
All monetary values follow the **PHP 2-decimal rounding rule** (`round(amount, 2)`, formatted as `PHP X,XXX.XX`).

### Approved Simulation Tariff Schedule (1/2" Meter)
| Classification | 0–10 m³ (Min.) | 11–20 m³ | 21–30 m³ | 31–40 m³ | 41+ m³ | Env. Fee |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Residential** | ₱210.00 | ₱22.50/m³ | ₱25.50/m³ | ₱29.00/m³ | ₱33.00/m³ | ₱15.00 |
| **Commercial** | ₱420.00 | ₱45.00/m³ | ₱51.00/m³ | ₱58.00/m³ | ₱66.00/m³ | ₱30.00 |
| **Government/Institutional** | ₱315.00 | ₱33.75/m³ | ₱38.25/m³ | ₱43.50/m³ | ₱49.50/m³ | ₱20.00 |

Detailed step-by-step manual computations for **0 m³**, **10 m³**, **11 m³**, **25 m³**, and **45 m³** are documented in `documentation/manual_computations.md` and verified against `source/billing_helpers.py` with **0.00 PHP discrepancy**.

---

## 3. System Design & 5-Class OOP Contract
All domain models reside in `source/models/` using private `__` attributes, `@property` / getter-setter methods, and `to_dict()` serialization:
1. **`Customer`** (`source/models/customer.py`): Account ID, name, address, classification, status.
2. **`Meter`** (`source/models/meter.py`): Meter ID, account link, previous/current readings, consumption calculation.
3. **`Tariff`** (`source/models/tariff.py`): Classification, minimum charge, bracket schedule, environmental fee.
4. **`Billing`** (`source/models/billing.py`): Bill ID, period, consumption, itemized charges, due date, status.
5. **`Payment`** (`source/models/payment.py`): Bill ID, balance tracking, partial/full payment application.

Shared persistence is managed by `source/data_store.py` and `source/seed_data.py` (`ACC-101` + `COWD-0001`..`COWD-0010`).

---

## 4. Implementation Summary
- **Runtime:** Python 3.14.6, Tkinter 8.6, zero external pip dependencies.
- **UI Architecture:** Modular frames inheriting `BaseModuleFrame` (`source/ui/base_frame.py`), including `BillingFrame` (`source/ui/billing_frame.py`) and `HelpAboutModal` (`source/ui/help_about.py`).
- **Validation & Safeguards:** Negative-consumption prevention (`compute_consumption`), duplicate-period bill prevention (`has_duplicate_period_bill`, TC-14), and explicit error dialogs.

---

## 5. User Guide
1. Launch the application or run any standalone module frame (e.g., `python source/ui/billing_frame.py`).
2. Enter or select an **Account ID**, **Billing Period (`YYYY-MM`)**, **Classification**, and **Previous / Current Readings**.
3. Click **[Compute]** to inspect the itemized bracket breakdown and total PHP due.
4. Click **[Save Bill]** to persist the bill (duplicate account + period entries are blocked).
5. Open **Help & About** (`source/ui/help_about.py`) at any time for the scrollable User Guide and rounding rules.

---

## 6. Test Results Summary
- **M05 Verification (TC-02, TC-04, TC-14):**
  - Residential `0 m³` (`PHP 225.00`), `10 m³` (`PHP 225.00`), `11 m³` (`PHP 247.50`), `45 m³` (`PHP 1,160.00`): **PASS (0.00 PHP discrepancy)**.
  - Commercial `45 m³` (`PHP 2,320.00`) & Government/Institutional `25 m³` (`PHP 863.75`): **PASS (0.00 PHP discrepancy)**.
  - Duplicate-period bill prevention (TC-14): **PASS**.
- **M12 UI Verification:** `HelpAboutModal` instantiated and verified headlessly with Tkinter 8.6: **PASS**.

---

## 7. Contribution Report
| Member | Role / Module | Key Deliverables |
| :--- | :--- | :--- |
| **M01** | Lead Integrator & Main App Shell | `main.py`, `main_window.py` |
| **M02** | Customer Model & Registry | `customer.py`, `customer_frame.py` |
| **M03** | Tariff & Rate Engine | `tariff.py`, `tariff_frame.py` |
| **M04** | Billing Engine & Invoice Generator | `billing.py`, `billing_frame.py` |
| **M05 (Glyza R. Sabarket)** | Manual Computations & Billing Module | `manual_computations.md`, `billing_helpers.py`, `billing_frame.py` |
| **M06 (Joelay Mae A. Ubaub)** | Shared Data Store & Seed Data | `data_store.py`, `seed_data.py` |
| **M07** | Reports & Statement of Account | `reports_frame.py` |
| **M08** | Meter & Reading Validation | `meter.py`, `input_validation.py`, `meter_reading_frame.py` |
| **M09** | Payments & Billing History | `payment.py`, `payment_history_frame.py` |
| **M10** | Search, Filter & Audit Log | `search_audit_frame.py` |
| **M11** | QA & Integration Test Suite | `tests/test_suite.py` |
| **M12 (Joelay Mae A. Ubaub & Glyza R. Sabarket)** | Help Modal, Master Docs & Slides | `help_about.py`, `System_Documentation.md`, `Final_Presentation_Outline.md` |


---

## GUI Screenshots & Automated Verification

All 11 screens below were captured directly from the running Tkinter application via `tests/gui_screenshot_tester.py` and verified non-blank:

1. **Launcher & Dashboard:** `![Dashboard](screenshots/01_launcher_dashboard.png)`
2. **Customers List & Add:** `![Customers](screenshots/02_customers_list_and_add.png)`
3. **Classification Rules:** `![Classification](screenshots/03_classification_rules.png)`
4. **Tariff Management:** `![Tariffs](screenshots/04_tariff_management.png)`
5. **Meter Specs & Valid Reading:** `![Meter Valid](screenshots/05_meter_specs_and_valid_reading.png)`
6. **Meter Invalid Reading Cases:** `![Meter Invalid](screenshots/06_meter_invalid_reading_cases.png)`
7. **Billing Compute & Save:** `![Billing](screenshots/07_billing_compute_and_save.png)`
8. **Payments Partial & Full:** `![Payments](screenshots/08_payments_partial_and_full.png)`
9. **Billing History Filter:** `![History](screenshots/09_billing_history_filter.png)`
10. **Reports & CSV Export:** `![Reports](screenshots/10_reports_and_csv_export.png)`
11. **Help / About Modal:** `![Help Modal](screenshots/11_help_about_modal.png)`
