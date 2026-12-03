"""
reports_innovation.py
CS 112 PIT - M10: Dashboard, Reports & Innovation 1 (High-Consumption Alert & Conservation Tips)
Author: Agent M10 (Josh Vincent Rombines)
Academic simulation only – not an official utility billing system.
"""

CONSERVATION_TIPS = [
    "Check toilet flappers and tank valves for silent leaks using food coloring.",
    "Inspect exposed pipes, faucets, and outdoor hose bibs for dripping or moisture.",
    "Install low-flow aerators on kitchen and bathroom faucets to cut flow by 30%.",
    "Run washing machines and dishwashers only with full loads.",
    "Water gardens early in the morning or late evening to minimize evaporation.",
    "Monitor your water meter overnight when no appliances are running to detect hidden leaks.",
]


def _get_field(item, field_name, default=None):
    """Extracts a field value uniformly from a dict or an OOP model instance."""
    if isinstance(item, dict):
        return item.get(field_name, default)
    if hasattr(item, field_name):
        attr = getattr(item, field_name)
        return attr() if callable(attr) else attr
    getter_name = f"get_{field_name}"
    if hasattr(item, getter_name):
        return getattr(item, getter_name)()
    return default


class ReportsInnovationEngine:
    """Computes KPI aggregations, classification summaries, and Innovation 1 alerts."""

    def __init__(self, store=None, absolute_threshold_m3=30.0, spike_percent_threshold=30.0):
        self.__store = store
        self.__absolute_threshold_m3 = float(absolute_threshold_m3)
        self.__spike_percent_threshold = float(spike_percent_threshold)

    @property
    def store(self):
        return self.__store

    @store.setter
    def store(self, value):
        self.__store = value

    @property
    def absolute_threshold_m3(self):
        return self.__absolute_threshold_m3

    @absolute_threshold_m3.setter
    def absolute_threshold_m3(self, value):
        val = float(value)
        if val < 0:
            raise ValueError("Absolute threshold (m3) cannot be negative.")
        self.__absolute_threshold_m3 = val

    @property
    def spike_percent_threshold(self):
        return self.__spike_percent_threshold

    @spike_percent_threshold.setter
    def spike_percent_threshold(self, value):
        val = float(value)
        if val < 0:
            raise ValueError("Spike percent threshold cannot be negative.")
        self.__spike_percent_threshold = val

    def _build_customer_lookup(self):
        """Maps account_id -> customer record using a for loop."""
        lookup = {}
        if self.__store is None:
            return lookup
        for cust in self.__store.customers:
            acc_id = _get_field(cust, "account_id")
            if acc_id is not None:
                lookup[acc_id] = cust
        return lookup

    def _build_payment_collected_by_bill(self):
        """Maps bill_id -> total collected amount from payment records using a for loop."""
        collected_map = {}
        if self.__store is None:
            return collected_map
        for pmt in self.__store.payments:
            bill_id = _get_field(pmt, "bill_id")
            if bill_id is None:
                continue
            history = _get_field(pmt, "history", []) or []
            paid_from_history = 0.0
            for entry in history:
                if isinstance(entry, dict):
                    paid_from_history += float(entry.get("applied", entry.get("amount", 0.0)) or 0.0)
                elif isinstance(entry, (int, float)):
                    paid_from_history += float(entry)
            if paid_from_history > 0:
                collected_map[bill_id] = collected_map.get(bill_id, 0.0) + paid_from_history
            else:
                amt = _get_field(pmt, "amount_paid")
                if amt is not None:
                    collected_map[bill_id] = collected_map.get(bill_id, 0.0) + float(amt)
        return collected_map

    def compute_kpis(self):
        """Computes overall KPI totals using explicit for loops."""
        if self.__store is None:
            return {
                "total_customers": 0,
                "total_consumption_m3": 0.0,
                "total_billed_php": 0.0,
                "total_collected_php": 0.0,
                "outstanding_balance_php": 0.0,
            }

        total_customers = 0
        for _ in self.__store.customers:
            total_customers += 1

        total_consumption = 0.0
        for meter in self.__store.meters:
            if hasattr(meter, "get_consumption") and callable(meter.get_consumption):
                cons = float(meter.get_consumption() or 0.0)
            else:
                prev_r = float(_get_field(meter, "prev_reading", 0.0) or 0.0)
                curr_r = float(_get_field(meter, "curr_reading", 0.0) or 0.0)
                mult = float(_get_field(meter, "multiplier", 1.0) or 1.0)
                cons = max(0.0, (curr_r - prev_r) * mult)
            total_consumption += cons

        # If meters are empty, fall back to bill consumption
        if total_consumption == 0.0 and self.__store.bills:
            for bill in self.__store.bills:
                total_consumption += float(_get_field(bill, "consumption", 0.0) or 0.0)

        payment_map = self._build_payment_collected_by_bill()
        total_billed = 0.0
        total_collected = 0.0

        for bill in self.__store.bills:
            bill_id = _get_field(bill, "bill_id")
            total_due = float(_get_field(bill, "total_due", 0.0) or 0.0)
            status = str(_get_field(bill, "status", "Unpaid") or "Unpaid")
            total_billed += total_due

            if bill_id in payment_map:
                paid = min(total_due, payment_map[bill_id])
            elif status == "Paid":
                paid = total_due
            else:
                paid = 0.0
            total_collected += paid

        outstanding_balance = max(0.0, total_billed - total_collected)

        return {
            "total_customers": total_customers,
            "total_consumption_m3": round(total_consumption, 2),
            "total_billed_php": round(total_billed, 2),
            "total_collected_php": round(total_collected, 2),
            "outstanding_balance_php": round(outstanding_balance, 2),
        }

    def compute_classification_summary(self):
        """Computes classification-wise totals reconciled with stored records."""
        summary = {}
        for cls_name in ("Residential", "Commercial", "Government"):
            summary[cls_name] = {
                "classification": cls_name,
                "customers": 0,
                "consumption_m3": 0.0,
                "billed_php": 0.0,
                "collected_php": 0.0,
                "outstanding_php": 0.0,
            }

        if self.__store is None:
            return list(summary.values())

        cust_lookup = self._build_customer_lookup()
        payment_map = self._build_payment_collected_by_bill()

        for cust in self.__store.customers:
            cls_name = _get_field(cust, "classification", "Residential") or "Residential"
            if cls_name not in summary:
                summary[cls_name] = {
                    "classification": cls_name,
                    "customers": 0,
                    "consumption_m3": 0.0,
                    "billed_php": 0.0,
                    "collected_php": 0.0,
                    "outstanding_php": 0.0,
                }
            summary[cls_name]["customers"] += 1

        for meter in self.__store.meters:
            acc_id = _get_field(meter, "account_id")
            cust = cust_lookup.get(acc_id)
            cls_name = _get_field(cust, "classification", "Residential") if cust else "Residential"
            if cls_name not in summary:
                summary[cls_name] = {
                    "classification": cls_name,
                    "customers": 0,
                    "consumption_m3": 0.0,
                    "billed_php": 0.0,
                    "collected_php": 0.0,
                    "outstanding_php": 0.0,
                }
            if hasattr(meter, "get_consumption") and callable(meter.get_consumption):
                cons = float(meter.get_consumption() or 0.0)
            else:
                prev_r = float(_get_field(meter, "prev_reading", 0.0) or 0.0)
                curr_r = float(_get_field(meter, "curr_reading", 0.0) or 0.0)
                mult = float(_get_field(meter, "multiplier", 1.0) or 1.0)
                cons = max(0.0, (curr_r - prev_r) * mult)
            summary[cls_name]["consumption_m3"] += cons

        for bill in self.__store.bills:
            acc_id = _get_field(bill, "account_id")
            cust = cust_lookup.get(acc_id)
            cls_name = _get_field(cust, "classification", "Residential") if cust else "Residential"
            if cls_name not in summary:
                summary[cls_name] = {
                    "classification": cls_name,
                    "customers": 0,
                    "consumption_m3": 0.0,
                    "billed_php": 0.0,
                    "collected_php": 0.0,
                    "outstanding_php": 0.0,
                }
            bill_id = _get_field(bill, "bill_id")
            total_due = float(_get_field(bill, "total_due", 0.0) or 0.0)
            status = str(_get_field(bill, "status", "Unpaid") or "Unpaid")
            if bill_id in payment_map:
                paid = min(total_due, payment_map[bill_id])
            elif status == "Paid":
                paid = total_due
            else:
                paid = 0.0

            summary[cls_name]["billed_php"] += total_due
            summary[cls_name]["collected_php"] += paid

        result = []
        for row in summary.values():
            row["consumption_m3"] = round(row["consumption_m3"], 2)
            row["billed_php"] = round(row["billed_php"], 2)
            row["collected_php"] = round(row["collected_php"], 2)
            row["outstanding_php"] = round(max(0.0, row["billed_php"] - row["collected_php"]), 2)
            result.append(row)
        return result

    def detect_high_consumption_alerts(self):
        """Innovation 1: Flags accounts exceeding absolute or spike thresholds."""
        alerts = []
        if self.__store is None:
            return alerts

        cust_lookup = self._build_customer_lookup()

        # Compute average consumption across meters for baseline comparison
        cons_list = []
        for meter in self.__store.meters:
            if hasattr(meter, "get_consumption") and callable(meter.get_consumption):
                cons = float(meter.get_consumption() or 0.0)
            else:
                prev_r = float(_get_field(meter, "prev_reading", 0.0) or 0.0)
                curr_r = float(_get_field(meter, "curr_reading", 0.0) or 0.0)
                mult = float(_get_field(meter, "multiplier", 1.0) or 1.0)
                cons = max(0.0, (curr_r - prev_r) * mult)
            cons_list.append((meter, cons))

        avg_cons = 0.0
        if cons_list:
            total_c = 0.0
            for _, c in cons_list:
                total_c += c
            avg_cons = total_c / len(cons_list)

        spike_multiplier = 1.0 + (self.__spike_percent_threshold / 100.0)

        for meter, cons in cons_list:
            acc_id = _get_field(meter, "account_id", "UNKNOWN")
            cust = cust_lookup.get(acc_id)
            cust_name = _get_field(cust, "name", acc_id) if cust else acc_id
            cls_name = _get_field(cust, "classification", "Residential") if cust else "Residential"

            # Check reading history for previous consumption if available
            history = _get_field(meter, "reading_history", []) or []
            baseline = avg_cons
            if len(history) >= 2:
                prev_entry = history[-2]
                if isinstance(prev_entry, dict) and "consumption" in prev_entry:
                    baseline = float(prev_entry["consumption"] or avg_cons)

            reasons = []
            if cons > self.__absolute_threshold_m3:
                reasons.append(f"Exceeds {self.__absolute_threshold_m3:.1f} m³")
            if baseline > 0 and cons > baseline * spike_multiplier:
                pct_over = ((cons - baseline) / baseline) * 100.0
                reasons.append(f"+{pct_over:.1f}% above baseline ({baseline:.1f} m³)")

            if reasons:
                severity = "HIGH" if cons > self.__absolute_threshold_m3 * 1.5 else "WARNING"
                alerts.append({
                    "account_id": acc_id,
                    "customer_name": cust_name,
                    "classification": cls_name,
                    "consumption_m3": round(cons, 2),
                    "baseline_m3": round(baseline, 2),
                    "severity": severity,
                    "reason": "; ".join(reasons),
                    "tips": CONSERVATION_TIPS[:3],
                })

        return alerts

    def to_dict(self):
        return {
            "absolute_threshold_m3": self.__absolute_threshold_m3,
            "spike_percent_threshold": self.__spike_percent_threshold,
            "kpis": self.compute_kpis(),
            "classification_summary": self.compute_classification_summary(),
            "alerts": self.detect_high_consumption_alerts(),
        }
