"""
billing_frame.py
CS 112 PIT - M05: Billing & Itemized Computation UI
Author: Glyza R. Sabarket (Agent M05)
Academic simulation only - not an official utility billing system.
"""

from __future__ import annotations

import os
import sys
import tkinter as tk
from tkinter import messagebox, ttk

if __name__ == "__main__" and __package__ is None:
    _ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    if _ROOT not in sys.path:
        sys.path.insert(0, _ROOT)

from source.billing_helpers import (
    TARIFF_SCHEDULE,
    compute_consumption,
    compute_itemized_bill,
    format_php,
    has_duplicate_period_bill,
)
from source.ui.base_frame import BaseModuleFrame


class BillingFrame(BaseModuleFrame):
    """Pluggable and standalone Tkinter frame for COWD billing computation."""

    def __init__(self, parent, store=None, **kwargs):
        super().__init__(
            parent,
            store=store,
            title="Billing & Itemized Computation",
            subtitle="Compute tiered water charges, view bracket breakdown, and save bills",
            **kwargs,
        )
        self._standalone_bills: list[dict] = []
        self._last_computed: dict | None = None
        self._build_ui()

    def _get_bills_list(self) -> list:
        if isinstance(self.store, dict):
            return self.store.setdefault("bills", [])
        return self._standalone_bills

    def _build_ui(self):
        form = tk.LabelFrame(
            self.content,
            text="Bill Inputs",
            bg="#f8f9fa",
            padx=10,
            pady=10,
            font=("Arial", 10, "bold"),
        )
        form.pack(fill="x", pady=(0, 10))

        self.account_var = tk.StringVar(value="ACC-101")
        self.period_var = tk.StringVar(value="2026-12")
        self.class_var = tk.StringVar(value="Residential")
        self.prev_var = tk.StringVar(value="200")
        self.curr_var = tk.StringVar(value="245")

        fields = [
            ("Account ID:", self.account_var, 0, 0),
            ("Billing Period (YYYY-MM):", self.period_var, 0, 2),
            ("Previous Reading (m3):", self.prev_var, 1, 0),
            ("Current Reading (m3):", self.curr_var, 1, 2),
        ]
        for label_text, var, row, col in fields:
            tk.Label(form, text=label_text, bg="#f8f9fa", anchor="w").grid(
                row=row, column=col, sticky="w", padx=(0, 6), pady=4
            )
            tk.Entry(form, textvariable=var, width=20).grid(
                row=row, column=col + 1, sticky="w", padx=(0, 16), pady=4
            )

        tk.Label(form, text="Classification:", bg="#f8f9fa", anchor="w").grid(
            row=2, column=0, sticky="w", padx=(0, 6), pady=4
        )
        class_combo = ttk.Combobox(
            form,
            textvariable=self.class_var,
            values=list(TARIFF_SCHEDULE.keys()),
            state="readonly",
            width=24,
        )
        class_combo.grid(row=2, column=1, sticky="w", padx=(0, 16), pady=4)

        btn_frame = tk.Frame(form, bg="#f8f9fa")
        btn_frame.grid(row=2, column=2, columnspan=2, sticky="e", pady=4)

        tk.Button(
            btn_frame,
            text="Compute",
            command=self.on_compute,
            bg="#1f6feb",
            fg="white",
            width=11,
        ).pack(side="left", padx=4)
        tk.Button(
            btn_frame,
            text="Clear",
            command=self.on_clear,
            width=10,
        ).pack(side="left", padx=4)
        tk.Button(
            btn_frame,
            text="Save Bill",
            command=self.on_save_bill,
            bg="#2da44e",
            fg="white",
            width=11,
        ).pack(side="left", padx=4)

        breakdown_frame = tk.LabelFrame(
            self.content,
            text="Itemized Bracket Breakdown",
            bg="#f8f9fa",
            padx=10,
            pady=10,
            font=("Arial", 10, "bold"),
        )
        breakdown_frame.pack(fill="both", expand=True)

        columns = ("bracket", "m3", "rate", "amount")
        self.tree = ttk.Treeview(
            breakdown_frame, columns=columns, show="headings", height=6
        )
        self.tree.heading("bracket", text="Bracket")
        self.tree.heading("m3", text="Cubic Meters (m3)")
        self.tree.heading("rate", text="Rate (PHP)")
        self.tree.heading("amount", text="Amount (PHP)")

        self.tree.column("bracket", width=210, anchor="w")
        self.tree.column("m3", width=120, anchor="e")
        self.tree.column("rate", width=120, anchor="e")
        self.tree.column("amount", width=130, anchor="e")
        self.tree.pack(fill="both", expand=True)

        summary = tk.Frame(breakdown_frame, bg="#f8f9fa", pady=8)
        summary.pack(fill="x")

        self.consumption_lbl = tk.Label(
            summary, text="Consumption: 0.00 m3", bg="#f8f9fa", font=("Arial", 10)
        )
        self.consumption_lbl.pack(side="left", padx=(0, 18))

        self.basic_lbl = tk.Label(
            summary, text="Basic Charge: PHP 0.00", bg="#f8f9fa", font=("Arial", 10)
        )
        self.basic_lbl.pack(side="left", padx=(0, 18))

        self.env_lbl = tk.Label(
            summary, text="Env. Fee: PHP 0.00", bg="#f8f9fa", font=("Arial", 10)
        )
        self.env_lbl.pack(side="left", padx=(0, 18))

        self.total_lbl = tk.Label(
            summary,
            text="Total Due: PHP 0.00",
            bg="#f8f9fa",
            fg="#0a3069",
            font=("Arial", 11, "bold"),
        )
        self.total_lbl.pack(side="right")

    def on_compute(self):
        """Validate inputs, compute itemized bill, and populate breakdown table."""
        try:
            prev_val = float(self.prev_var.get().strip())
            curr_val = float(self.curr_var.get().strip())
            consumption = compute_consumption(prev_val, curr_val)
            result = compute_itemized_bill(self.class_var.get(), consumption)
        except ValueError as exc:
            messagebox.showerror("Input Error", str(exc), parent=self)
            return None

        self._last_computed = {
            "account_id": self.account_var.get().strip(),
            "period": self.period_var.get().strip(),
            "prev_reading": prev_val,
            "curr_reading": curr_val,
            **result,
        }

        for row in self.tree.get_children():
            self.tree.delete(row)

        for item in result["brackets"]:
            self.tree.insert(
                "",
                "end",
                values=(
                    item["label"],
                    f"{item['cubic_meters']:.2f}",
                    format_php(item["rate"]),
                    format_php(item["amount"]),
                ),
            )

        self.consumption_lbl.config(text=f"Consumption: {result['consumption_m3']:.2f} m3")
        self.basic_lbl.config(text=f"Basic Charge: {format_php(result['basic_charge'])}")
        self.env_lbl.config(text=f"Env. Fee: {format_php(result['env_fee'])}")
        self.total_lbl.config(text=f"Total Due: {format_php(result['total_due'])}")
        return self._last_computed

    def on_clear(self):
        """Reset input fields and clear the itemized breakdown."""
        self.prev_var.set("")
        self.curr_var.set("")
        self._last_computed = None
        for row in self.tree.get_children():
            self.tree.delete(row)
        self.consumption_lbl.config(text="Consumption: 0.00 m3")
        self.basic_lbl.config(text="Basic Charge: PHP 0.00")
        self.env_lbl.config(text="Env. Fee: PHP 0.00")
        self.total_lbl.config(text="Total Due: PHP 0.00")

    def on_save_bill(self):
        """Save the computed bill while preventing duplicate-period bills (TC-14)."""
        if self._last_computed is None:
            computed = self.on_compute()
            if computed is None:
                return False

        account_id = self.account_var.get().strip()
        period = self.period_var.get().strip()
        if not account_id or not period:
            messagebox.showerror(
                "Missing Information",
                "Account ID and Billing Period are required.",
                parent=self,
            )
            return False

        bills = self._get_bills_list()
        if has_duplicate_period_bill(bills, account_id, period):
            messagebox.showwarning(
                "Duplicate Bill Prevented (TC-14)",
                f"A bill for account {account_id} and period {period} already exists.",
                parent=self,
            )
            return False

        bill_id = f"B{len(bills) + 1:03d}"
        bill_record = {
            "bill_id": bill_id,
            "account_id": account_id,
            "period": period,
            "classification": self._last_computed["classification"],
            "consumption": self._last_computed["consumption_m3"],
            "water_charge": self._last_computed["basic_charge"],
            "env_fee": self._last_computed["env_fee"],
            "total_due": self._last_computed["total_due"],
            "status": "Unpaid",
        }
        bills.append(bill_record)
        messagebox.showinfo(
            "Bill Saved",
            f"Saved {bill_id} for {account_id} ({period}): {format_php(bill_record['total_due'])}",
            parent=self,
        )
        return True


if __name__ == "__main__":
    root = tk.Tk()
    root.title("COWD Billing Module (Standalone)")
    root.geometry("720x480")
    frame = BillingFrame(root)
    frame.pack(fill="both", expand=True)
    root.mainloop()
