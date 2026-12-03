"""
exporter.py
CS 112 PIT - M11: Innovation 2 (Itemized Receipt .txt & Summary .csv Exporter)
Authors: Justine Roy P. Salvador & Josh Vincent Rombines (Agent M11)
Academic simulation only - not an official utility billing system.
"""

from __future__ import annotations

import csv
import os
import sys
from datetime import datetime
from typing import Any, Iterable, Optional


def _get_field(item: Any, field_name: str, default: Any = None) -> Any:
    """Extracts a field value uniformly from a dict or an OOP model instance."""
    if item is None:
        return default
    if isinstance(item, dict):
        return item.get(field_name, default)
    if hasattr(item, field_name):
        attr = getattr(item, field_name)
        return attr() if callable(attr) else attr
    getter_name = f"get_{field_name}"
    if hasattr(item, getter_name):
        return getattr(item, getter_name)()
    return default


def _ensure_parent_dir(output_path: str) -> str:
    """Ensures the parent directory of output_path exists and returns normalized path."""
    if not output_path or not str(output_path).strip():
        raise ValueError("Output path cannot be empty.")
    if not os.path.isabs(output_path) and getattr(sys, "frozen", False):
        abs_path = os.path.abspath(os.path.join(os.path.dirname(sys.executable), output_path))
    else:
        abs_path = os.path.abspath(output_path)
    parent = os.path.dirname(abs_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    return abs_path


def _fmt_money(value: Any) -> str:
    """Formats a numeric value as PHP currency."""
    try:
        return f"PHP {float(value):,.2f}"
    except (TypeError, ValueError):
        return "PHP 0.00"


def export_bill_receipt_txt(
    bill: Any,
    output_path: str,
    customer: Optional[Any] = None,
    meter: Optional[Any] = None,
    itemized: Optional[dict[str, Any]] = None,
) -> str:
    """Exports an itemized water bill receipt to a UTF-8 .txt file.

    Args:
        bill: Bill dictionary or Billing model instance.
        output_path: Destination .txt file path.
        customer: Optional Customer instance or dict for extra account details.
        meter: Optional Meter instance or dict for meter reading details.
        itemized: Optional itemized breakdown dict (e.g. from compute_itemized_bill).

    Returns:
        Absolute path to the written .txt receipt file.
    """
    if bill is None:
        raise ValueError("Bill data is required to export a receipt.")

    abs_path = _ensure_parent_dir(output_path)

    bill_id = _get_field(bill, "bill_id", "N/A")
    account_id = _get_field(bill, "account_id") or _get_field(bill, "account", "N/A")
    period = _get_field(bill, "period", "N/A")
    due_date = _get_field(bill, "due_date", "N/A")
    status = _get_field(bill, "status", "Unpaid")

    cust_name = _get_field(customer, "name") or _get_field(bill, "customer_name", "N/A")
    cust_addr = _get_field(customer, "address") or _get_field(bill, "address", "N/A")
    classification = (
        _get_field(itemized, "classification")
        or _get_field(bill, "classification")
        or _get_field(customer, "classification", "Residential")
    )

    meter_id = _get_field(meter, "meter_id") or _get_field(bill, "meter_id", "N/A")
    prev_rdg = _get_field(meter, "previous_reading")
    curr_rdg = _get_field(meter, "current_reading")
    consumption = _get_field(bill, "consumption_m3")
    if consumption is None:
        consumption = _get_field(bill, "consumption", 0.0)

    basic_charge = _get_field(itemized, "basic_charge")
    if basic_charge is None:
        basic_charge = _get_field(bill, "water_charge") or _get_field(bill, "basic_charge", 0.0)

    env_fee = _get_field(itemized, "env_fee")
    if env_fee is None:
        env_fee = _get_field(bill, "env_fee", 0.0)

    vat = _get_field(bill, "vat", 0.0)
    total_due = _get_field(itemized, "total_due")
    if total_due is None:
        total_due = _get_field(bill, "total_due") or _get_field(bill, "amount_due", 0.0)

    brackets = _get_field(itemized, "brackets") or _get_field(bill, "brackets") or []

    lines = [
        "=" * 60,
        "        CAGAYAN DE ORO WATER DISTRICT (COWD)",
        "              ITEMIZED WATER BILL RECEIPT",
        "   [Academic Simulation Only - Not Official Utility Bill]",
        "=" * 60,
        f"Bill ID        : {bill_id}",
        f"Account ID     : {account_id}",
        f"Customer Name  : {cust_name}",
        f"Address        : {cust_addr}",
        f"Classification : {classification}",
        f"Billing Period : {period}",
        f"Due Date       : {due_date}",
        f"Status         : {status}",
        "-" * 60,
        f"Meter ID       : {meter_id}",
    ]

    if prev_rdg is not None and curr_rdg is not None:
        lines.append(f"Prev Reading   : {float(prev_rdg):.2f} m3")
        lines.append(f"Curr Reading   : {float(curr_rdg):.2f} m3")

    lines.append(f"Consumption    : {float(consumption or 0.0):.2f} m3")
    lines.append("-" * 60)
    lines.append("ITEMIZED CHARGES:")

    if brackets:
        for b in brackets:
            label = b.get("label", "Tier")
            used = float(b.get("cubic_meters", 0.0))
            amt = float(b.get("amount", 0.0))
            lines.append(f"  {label:<28} {used:>6.2f} m3   {_fmt_money(amt):>14}")
    else:
        lines.append(f"  {'Water / Basic Charge':<28} {'':>9}   {_fmt_money(basic_charge):>14}")

    lines.extend(
        [
            "-" * 60,
            f"Basic Water Charge : {_fmt_money(basic_charge)}",
            f"Environmental Fee  : {_fmt_money(env_fee)}",
            f"VAT                : {_fmt_money(vat)}",
            "=" * 60,
            f"TOTAL AMOUNT DUE   : {_fmt_money(total_due)}",
            "=" * 60,
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        ]
    )

    with open(abs_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    return abs_path


def export_customers_csv(customers: Iterable[Any], output_path: str) -> str:
    """Exports customer records to a UTF-8 CSV file."""
    abs_path = _ensure_parent_dir(output_path)
    headers = ["account_id", "name", "address", "classification", "business_type", "active"]

    with open(abs_path, "w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(headers)
        for cust in customers:
            active_val = _get_field(cust, "active")
            if active_val is None and hasattr(cust, "is_active"):
                active_val = cust.is_active()
            writer.writerow(
                [
                    _get_field(cust, "account_id", ""),
                    _get_field(cust, "name", ""),
                    _get_field(cust, "address", ""),
                    _get_field(cust, "classification", ""),
                    _get_field(cust, "business_type", "N/A"),
                    bool(active_val) if active_val is not None else True,
                ]
            )

    return abs_path


def export_billing_summary_csv(bills: Iterable[Any], output_path: str) -> str:
    """Exports billing summary records to a UTF-8 CSV file."""
    abs_path = _ensure_parent_dir(output_path)
    headers = [
        "bill_id",
        "account_id",
        "meter_id",
        "period",
        "classification",
        "consumption_m3",
        "basic_charge",
        "env_fee",
        "vat",
        "total_due",
        "status",
        "due_date",
    ]

    with open(abs_path, "w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(headers)
        for bill in bills:
            account_id = _get_field(bill, "account_id") or _get_field(bill, "account", "")
            consumption = _get_field(bill, "consumption_m3")
            if consumption is None:
                consumption = _get_field(bill, "consumption", 0.0)
            basic_charge = _get_field(bill, "basic_charge")
            if basic_charge is None:
                basic_charge = _get_field(bill, "water_charge", 0.0)
            total_due = _get_field(bill, "total_due")
            if total_due is None:
                total_due = _get_field(bill, "amount_due", 0.0)

            writer.writerow(
                [
                    _get_field(bill, "bill_id", ""),
                    account_id,
                    _get_field(bill, "meter_id", ""),
                    _get_field(bill, "period", ""),
                    _get_field(bill, "classification", ""),
                    f"{float(consumption or 0.0):.2f}",
                    f"{float(basic_charge or 0.0):.2f}",
                    f"{float(_get_field(bill, 'env_fee', 0.0) or 0.0):.2f}",
                    f"{float(_get_field(bill, 'vat', 0.0) or 0.0):.2f}",
                    f"{float(total_due or 0.0):.2f}",
                    _get_field(bill, "status", "Unpaid"),
                    _get_field(bill, "due_date", ""),
                ]
            )

    return abs_path


def export_payments_csv(payments: Iterable[Any], output_path: str) -> str:
    """Exports payment ledger records to a UTF-8 CSV file."""
    abs_path = _ensure_parent_dir(output_path)
    headers = ["bill_id", "account", "period", "rate", "amount_due", "balance", "status", "transactions"]

    with open(abs_path, "w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(headers)
        for pmt in payments:
            history = _get_field(pmt, "history", []) or []
            writer.writerow(
                [
                    _get_field(pmt, "bill_id", ""),
                    _get_field(pmt, "account") or _get_field(pmt, "account_id", ""),
                    _get_field(pmt, "period", ""),
                    f"{float(_get_field(pmt, 'rate', 0.0) or 0.0):.2f}",
                    f"{float(_get_field(pmt, 'amount_due', 0.0) or 0.0):.2f}",
                    f"{float(_get_field(pmt, 'balance', 0.0) or 0.0):.2f}",
                    _get_field(pmt, "status", "Unpaid"),
                    len(history),
                ]
            )

    return abs_path


def export_report_summary_csv(
    kpis: dict[str, Any],
    classification_rows: Iterable[dict[str, Any]],
    output_path: str,
) -> str:
    """Exports dashboard KPIs and classification breakdown to a UTF-8 CSV file."""
    abs_path = _ensure_parent_dir(output_path)

    with open(abs_path, "w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["SECTION", "METRIC_OR_CLASS", "VALUE_OR_CUSTOMERS", "CONSUMPTION_M3", "BILLED_PHP", "COLLECTED_PHP"])
        writer.writerow(["KPI", "total_customers", kpis.get("total_customers", 0), "", "", ""])
        writer.writerow(["KPI", "total_consumption_m3", f"{float(kpis.get('total_consumption_m3', 0.0)):.2f}", "", "", ""])
        writer.writerow(["KPI", "total_billed_php", f"{float(kpis.get('total_billed_php', 0.0)):.2f}", "", "", ""])
        writer.writerow(["KPI", "total_collected_php", f"{float(kpis.get('total_collected_php', 0.0)):.2f}", "", "", ""])
        writer.writerow(["KPI", "outstanding_balance_php", f"{float(kpis.get('outstanding_balance_php', 0.0)):.2f}", "", "", ""])

        for row in classification_rows:
            writer.writerow(
                [
                    "CLASSIFICATION",
                    row.get("classification", ""),
                    row.get("customers", 0),
                    f"{float(row.get('consumption_m3', 0.0)):.2f}",
                    f"{float(row.get('billed_php', 0.0)):.2f}",
                    f"{float(row.get('collected_php', 0.0)):.2f}",
                ]
            )

    return abs_path
