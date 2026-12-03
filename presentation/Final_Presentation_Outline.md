# COWD Water Billing & Management System — Final Defense Presentation Outline

**Institution:** USTP CDO — BSCS | **Course:** CS 112 PIT  
**Instructor:** Mr. Kenneth C. Ampolitod | **Date:** December 2026  
**Presenters:** Joelay Mae A. Ubaub & Glyza R. Sabarket (and Team M01–M12)  
> *Academic simulation only – not an official utility billing system.*

---

## 30-Minute Defense Time Allocation

### 1. Introduction & References (2 Minutes)
- **Slide 1: Title & Disclaimer:** Project title, USTP CDO BSCS, instructor, and academic simulation disclaimer.
- **Slide 2: Problem & Data Sources:** Simulating Cagayan de Oro Water District (COWD) tiered water billing using Python 3.14 + Tkinter 8.6 (Standard Library only).
- **Slide 3: 5-Class OOP Architecture:** `Customer`, `Meter`, `Tariff`, `Billing`, `Payment` + `data_store.py`.

### 2. Live System Demo (5 Minutes)
- **Step 1:** Launch `BillingFrame` (`source/ui/billing_frame.py`) and select `ACC-101` (`Residential`, `2026-12`).
- **Step 2:** Enter `Prev = 200`, `Curr = 245` → click **[Compute]** → show itemized bracket breakdown (`PHP 1,160.00`).
- **Step 3:** Click **[Save Bill]** → demonstrate **TC-14** duplicate-period prevention by clicking **[Save Bill]** again.
- **Step 4:** Open **Help & About** (`source/ui/help_about.py`) → show scrollable User Guide, PHP 2-decimal rule, and disclaimer.

### 3. Manual vs. System Math Verification (3 Minutes)
- **Slide 4 — Boundary & Multi-Bracket Proof (0.00 PHP Discrepancy):**
  - Residential `0 m³` → `PHP 225.00` | `10 m³` → `PHP 225.00` | `11 m³` → `PHP 247.50` | `45 m³` → `PHP 1,160.00`
  - Commercial `45 m³` → `PHP 2,320.00`
  - Government/Institutional `25 m³` → `PHP 863.75`

### 4. Code Q&A (10 Minutes)
- **Slide 5 — Key Code Walkthrough:**
  - `source/billing_helpers.py`: `compute_itemized_bill()` bracket loop & `round(..., 2)` PHP formatting.
  - `source/billing_helpers.py`: `has_duplicate_period_bill()` supporting both `dict` and OOP model objects.
  - `source/ui/base_frame.py` & `source/ui/billing_frame.py`: Pluggable + standalone Tkinter frame pattern.

### 5. Modification Drills (10 Minutes)
- **Prepared Drill Scenarios:**
  1. *Rate Update:* Adjust a bracket rate or environmental fee in `TARIFF_SCHEDULE` and re-verify.
  2. *New Validation:* Add a maximum consumption warning threshold in `compute_consumption()`.
  3. *UI Tweaks:* Add a new column or summary label to `BillingFrame` or `HelpAboutModal`.
