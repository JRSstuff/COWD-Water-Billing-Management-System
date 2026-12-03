"""
customer_frame.py
CS 112 PIT - M06: Customer Management UI Frame
Author: Joelay Mae A. Ubaub
Academic simulation only - not an official utility billing system.
"""

import os
import sys
import tkinter as tk
from tkinter import messagebox, ttk

if __name__ == "__main__":
    # Allow standalone execution in Thonny or CLI
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from source.models.customer import Customer
from source.seed_data import get_seed_data


class CustomerFrame(tk.Frame):
    """Tkinter Frame for managing COWD customers (Add, Search, Edit, Deactivate/Delete)."""

    CLASSIFICATIONS = ("Residential", "Commercial", "Government/Institutional")

    def __init__(self, parent, customers=None, billed_accounts=None):
        super().__init__(parent, padx=12, pady=12)
        if customers is None or billed_accounts is None:
            seed = get_seed_data()
            self.customers = seed["customers"] if customers is None else customers
            self.billed_accounts = seed["billed_accounts"] if billed_accounts is None else billed_accounts
        else:
            self.customers = customers
            self.billed_accounts = set(billed_accounts)

        self._build_ui()
        self.refresh_table()

    def _build_ui(self) -> None:
        # Title
        tk.Label(
            self,
            text="COWD Customer Registry (M06)",
            font=("Segoe UI", 14, "bold"),
        ).pack(anchor="w", pady=(0, 8))

        # Search Bar
        search_frame = tk.Frame(self)
        search_frame.pack(fill="x", pady=(0, 8))
        tk.Label(search_frame, text="Search:").pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.refresh_table())
        tk.Entry(search_frame, textvariable=self.search_var, width=35).pack(
            side="left", padx=(6, 6)
        )
        tk.Button(
            search_frame,
            text="Clear",
            command=lambda: self.search_var.set(""),
        ).pack(side="left")

        # Form Frame
        form = tk.LabelFrame(self, text="Customer Details", padx=10, pady=8)
        form.pack(fill="x", pady=(0, 8))

        self.account_id_var = tk.StringVar()
        self.name_var = tk.StringVar()
        self.address_var = tk.StringVar()
        self.classification_var = tk.StringVar(value=self.CLASSIFICATIONS[0])
        self.business_type_var = tk.StringVar(value="N/A")
        self.active_var = tk.BooleanVar(value=True)

        tk.Label(form, text="Account ID:").grid(row=0, column=0, sticky="w", pady=2)
        self.account_entry = tk.Entry(form, textvariable=self.account_id_var, width=22)
        self.account_entry.grid(row=0, column=1, sticky="w", padx=(4, 14), pady=2)

        tk.Label(form, text="Name:").grid(row=0, column=2, sticky="w", pady=2)
        tk.Entry(form, textvariable=self.name_var, width=30).grid(
            row=0, column=3, sticky="w", padx=4, pady=2
        )

        tk.Label(form, text="Address:").grid(row=1, column=0, sticky="w", pady=2)
        tk.Entry(form, textvariable=self.address_var, width=58).grid(
            row=1, column=1, columnspan=3, sticky="we", padx=4, pady=2
        )

        tk.Label(form, text="Classification:").grid(row=2, column=0, sticky="w", pady=2)
        ttk.Combobox(
            form,
            textvariable=self.classification_var,
            values=self.CLASSIFICATIONS,
            state="readonly",
            width=22,
        ).grid(row=2, column=1, sticky="w", padx=(4, 14), pady=2)

        tk.Label(form, text="Business Type:").grid(row=2, column=2, sticky="w", pady=2)
        tk.Entry(form, textvariable=self.business_type_var, width=30).grid(
            row=2, column=3, sticky="w", padx=4, pady=2
        )

        tk.Checkbutton(form, text="Active Account", variable=self.active_var).grid(
            row=3, column=1, sticky="w", pady=4
        )

        # Action Buttons
        btn_frame = tk.Frame(self)
        btn_frame.pack(fill="x", pady=(0, 8))
        tk.Button(btn_frame, text="Add Customer", command=self.add_customer, width=14).pack(
            side="left", padx=(0, 6)
        )
        tk.Button(btn_frame, text="Update Selected", command=self.edit_customer, width=14).pack(
            side="left", padx=(0, 6)
        )
        tk.Button(
            btn_frame,
            text="Delete / Deactivate",
            command=self.delete_or_deactivate_customer,
            width=16,
        ).pack(side="left", padx=(0, 6))
        tk.Button(btn_frame, text="Clear Form", command=self.clear_form, width=12).pack(
            side="left"
        )

        # Treeview Table
        cols = ("account_id", "name", "address", "classification", "business_type", "status")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=11)
        headings = {
            "account_id": ("Account ID", 100),
            "name": ("Name", 160),
            "address": ("Address", 240),
            "classification": ("Classification", 145),
            "business_type": ("Business Type", 110),
            "status": ("Status", 80),
        }
        for col, (text, width) in headings.items():
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor="w")

        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

    def _find_by_account_id(self, account_id: str) -> Customer | None:
        target = account_id.strip().upper()
        for c in self.customers:
            if c.get_account_id().upper() == target:
                return c
        return None

    def add_customer(self) -> bool:
        """Add a new customer; rejects duplicate Account ID (TC-13)."""
        acc_id = self.account_id_var.get().strip()
        if self._find_by_account_id(acc_id) is not None:
            messagebox.showerror(
                "Duplicate Account ID (TC-13)",
                f"Account ID '{acc_id}' already exists. Please enter a unique Account ID.",
            )
            self.account_entry.focus_set()
            return False

        try:
            customer = Customer(
                account_id=acc_id,
                name=self.name_var.get(),
                address=self.address_var.get(),
                classification=self.classification_var.get(),
                business_type=self.business_type_var.get(),
                active=self.active_var.get(),
            )
        except ValueError as exc:
            messagebox.showerror("Validation Error", str(exc))
            return False

        self.customers.append(customer)
        self.refresh_table()
        self.clear_form()
        return True

    def edit_customer(self) -> bool:
        """Update the selected customer's details."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a customer to update.")
            return False

        orig_id = self.tree.item(selected[0], "values")[0]
        customer = self._find_by_account_id(orig_id)
        if customer is None:
            return False

        new_id = self.account_id_var.get().strip()
        if new_id.upper() != orig_id.upper() and self._find_by_account_id(new_id) is not None:
            messagebox.showerror(
                "Duplicate Account ID (TC-13)",
                f"Account ID '{new_id}' already exists.",
            )
            return False

        try:
            customer.set_account_id(new_id)
            customer.set_name(self.name_var.get())
            customer.set_address(self.address_var.get())
            customer.set_classification(self.classification_var.get())
            customer.set_business_type(self.business_type_var.get())
            customer.set_active(self.active_var.get())
        except ValueError as exc:
            messagebox.showerror("Validation Error", str(exc))
            return False

        self.refresh_table()
        return True

    def delete_or_deactivate_customer(self) -> str:
        """Deactivate billed accounts instead of deleting (TC-20); delete unbilled ones."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a customer.")
            return "none"

        acc_id = self.tree.item(selected[0], "values")[0]
        customer = self._find_by_account_id(acc_id)
        if customer is None:
            return "none"

        if acc_id in self.billed_accounts:
            customer.set_active(False)
            self.active_var.set(False)
            self.refresh_table()
            messagebox.showinfo(
                "Account Deactivated (TC-20)",
                f"Account '{acc_id}' has billing history and cannot be deleted.\n"
                "It has been marked as Inactive instead.",
            )
            return "deactivated"

        self.customers = [c for c in self.customers if c.get_account_id() != acc_id]
        self.refresh_table()
        self.clear_form()
        return "deleted"

    def refresh_table(self) -> None:
        query = self.search_var.get().strip().lower()
        for row in self.tree.get_children():
            self.tree.delete(row)

        for c in self.customers:
            status = "Active" if c.is_active() else "Inactive"
            haystack = " ".join(
                [
                    c.get_account_id(),
                    c.get_name(),
                    c.get_address(),
                    c.get_classification(),
                    c.get_business_type(),
                    status,
                ]
            ).lower()
            if query and query not in haystack:
                continue
            self.tree.insert(
                "",
                "end",
                values=(
                    c.get_account_id(),
                    c.get_name(),
                    c.get_address(),
                    c.get_classification(),
                    c.get_business_type(),
                    status,
                ),
            )

    def clear_form(self) -> None:
        self.account_id_var.set("")
        self.name_var.set("")
        self.address_var.set("")
        self.classification_var.set(self.CLASSIFICATIONS[0])
        self.business_type_var.set("N/A")
        self.active_var.set(True)

    def _on_select(self, _event) -> None:
        selected = self.tree.selection()
        if not selected:
            return
        acc_id = self.tree.item(selected[0], "values")[0]
        c = self._find_by_account_id(acc_id)
        if c is None:
            return
        self.account_id_var.set(c.get_account_id())
        self.name_var.set(c.get_name())
        self.address_var.set(c.get_address())
        self.classification_var.set(c.get_classification())
        self.business_type_var.set(c.get_business_type())
        self.active_var.set(c.is_active())


if __name__ == "__main__":
    root = tk.Tk()
    root.title("COWD Customer Registry — Standalone (M06)")
    root.geometry("900x540")
    frame = CustomerFrame(root)
    frame.pack(fill="both", expand=True)
    root.mainloop()
