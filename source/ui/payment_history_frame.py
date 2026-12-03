"""
payment_history_frame.py
CS 112 PIT - M09: Payments & Billing History UI Module
Author: James Matthew G. Uba (M09)
Academic simulation only – not an official utility billing system.
"""

import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox

# Ensure `source/` is on sys.path for both direct Thonny execution and package imports
_UI_DIR = os.path.dirname(os.path.abspath(__file__))
_SOURCE_DIR = os.path.dirname(_UI_DIR)
if _SOURCE_DIR not in sys.path:
    sys.path.insert(0, _SOURCE_DIR)

from models.payment import Payment
from ui.base_frame import BaseModuleFrame


class PaymentHistoryFrame(BaseModuleFrame):
    """Tkinter frame for processing bill payments and filtering payment history."""

    COLS = ("Date", "Bill", "Account", "Period", "Rate", "Paid", "Change", "Balance", "Status")

    def __init__(self, parent, store=None, bills=None):
        super().__init__(
            parent,
            store=store,
            title="Payments & Billing History",
            subtitle="Process cash payments, compute change, and filter payment history",
        )
        self.bills = {}
        if bills is not None:
            self.bills = {b.bill_id: b for b in bills}

        self.acc = tk.StringVar()
        self.per = tk.StringVar()

        # --- payment box ---
        top = tk.LabelFrame(self.content, text="Pay a bill", bg=self.content["bg"])
        top.pack(fill="x", padx=8, pady=6)
        self.bill = ttk.Combobox(top, values=list(self.bills), state="readonly", width=12)
        self.cash = tk.Entry(top, width=14)
        self.out = tk.Label(top, text="Select a bill and enter cash.", anchor="w", bg=self.content["bg"])
        for i, w in enumerate((
            tk.Label(top, text="Bill:", bg=self.content["bg"]),
            self.bill,
            tk.Label(top, text="Cash:", bg=self.content["bg"]),
            self.cash,
            tk.Button(top, text="Pay", command=self.pay),
        )):
            w.grid(row=0, column=i, padx=4, pady=4)
        self.out.grid(row=1, column=0, columnspan=5, sticky="w", padx=4, pady=(0, 4))
        self.bill.bind("<<ComboboxSelected>>", self._on_bill_selected)

        # --- history filters + table ---
        flt = tk.LabelFrame(self.content, text="History filter", bg=self.content["bg"])
        flt.pack(fill="x", padx=8, pady=(0, 6))
        for i, (t, v) in enumerate((("Account:", self.acc), ("Period:", self.per))):
            tk.Label(flt, text=t, bg=self.content["bg"]).grid(row=0, column=i * 2, padx=4, pady=4)
            tk.Entry(flt, textvariable=v, width=14).grid(row=0, column=i * 2 + 1, padx=4, pady=4)
            v.trace_add("write", lambda *a: self.refresh_table())

        self.tree = ttk.Treeview(self.content, columns=self.COLS, show="headings", height=12)
        for c in self.COLS:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=90)
        self.tree.pack(fill="both", expand=True, padx=8, pady=6)

        self.refresh()

    def _on_bill_selected(self, _event=None):
        bill_id = self.bill.get()
        if bill_id in self.bills:
            b = self.bills[bill_id]
            self.out.config(text=f"Balance: {b.balance:,.2f} ({b.status})")

    def _sync_from_store(self):
        """Load bills and existing payment ledgers from DataStore if available."""
        if self.store is None:
            return

        # Index existing Payment objects in store.payments by bill_id
        for p in getattr(self.store, "payments", []):
            if isinstance(p, Payment) and p.bill_id not in self.bills:
                self.bills[p.bill_id] = p
            elif isinstance(p, dict) and p.get("bill_id") and p["bill_id"] not in self.bills:
                self.bills[p["bill_id"]] = Payment.from_dict(p)

        # Ensure every bill in store.bills has a corresponding Payment ledger
        for raw_bill in getattr(self.store, "bills", []):
            if isinstance(raw_bill, dict):
                bid = raw_bill.get("bill_id")
                acc = raw_bill.get("account_id", raw_bill.get("account", ""))
                per = raw_bill.get("period", "")
                due = raw_bill.get("total_due", raw_bill.get("amount_due", 0.0))
                rate = raw_bill.get("rate", 12.5)
            else:
                bid = getattr(raw_bill, "bill_id", None)
                acc = getattr(raw_bill, "account_id", getattr(raw_bill, "account", ""))
                per = getattr(raw_bill, "period", "")
                due = getattr(raw_bill, "total_due", getattr(raw_bill, "amount_due", 0.0))
                rate = getattr(raw_bill, "rate", 12.5)

            if bid and bid not in self.bills:
                self.bills[bid] = Payment(bid, acc, per, rate, due)

        self.bill["values"] = list(self.bills.keys())

    def pay(self):
        try:
            b = self.bills[self.bill.get()]
            paid, change = b.pay(float(self.cash.get()))
            self.out.config(
                text=f"Paid {paid:,.2f} | Change {change:,.2f} | Balance {b.balance:,.2f} | {b.status}"
            )
            self._persist_payment(b, paid, change)
            self.refresh_table()
        except KeyError:
            messagebox.showerror("Payment", "Select a bill first.")
        except ValueError as e:
            msg = str(e)
            messagebox.showerror(
                "Payment",
                msg if ("Bill" in msg or "Payment" in msg) else "Enter a valid cash amount.",
            )

    def _persist_payment(self, payment_obj, paid, change):
        """Sync payment ledger, bill status, and audit log back to DataStore."""
        if self.store is None:
            return

        if payment_obj not in self.store.payments:
            self.store.payments.append(payment_obj)

        for raw_bill in getattr(self.store, "bills", []):
            bid = raw_bill.get("bill_id") if isinstance(raw_bill, dict) else getattr(raw_bill, "bill_id", None)
            if bid == payment_obj.bill_id:
                if isinstance(raw_bill, dict):
                    raw_bill["status"] = payment_obj.status
                elif hasattr(raw_bill, "status"):
                    try:
                        raw_bill.status = payment_obj.status
                    except AttributeError:
                        pass
                break

        if hasattr(self.store, "log_event"):
            self.store.log_event(
                "PAYMENT_RECORDED",
                f"Bill {payment_obj.bill_id}: paid {paid:,.2f}, change {change:,.2f}, "
                f"balance {payment_obj.balance:,.2f} ({payment_obj.status}).",
            )

    def refresh_table(self):
        self.tree.delete(*self.tree.get_children())
        acc_filter = self.acc.get().lower()
        per_filter = self.per.get().lower()
        for b in self.bills.values():
            if acc_filter in b.account.lower() and per_filter in b.period.lower():
                for row in b.history:
                    self.tree.insert("", "end", values=row)

    def refresh(self):
        """Reload bills from DataStore and refresh the history table."""
        self._sync_from_store()
        self.refresh_table()


if __name__ == "__main__":  # solo run in Thonny
    root = tk.Tk()
    root.title("Payments & Billing History")
    root.geometry("860x480")
    seed_bills = [
        Payment("B001", "ACC-101", "2026-10", 12.5, 1000.00),
        Payment("B002", "ACC-102", "2026-10", 9.75, 400.00),
        Payment("B003", "ACC-101", "2026-11", 12.5, 650.00),
    ]
    PaymentHistoryFrame(root, bills=seed_bills).pack(fill="both", expand=True)
    root.mainloop()
