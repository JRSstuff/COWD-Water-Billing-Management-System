# COWD Water Billing — Step-by-Step Manual Computations

> **Academic simulation only – not an official utility billing system.**  
> **Prepared by:** Agent M05 (Glyza R. Sabarket)  
> **Scope:** Manual verification of COWD tiered water rate calculations for 3 classifications (**Residential**, **Commercial**, **Government/Institutional**) plus boundary cases (**0 m³**, **10 m³**, **11 m³**, **45 m³**).

---

## 1. Approved Simulation Tariff Schedule (1/2" Meter Size)

| Classification | 0–10 m³ (Min. Charge) | 11–20 m³ (per m³) | 21–30 m³ (per m³) | 31–40 m³ (per m³) | 41+ m³ (per m³) | Env. Fee (Fixed) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Residential** | ₱210.00 | ₱22.50 | ₱25.50 | ₱29.00 | ₱33.00 | ₱15.00 |
| **Commercial** | ₱420.00 | ₱45.00 | ₱51.00 | ₱58.00 | ₱66.00 | ₱30.00 |
| **Government/Institutional** | ₱315.00 | ₱33.75 | ₱38.25 | ₱43.50 | ₱49.50 | ₱20.00 |

**Formula:**
1. $\text{Consumption (m}^3\text{)} = \text{Current Reading} - \text{Previous Reading}$
2. $\text{Basic Water Charge} = \text{Minimum Charge (first 10 m}^3\text{)} + \sum (\text{Excess m}^3 \text{ in bracket} \times \text{Bracket Rate})$
3. $\text{Total Amount Due} = \text{Basic Water Charge} + \text{Environmental Fee}$

---

## 2. Residential — Boundary & Multi-Bracket Cases

### Case A: Boundary Case — 0 m³ (Zero Consumption)
- **Previous Reading:** `120` m³ | **Current Reading:** `120` m³
- **Consumption:** $120 - 120 = 0\text{ m}^3$
- **Bracket Breakdown:**
  - 0–10 m³ (Minimum Charge): **₱210.00**
- **Basic Water Charge:** ₱210.00
- **Environmental Fee:** ₱15.00
- **Total Amount Due:** $210.00 + 15.00 =$ **₱225.00**

### Case B: Boundary Case — 10 m³ (Exact Minimum Upper Bound)
- **Previous Reading:** `120` m³ | **Current Reading:** `130` m³
- **Consumption:** $130 - 120 = 10\text{ m}^3$
- **Bracket Breakdown:**
  - 0–10 m³ (Minimum Charge): **₱210.00**
  - 11–20 m³: $0\text{ m}^3 \times ₱22.50 = ₱0.00$
- **Basic Water Charge:** ₱210.00
- **Environmental Fee:** ₱15.00
- **Total Amount Due:** $210.00 + 15.00 =$ **₱225.00**

### Case C: Boundary Case — 11 m³ (First Cubic Meter Above Minimum)
- **Previous Reading:** `130` m³ | **Current Reading:** `141` m³
- **Consumption:** $141 - 130 = 11\text{ m}^3$
- **Bracket Breakdown:**
  - 0–10 m³ (Minimum Charge): **₱210.00**
  - 11–20 m³: $1\text{ m}^3 \times ₱22.50 =$ **₱22.50**
- **Basic Water Charge:** $210.00 + 22.50 = ₱232.50$
- **Environmental Fee:** ₱15.00
- **Total Amount Due:** $232.50 + 15.00 =$ **₱247.50**

### Case D: Multi-Bracket Case — 45 m³ (High Consumption)
- **Previous Reading:** `200` m³ | **Current Reading:** `245` m³
- **Consumption:** $245 - 200 = 45\text{ m}^3$
- **Bracket Breakdown:**
  - 0–10 m³ (Minimum Charge): **₱210.00**
  - 11–20 m³ (10 m³): $10 \times ₱22.50 =$ **₱225.00**
  - 21–30 m³ (10 m³): $10 \times ₱25.50 =$ **₱255.00**
  - 31–40 m³ (10 m³): $10 \times ₱29.00 =$ **₱290.00**
  - 41+ m³ (5 m³): $5 \times ₱33.00 =$ **₱165.00**
- **Basic Water Charge:** $210.00 + 225.00 + 255.00 + 290.00 + 165.00 = ₱1,145.00$
- **Environmental Fee:** ₱15.00
- **Total Amount Due:** $1,145.00 + 15.00 =$ **₱1,160.00**

---

## 3. Commercial — 45 m³

- **Previous Reading:** `500` m³ | **Current Reading:** `545` m³
- **Consumption:** $545 - 500 = 45\text{ m}^3$
- **Bracket Breakdown:**
  - 0–10 m³ (Minimum Charge): **₱420.00**
  - 11–20 m³ (10 m³): $10 \times ₱45.00 =$ **₱450.00**
  - 21–30 m³ (10 m³): $10 \times ₱51.00 =$ **₱510.00**
  - 31–40 m³ (10 m³): $10 \times ₱58.00 =$ **₱580.00**
  - 41+ m³ (5 m³): $5 \times ₱66.00 =$ **₱330.00**
- **Basic Water Charge:** $420.00 + 450.00 + 510.00 + 580.00 + 330.00 = ₱2,290.00$
- **Environmental Fee:** ₱30.00
- **Total Amount Due:** $2,290.00 + 30.00 =$ **₱2,320.00**

---

## 4. Government/Institutional — 25 m³

- **Previous Reading:** `310` m³ | **Current Reading:** `335` m³
- **Consumption:** $335 - 310 = 25\text{ m}^3$
- **Bracket Breakdown:**
  - 0–10 m³ (Minimum Charge): **₱315.00**
  - 11–20 m³ (10 m³): $10 \times ₱33.75 =$ **₱337.50**
  - 21–30 m³ (5 m³): $5 \times ₱38.25 =$ **₱191.25**
- **Basic Water Charge:** $315.00 + 337.50 + 191.25 = ₱843.75$
- **Environmental Fee:** ₱20.00
- **Total Amount Due:** $843.75 + 20.00 =$ **₱863.75**
