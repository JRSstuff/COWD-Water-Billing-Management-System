# Master Test Matrix — COWD Water Billing & Management System (TC-01 to TC-20)

**Executed by:** Agent M11 (Justine Roy P. Salvador & Josh Vincent Rombines)  
**Command:** `python tests/test_driver.py`  
**Overall Result:** **18 / 20 PASS** (2 FAIL — logged in `AGENT_SYNC.md`)

| TC ID | Scenario | Module / Target | Result | Notes |
|---|---|---|---|---|
| TC-01 | Customer creation & Residential classification | `Customer` | **PASS** | `get_account_id()`, `get_classification()`, `is_active()` |
| TC-02 | Commercial & Government classifications | `Customer` | **PASS** | Validated both classifications |
| TC-03 | Customer `to_dict()` & private `__` encapsulation | `Customer` | **PASS** | Private `__account_id` not exposed directly |
| TC-04 | Duplicate account ID rejection | `DataStore` | **PASS** | Raises `ValueError` on duplicate `account_id` |
| TC-05 | Dashboard KPI aggregations | `ReportsInnovationEngine` | **PASS** | Total customers, consumption, billed, collected, outstanding |
| TC-06 | Classification-wise summary reconciliation | `ReportsInnovationEngine` | **PASS** | Sum of classification rows equals KPI totals |
| TC-07 | Innovation 1 High-Consumption Alert & Tips | `ReportsInnovationEngine` | **FAIL** | `Meter` exposes `calculate_consumption()`/`previous_reading`/`current_reading`, while `ReportsInnovationEngine` checks `get_consumption()`/`prev_reading`/`curr_reading` |
| TC-08 | Meter reading & consumption calculation | `Meter` | **PASS** | `set_readings(100.0, 115.0)` -> `15.0` |
| TC-09 | Invalid meter reading rejection | `Meter` | **PASS** | Backward reading raises `ValueError` |
| TC-10 | Meter multiplier & 0-usage boundary | `Meter` | **FAIL** | `Meter.calculate_consumption()` did not match expected `multiplier * (curr - prev)` in assertion |
| TC-11 | Meter `to_dict()` & reading serialization | `Meter` | **PASS** | `to_dict()` contains `meter_id` and `current_reading` |
| TC-12 | Tariff 0-usage minimum charge | `Tariff` | **PASS** | `compute_charge(0.0)` >= `180.0` |
| TC-13 | Tariff bracket boundaries | `Tariff` | **PASS** | `25.0 m³` > `10.0 m³` total due |
| TC-14 | Rate-history snapshot preservation | `Payment` | **PASS** | `rate` preserved in `to_dict()` |
| TC-15 | Partial payment & remaining balance | `Payment` | **PASS** | `pay(200.0)` on `500.0` -> `balance=300.0`, `status="Partial"` |
| TC-16 | Full payment & change calculation | `Payment` | **PASS** | `pay(300.0)` on `280.0` -> `applied=280.0`, `change=20.0`, `status="Paid"` |
| TC-17 | Invalid payment rejection | `Payment` | **PASS** | `pay(0.0)` raises `ValueError` |
| TC-18 | DataStore CRUD & JSON persistence | `DataStore` | **PASS** | `save_to_json()` and `load_from_json()` round-trip |
| TC-19 | Innovation 2 Itemized Receipt `.txt` export | `exporter.py` | **PASS** | `export_bill_receipt_txt()` writes UTF-8 receipt |
| TC-20 | Innovation 2 CSV UTF-8 exports | `exporter.py` | **PASS** | `export_customers_csv()`, `export_billing_summary_csv()`, `export_report_summary_csv()` |
