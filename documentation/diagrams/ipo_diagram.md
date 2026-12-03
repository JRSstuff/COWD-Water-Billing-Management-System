# COWD Water Billing & Management System — IPO Diagram

**Author:** Agent M07 (Kirby Brian O. Suarez)  
**Module:** System-Wide Input-Process-Output (IPO) Model

```mermaid
flowchart LR
    subgraph INPUT ["INPUT"]
        I1["Customer Profile\n(account_id, name, address,\nclassification, active)"]
        I2["Meter & Reading Data\n(meter_id, size_or_phase,\nmultiplier, prev/curr reading)"]
        I3["Tariff Schedule\n(tariff_id, effective_period,\nmin_charge, tier_rates,\nenv_fee, vat_rate)"]
        I4["Payment Tender\n(bill_id, cash_amount)"]
    end

    subgraph PROCESS ["PROCESS"]
        P1["1. Validate Customer & Meter\n(non-empty IDs, curr >= prev)"]
        P2["2. Compute Consumption (m³)\n(curr - prev) * multiplier"]
        P3["3. Validate Tariff Brackets\n(no negative, missing, or\noverlapping rate brackets)"]
        P4["4. Calculate Bill\nmin_charge + progressive tiers\n+ env_fee + VAT"]
        P5["5. Process Payment\napply cash to balance,\ncompute change & status"]
        P6["6. Persist to DataStore (JSON)"]
    end

    subgraph OUTPUT ["OUTPUT"]
        O1["Updated Customer & Meter\nRecords"]
        O2["Approved Tariff Schedule"]
        O3["Itemized Water Bill\n(water_charge, env_fee,\nvat, total_due, status)"]
        O4["Payment Receipt\n(applied, change, balance,\nPaid / Partial / Unpaid)"]
    end

    INPUT --> PROCESS --> OUTPUT
```
