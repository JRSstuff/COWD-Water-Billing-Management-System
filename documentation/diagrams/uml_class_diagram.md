# COWD Water Billing & Management System — UML Class Diagram

**Author:** Agent M07 (Kirby Brian O. Suarez)  
**Scope:** Locked 5-Class OOP Contract (`Customer`, `Meter`, `Tariff`, `Billing`, `Payment`)

```mermaid
classDiagram
    class Customer {
        -__account_id: str
        -__name: str
        -__address: str
        -__classification: str
        -__business_type: str
        -__active: bool
        +Customer(account_id, name, address, classification, business_type, active)
        +get_account_id() str
        +get_name() str
        +get_address() str
        +get_classification() str
        +get_business_type() str
        +is_active() bool
        +set_account_id(account_id) None
        +set_name(name) None
        +set_address(address) None
        +set_classification(classification) None
        +set_business_type(business_type) None
        +set_active(active) None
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
        +Meter(meter_id, account_id, utility_type, size_or_phase, multiplier, previous_reading)
        +get_meter_id() str
        +get_account_id() str
        +get_utility_type() str
        +get_size_or_phase() str
        +get_multiplier() float
        +get_previous_reading() float
        +get_current_reading() float
        +get_unit() str
        +set_meter_id(meter_id) None
        +set_account_id(account_id) None
        +set_utility_type(utility_type) None
        +set_size_or_phase(size_or_phase) None
        +set_multiplier(multiplier) None
        +set_readings(prev, curr) None
        +record_reading(curr) float
        +get_consumption() float
        +to_dict() dict
    }

    class Tariff {
        -__tariff_id: str
        -__classification: str
        -__meter_size: str
        -__effective_period: str
        -__minimum_charge: float
        -__tier_rates: list~dict~
        -__environmental_fee: float
        -__vat_rate: float
        +Tariff(tariff_id, classification, meter_size, effective_period, minimum_charge, tier_rates, environmental_fee, vat_rate)
        +get_tariff_id() str
        +get_classification() str
        +get_meter_size() str
        +get_effective_period() str
        +get_minimum_charge() float
        +get_tier_rates() list~dict~
        +get_environmental_fee() float
        +get_vat_rate() float
        +set_tariff_id(tariff_id) None
        +set_classification(classification) None
        +set_meter_size(meter_size) None
        +set_effective_period(effective_period) None
        +set_minimum_charge(minimum_charge) None
        +set_tier_rates(tier_rates) None
        +set_environmental_fee(environmental_fee) None
        +set_vat_rate(vat_rate) None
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
        -__due_date: str
        -__status: str
        +Billing(bill_id, account_id, meter_id, period, consumption, water_charge, env_fee, vat, total_due, due_date, status)
        +get_bill_id() str
        +get_account_id() str
        +get_meter_id() str
        +get_period() str
        +get_consumption() float
        +get_total_due() float
        +get_status() str
        +set_status(status) None
        +to_dict() dict
    }

    class Payment {
        -__bill_id: str
        -__account: str
        -__period: str
        -__rate: float
        -__balance: float
        -__history: list~dict~
        +Payment(bill_id, account, period, rate, balance)
        +get_balance() float
        +get_status() str
        +get_history() list~dict~
        +pay(cash) tuple~float, float~
        +to_dict() dict
    }

    Customer "1" --> "1..*" Meter : owns
    Meter "1" --> "0..*" Billing : measured_for
    Tariff "1" --> "0..*" Billing : rates_applied
    Billing "1" --> "0..*" Payment : settled_by
```
