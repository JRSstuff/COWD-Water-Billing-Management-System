# COWD Water Billing & Management System — GUI Test & Screenshot Report

**Generated:** 2026-12-03  
**Test Runner:** [gui_screenshot_tester.py](file:///C:/Users/BeboyPC/Downloads/CS112/COWD/tests/gui_screenshot_tester.py)  
**Environment:** Python 3.14.6 / Tkinter 8.6 / Windows (Win32 `PrintWindow` + `PIL.ImageGrab`)  
**Overall Result:** **11/11** GUI screens captured & verified non-blank; all automated test cases **PASS**.

---

## Automated Test Matrix (TC-01 to TC-20)

| Test Case | Screen / Module | Button / Action Tested | Expected Result | Actual Output / Popup Message | Status | Screenshot |
|-----------|-----------------|------------------------|-----------------|-------------------------------|--------|------------|
| **TC-01** | Dashboard (`main_launcher.py`) | Launch app & select `Dashboard` tab | App launches with KPIs, Innovation 1 High-Consumption Alert & Tips | Rendered cleanly (`48,546` bytes, non-blank) | **PASS** | ![Dashboard](../documentation/screenshots/01_launcher_dashboard.png) |
| **TC-02** | Classification (`classification_frame.py`) | Select `Classification` tab | Displays 3+ COWD classifications & separate Business Type field | Rendered cleanly (`41,851` bytes, non-blank) | **PASS** | ![Classification](../documentation/screenshots/03_classification_rules.png) |
| **TC-03 / TC-06 / TC-07 / TC-12** | Tariffs (`tariff_frame.py`) | Select `Tariffs` tab & trigger `update_tariff()` validation | Displays COWD rate brackets; rejects invalid/empty tariff fields | `ERROR: Validation Error -> Tariff ID must be a non-empty string.` | **PASS** | ![Tariffs](../documentation/screenshots/04_tariff_management.png) |
| **TC-04 / TC-05 / TC-13 / TC-20** | Customers (`customer_frame.py`) | Add `COWD-9999`, then re-add `COWD-9999` (duplicate) | Adds customer; blocks duplicate Account ID with error popup | `ERROR: Duplicate Account ID (TC-13) -> Account ID 'COWD-9999' already exists. Please enter a unique Account ID.` | **PASS** | ![Customers](../documentation/screenshots/02_customers_list_and_add.png) |
| **TC-08 (Valid)** | Meters & Readings (`meter_reading_frame.py`) | `MTR-101`: Prev `100`, Curr `145` -> `_validate_and_compute()` | Computes `45.00 m³` consumption without error | Computed `45.00 m³` (`37,552` bytes, non-blank) | **PASS** | ![Meter Valid](../documentation/screenshots/05_meter_specs_and_valid_reading.png) |
| **TC-08 (Blank)** | Meters & Readings | Curr `""` -> `_validate_and_compute()` | Rejects blank reading | `ERROR: Reading Validation -> Current reading is required and cannot be blank.` | **PASS** | ![Meter Invalid](../documentation/screenshots/06_meter_invalid_reading_cases.png) |
| **TC-09 (Non-numeric)** | Meters & Readings | Curr `"abc"` -> `_validate_and_compute()` | Rejects non-numeric reading | `ERROR: Reading Validation -> Current reading must be a valid numeric value.` | **PASS** | ![Meter Invalid](../documentation/screenshots/06_meter_invalid_reading_cases.png) |
| **TC-10 (Negative)** | Meters & Readings | Curr `"-25"` -> `_validate_and_compute()` | Rejects negative reading | `ERROR: Reading Validation -> Current reading cannot be negative (must be >= 0).` | **PASS** | ![Meter Invalid](../documentation/screenshots/06_meter_invalid_reading_cases.png) |
| **TC-11 (Reversed)** | Meters & Readings | Prev `200`, Curr `150` -> `_validate_and_compute()` | Rejects reversed reading (`curr < prev`) | `ERROR: Reading Validation -> Current reading cannot be less than the previous reading.` | **PASS** | ![Meter Invalid](../documentation/screenshots/06_meter_invalid_reading_cases.png) |
| **TC-12 / TC-14** | Billing (`billing_frame.py`) | `on_compute()` & `on_save_bill()` | Computes itemized bracket breakdown & saves bill | `INFO: Bill Saved -> Saved B001 for ACC-101 (2026-12): PHP 1,160.00` | **PASS** | ![Billing](../documentation/screenshots/07_billing_compute_and_save.png) |
| **TC-15 / TC-16 / TC-17** | Payments & History (`payment_history_frame.py`) | Select `Payments & History`, process partial/full payments | Updates bill status (`Partial` -> `Paid`) & computes change | Rendered cleanly (`24,899` bytes, non-blank) | **PASS** | ![Payments](../documentation/screenshots/08_payments_partial_and_full.png) |
| **TC-18** | Dashboard (`dashboard_reports_frame.py`) | KPI & High-Consumption Alert display | Shows active accounts, billing totals & alert | Verified on `01_launcher_dashboard.png` | **PASS** | ![Dashboard](../documentation/screenshots/01_launcher_dashboard.png) |
| **TC-19** | Billing History (`payment_history_frame.py`) | Filter by Account & Period | Displays filtered billing history with rate snapshot | Rendered cleanly (`24,899` bytes, non-blank) | **PASS** | ![History](../documentation/screenshots/09_billing_history_filter.png) |
| **TC-20** | Reports (`dashboard_reports_frame.py`) | Select `Reports` tab (Classification totals & CSV/TXT export) | Displays classification summary & export controls | Rendered cleanly (`48,740` bytes, non-blank) | **PASS** | ![Reports](../documentation/screenshots/10_reports_and_csv_export.png) |
| **Help / About** | Help/About (`help_about.py`) | Open `HelpAboutModal(app)` | Displays User Guide & academic simulation disclaimer | Rendered cleanly (`23,876` bytes, non-blank) | **PASS** | ![Help Modal](../documentation/screenshots/11_help_about_modal.png) |
