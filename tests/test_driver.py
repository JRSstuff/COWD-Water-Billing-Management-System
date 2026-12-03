"""
test_driver.py
CS 112 PIT - M11: Master Test Suite (TC-01 through TC-20)
Authors: Justine Roy P. Salvador & Josh Vincent Rombines (Agent M11)
Academic simulation only – not an official utility billing system.
"""

import csv
import os
import sys
import tempfile

_PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from source.data_store import DataStore
from source.models.customer import Customer
from source.models.meter import Meter
from source.models.tariff import Tariff
from source.models.payment import Payment
from source.reports_innovation import ReportsInnovationEngine
from source.utils.exporter import (
    export_bill_receipt_txt,
    export_customers_csv,
    export_billing_summary_csv,
    export_report_summary_csv,
)


def run_all_tests():
    results = []

    def record(tc_id, name, fn):
        try:
            fn()
            results.append((tc_id, name, "PASS", ""))
            print(f"[PASS] {tc_id}: {name}")
        except Exception as exc:
            results.append((tc_id, name, "FAIL", str(exc)))
            print(f"[FAIL] {tc_id}: {name} -> {exc}")

    # TC-01: Customer creation & Residential classification
    def tc_01():
        c = Customer("COWD-0001", "Juan Dela Cruz", "Cagayan de Oro", "Residential")
        assert c.get_account_id() == "COWD-0001"
        assert c.get_classification() == "Residential"
        assert c.is_active() is True

    # TC-02: Commercial & Government customer classifications
    def tc_02():
        c1 = Customer("COWD-0002", "ABC Store", "Divisoria", "Commercial", "Retail")
        c2 = Customer("COWD-0003", "City Hall", "Capistrano", "Government", "LGU")
        assert c1.get_classification() == "Commercial"
        assert c2.get_classification() == "Government"

    # TC-03: Customer to_dict() & private __ encapsulation
    def tc_03():
        c = Customer("COWD-0004", "Maria Santos", "Carmen", "Residential")
        d = c.to_dict()
        assert d["account_id"] == "COWD-0004"
        assert not hasattr(c, "__account_id")

    # TC-04: Duplicate account ID rejection in DataStore
    def tc_04():
        s = DataStore(auto_seed=False)
        s.add_customer(Customer("ACC-01", "User A", "Addr A"))
        try:
            s.add_customer(Customer("ACC-01", "User B", "Addr B"))
            raise AssertionError("Expected ValueError on duplicate account_id")
        except ValueError:
            pass

    # TC-05: Dashboard KPI aggregations
    def tc_05():
        s = DataStore(auto_seed=True)
        e = ReportsInnovationEngine(s)
        kpis = e.compute_kpis()
        assert kpis["total_customers"] >= 1
        assert kpis["total_billed_php"] >= 0
        assert kpis["outstanding_balance_php"] == round(
            max(0.0, kpis["total_billed_php"] - kpis["total_collected_php"]), 2
        )

    # TC-06: Classification-wise summary reconciliation
    def tc_06():
        s = DataStore(auto_seed=True)
        e = ReportsInnovationEngine(s)
        kpis = e.compute_kpis()
        cls = e.compute_classification_summary()
        assert round(sum(r["billed_php"] for r in cls), 2) == kpis["total_billed_php"]
        assert round(sum(r["collected_php"] for r in cls), 2) == kpis["total_collected_php"]

    # TC-07: Innovation 1 High-Consumption Alert & Conservation Tips
    def tc_07():
        s = DataStore(auto_seed=False)
        s.add_customer(Customer("ACC-HIGH", "High User", "CDO", "Residential"))
        m = Meter("MTR-HIGH", "ACC-HIGH", previous_reading=100.0)
        m.set_readings(100.0, 145.0)
        s.add_meter(m)
        e = ReportsInnovationEngine(s, absolute_threshold_m3=30.0)
        alerts = e.detect_high_consumption_alerts()
        assert len(alerts) == 1
        assert alerts[0]["account_id"] == "ACC-HIGH"
        assert len(alerts[0]["tips"]) > 0

    # TC-08: Meter reading & consumption calculation
    def tc_08():
        m = Meter("MTR-101", "ACC-101", previous_reading=100.0)
        m.set_readings(100.0, 115.0)
        assert m.calculate_consumption() == 15.0

    # TC-09: Invalid meter reading rejection (backward/negative)
    def tc_09():
        m = Meter("MTR-102", "ACC-102", previous_reading=100.0)
        try:
            m.set_readings(100.0, 90.0)
            raise AssertionError("Expected ValueError on backward reading")
        except ValueError:
            pass

    # TC-10: Meter multiplier & 0-usage boundary
    def tc_10():
        m = Meter("MTR-103", "ACC-103", multiplier=2.0, previous_reading=50.0)
        m.set_readings(50.0, 50.0)
        assert m.calculate_consumption() == 0.0
        m.set_readings(50.0, 55.0)
        assert m.calculate_consumption() == 10.0

    # TC-11: Meter to_dict() & reading serialization
    def tc_11():
        m = Meter("MTR-104", "ACC-104", previous_reading=10.0)
        m.set_readings(10.0, 20.0)
        d = m.to_dict()
        assert d["meter_id"] == "MTR-104"
        assert d["current_reading"] == 20.0

    # TC-12: Tariff 0-usage minimum charge
    def tc_12():
        t = Tariff("TRF-RES", "Residential", "1/2 inch", minimum_charge=180.0)
        res = t.compute_charge(0.0)
        assert res["water_charge"] >= 180.0

    # TC-13: Tariff bracket boundaries
    def tc_13():
        t = Tariff("TRF-RES", "Residential", "1/2 inch", minimum_charge=180.0)
        r1 = t.compute_charge(10.0)
        r2 = t.compute_charge(25.0)
        assert r2["total_due"] > r1["total_due"]

    # TC-14: Rate-history snapshot preservation
    def tc_14():
        p = Payment("B001", "ACC-101", "2026-03", rate=18.5, amount_due=280.0)
        d = p.to_dict()
        assert d["rate"] == 18.5

    # TC-15: Partial payment & remaining balance
    def tc_15():
        p = Payment("B002", "ACC-101", "2026-03", rate=18.5, amount_due=500.0)
        applied, change = p.pay(200.0)
        assert applied == 200.0 and change == 0.0
        assert p.balance == 300.0
        assert p.status == "Partial"

    # TC-16: Full payment & change calculation
    def tc_16():
        p = Payment("B003", "ACC-101", "2026-03", rate=18.5, amount_due=280.0)
        applied, change = p.pay(300.0)
        assert applied == 280.0 and change == 20.0
        assert p.balance == 0.0
        assert p.status == "Paid"

    # TC-17: Invalid payment rejection (non-positive cash)
    def tc_17():
        p = Payment("B004", "ACC-101", "2026-03", rate=18.5, amount_due=280.0)
        try:
            p.pay(0.0)
            raise AssertionError("Expected ValueError on zero payment")
        except ValueError:
            pass

    # TC-18: DataStore CRUD & JSON persistence
    def tc_18():
        with tempfile.TemporaryDirectory() as tmpdir:
            jf = os.path.join(tmpdir, "test_cowd.json")
            s1 = DataStore(data_file=jf, auto_seed=True)
            s1.save_to_json()
            assert os.path.exists(jf)
            s2 = DataStore(data_file=jf, auto_seed=False)
            s2.load_from_json()
            assert len(s2.customers) == len(s1.customers)

    # TC-19: Innovation 2 Itemized Bill Receipt .txt export
    def tc_19():
        with tempfile.TemporaryDirectory() as tmpdir:
            out_txt = os.path.join(tmpdir, "receipt_B001.txt")
            bill = {
                "bill_id": "B001",
                "account_id": "ACC-101",
                "period": "2026-03",
                "consumption": 15.0,
                "water_charge": 235.0,
                "env_fee": 15.0,
                "vat": 30.0,
                "total_due": 280.0,
                "status": "Unpaid",
            }
            path = export_bill_receipt_txt(bill, out_txt)
            assert os.path.exists(path)
            with open(path, "r", encoding="utf-8") as fh:
                content = fh.read()
            assert "B001" in content and "ACC-101" in content

    # TC-20: Innovation 2 CSV UTF-8 exports
    def tc_20():
        with tempfile.TemporaryDirectory() as tmpdir:
            s = DataStore(auto_seed=True)
            e = ReportsInnovationEngine(s)
            c_csv = export_customers_csv(s.customers, os.path.join(tmpdir, "customers.csv"))
            b_csv = export_billing_summary_csv(s.bills, os.path.join(tmpdir, "bills.csv"))
            r_csv = export_report_summary_csv(
                e.compute_kpis(), e.compute_classification_summary(), os.path.join(tmpdir, "report.csv")
            )
            for p in (c_csv, b_csv, r_csv):
                assert os.path.exists(p)
                with open(p, "r", encoding="utf-8") as fh:
                    rows = list(csv.reader(fh))
                assert len(rows) >= 2

    tests = [
        ("TC-01", "Customer creation & Residential classification", tc_01),
        ("TC-02", "Commercial & Government classifications", tc_02),
        ("TC-03", "Customer to_dict() & private __ encapsulation", tc_03),
        ("TC-04", "Duplicate account ID rejection", tc_04),
        ("TC-05", "Dashboard KPI aggregations", tc_05),
        ("TC-06", "Classification-wise summary reconciliation", tc_06),
        ("TC-07", "Innovation 1 High-Consumption Alert & Tips", tc_07),
        ("TC-08", "Meter reading & consumption calculation", tc_08),
        ("TC-09", "Invalid meter reading rejection", tc_09),
        ("TC-10", "Meter multiplier & 0-usage boundary", tc_10),
        ("TC-11", "Meter to_dict() & reading history", tc_11),
        ("TC-12", "Tariff 0-usage minimum charge", tc_12),
        ("TC-13", "Tariff bracket boundaries", tc_13),
        ("TC-14", "Rate-history snapshot preservation", tc_14),
        ("TC-15", "Partial payment & remaining balance", tc_15),
        ("TC-16", "Full payment & change calculation", tc_16),
        ("TC-17", "Invalid payment rejection", tc_17),
        ("TC-18", "DataStore CRUD & JSON persistence", tc_18),
        ("TC-19", "Innovation 2 Itemized Receipt .txt export", tc_19),
        ("TC-20", "Innovation 2 CSV UTF-8 exports", tc_20),
    ]

    for tc_id, name, fn in tests:
        record(tc_id, name, fn)

    passed = sum(1 for _, _, st, _ in results if st == "PASS")
    total = len(results)
    print(f"\nSUMMARY: {passed}/{total} tests passed.")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(run_all_tests())
