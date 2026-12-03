# COWD Water Billing & Management System — System & Billing Flowchart

**Author:** Agent M07 (Kirby Brian O. Suarez)

```mermaid
flowchart TD
    Start(["Start COWD System"]) --> Load["Load DataStore (JSON / Seed Data)"]
    Load --> Menu{"Select Module"}

    Menu -->|Customer| Cust["Register / Update Customer"]
    Cust --> Save["Save to DataStore"]

    Menu -->|Meter| Meter["Record Meter Reading\n(curr_reading >= prev_reading)"]
    Meter --> Cons["Compute Consumption (m³)"]
    Cons --> Save

    Menu -->|Tariff| Tariff["Add / Update Tariff Schedule"]
    Tariff --> ValTariff{"Valid Brackets?\n(No negative, missing,\nor overlapping tiers)"}
    ValTariff -->|No| ErrTariff["Raise ValueError & Reject"]
    ErrTariff --> Tariff
    ValTariff -->|Yes| Save

    Menu -->|Billing| Bill["Select Customer, Meter & Tariff"]
    Bill --> Calc["Tariff.compute_charge(consumption_m3)\nmin_charge + progressive tiers + env_fee + VAT"]
    Calc --> GenBill["Create Billing Record (Status: Unpaid)"]
    GenBill --> Save

    Menu -->|Payment| Pay["Enter Cash Payment for Bill"]
    Pay --> ApplyPay["Payment.pay(cash) -> (applied, change)"]
    ApplyPay --> UpdateStat{"Balance == 0?"}
    UpdateStat -->|Yes| Paid["Status = Paid"]
    UpdateStat -->|No| Partial["Status = Partial"]
    Paid --> Save
    Partial --> Save

    Save --> End(["End / Continue"])
```
