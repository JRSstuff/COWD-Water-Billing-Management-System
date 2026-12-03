# COWD Official Tariff & Classification References

> **Academic Simulation Notice:** This document compiles publicly documented Cagayan de Oro Water District (COWD) and Local Water Utilities Administration (LWUA) tariff rules for CS 112 PIT. Unverified or unpublished per-bracket peso figures are explicitly marked **Not Modeled** rather than fabricated.

---

## 1. Primary Official & Regulatory Sources

1. **Cagayan de Oro Water District (COWD) Official Portal**
   - URL: `https://www.cowd.gov.ph` (Services: *Current Water Rates* & *Meter Calculator*)
   - Scope: Official water district classifications, meter size schedules, and consumption brackets.
2. **Local Water Utilities Administration (LWUA) Tariff Framework**
   - Scope: Standard Philippine Water District classification categories (**Residential**, **Government**, **Commercial/Industrial**, **Bulk/Wholesale**), progressive block structure (`0–10`, `11–20`, `21–30`, `31–40`, `41+` m³), and minimum-charge methodology.
3. **Republic Act No. 9994 (Expanded Senior Citizens Act of 2010), IRR Art. 12, Sec. 1**
   - Scope: Mandatory 5% Senior Citizen water bill discount for qualified residential accounts.
4. **Publicly Reported COWD Rate Disclosures (2014–2025)**
   - Sources: Philippine Daily Inquirer, Manila Bulletin, Mindanao Gold Star Daily, Cagayan de Oro City Government (`cagayandeoro.gov.ph`).
   - Effective Date Context: Baseline COWD tariff schedule has been in effect since **2014**; multi-phased adjustment proposals (~40% to 68% cumulative) were submitted to LWUA for review.

---

## 2. Documented Tariff Schedule & Modeling Status

### A. Residential (1/2" Standard Meter)
- **Effective Baseline (2014–present):**
  - `0–10 m³` (Minimum Charge): **₱218.40** (baseline ₱21.84 / m³)
  - `11–20 m³`, `21–30 m³`, `31–40 m³`, `41+ m³`: **Not Modeled** (exact COWD 2014 per-bracket peso rates for 1/2" beyond 10 m³ were not directly retrievable from `cowd.gov.ph` in this session; do not fabricate).
  - *Note on Proposed LWUA Adjustment:* COWD proposed raising the baseline to ~₱30.58 / m³ (minimum ~₱294–₱305.76 for 0–10 m³), pending LWUA approval.

### B. Larger Meter Sizes (`3/4"`, `1"`, `1 1/2"`, `2"`)
- **Status:** **Not Modeled** (exact COWD minimum charges and bracket multipliers for `3/4"` through `2"` meters are not publicly documented in the retrieved sources).

### C. Commercial / Industrial & Government / Bulk
- **Classifications Supported:**
  - `Residential`
  - `Commercial/Industrial` (including Commercial A, B, C sub-classifications under LWUA)
  - `Government`
  - `Bulk/Wholesale`
- **Rates:** **Not Modeled** (exact COWD peso schedules for Commercial/Industrial, Government, and Bulk/Wholesale are not fabricated).

---

## 3. Senior Citizen Discount & Penalty Rules

- **Senior Citizen Discount (RA 9994, IRR Art. 12, Sec. 1):**
  - **Rate:** **5% discount** on the monthly water bill.
  - **Eligibility:**
    1. Classification must be `Residential` (commercial/industrial accounts are excluded).
    2. Monthly consumption must **not exceed 30 m³** (`<= 30 m³`).
    3. Meter/account must be registered in the Senior Citizen's name (typically for at least 1 year) with annual renewal via OSCA ID.
- **Late Payment Penalty / Surcharge:**
  - Under RA 9994, Senior Citizens are **not exempt** from late-payment penalties/surcharges.
  - Exact COWD penalty percentage and grace-period days: **Not Modeled** (not verified from official COWD schedule).

---

## 4. Business Type & Rate-Snapshot Rules (System Design)

- **Separate `Business Type` Field:**
  - Non-business accounts (`Residential`, `Government`) use `"N/A"`.
  - Business accounts (`Commercial/Industrial`, `Bulk/Wholesale`) record a descriptive `Business Type` (e.g., `"Retail"`, `"Food & Beverage"`, `"Manufacturing"`, `"Office"`).
  - **Rule:** `Business Type` is metadata only and **does not auto-override** the official `Classification` or tariff schedule unless explicitly documented by COWD/LWUA.
- **Rate-Snapshot Rule (TC-18):**
  - When a bill is generated or a classification lookup is performed, the system captures an immutable **rate snapshot** (classification, meter size, effective date, modeled status, and minimum charge if documented) so historical bills are unaffected by future tariff updates.
