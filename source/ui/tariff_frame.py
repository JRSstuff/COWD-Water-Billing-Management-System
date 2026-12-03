"""
tariff_frame.py
CS 112 PIT - M07: Tariff Management UI Frame
Author: Kirby Brian O. Suarez
Academic simulation only - not an official utility billing system.
"""

import json
import os
import sys
import tkinter as tk
from tkinter import messagebox, ttk

# Ensure project root is on sys.path for standalone execution
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_PROJECT_ROOT = os.path.abspath(os.path.join(_THIS_DIR, "..", ".."))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from source.models.tariff import Tariff

try:
    from source.utils.data_store import DataStore
except ImportError:
    class DataStore:  # type: ignore[no-redef]
        """Standalone fallback DataStore when data_store.py is not yet present."""

        def __init__(self):
            self.tariffs = [
                Tariff(
                    tariff_id="TRF-RES-01",
                    classification="Residential",
                    meter_size="1/2 inch",
                    effective_period="2026-Q1",
                    minimum_charge=180.0,
                    environmental_fee=15.0,
                    vat_rate=0.12,
                ),
                Tariff(
                    tariff_id="TRF-COM-01",
                    classification="Commercial",
                    meter_size="1/2 inch",
                    effective_period="2026-Q1",
                    minimum_charge=360.0,
                    tier_rates=[
                        {"min_m3": 0, "max_m3": 10, "rate_per_m3": 0.0},
                        {"min_m3": 11, "max_m3": 20, "rate_per_m3": 32.0},
                        {"min_m3": 21, "max_m3": 30, "rate_per_m3": 38.0},
                        {"min_m3": 31, "max_m3": None, "rate_per_m3": 45.0},
                    ],
                    environmental_fee=25.0,
                    vat_rate=0.12,
                ),
            ]

        def save_data(self) -> None:
            pass


class TariffFrame(ttk.Frame):
    """Tkinter frame for viewing, adding, and updating approved COWD tariff schedules."""

    def __init__(self, parent, data_store=None, **kwargs):
        super().__init__(parent, padding=12, **kwargs)
        self.data_store = data_store if data_store is not None else DataStore()
        self._build_ui()
        self.refresh_table()

    def _build_ui(self) -> None:
        header = ttk.Label(
            self,
            text="COWD Tariff Schedule Management",
            font=("Segoe UI", 14, "bold"),
        )
        header.pack(anchor="w", pady=(0, 8))

        # --- Table ---
        columns = ("tariff_id", "classification", "meter_size", "period", "min_charge", "env_fee", "vat")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=7)
        headings = {
            "tariff_id": "Tariff ID",
            "classification": "Classification",
            "meter_size": "Meter Size",
            "period": "Effective Period",
            "min_charge": "Min Charge (PHP)",
            "env_fee": "Env Fee (PHP)",
            "vat": "VAT",
        }
        for col, text in headings.items():
            self.tree.heading(col, text=text)
            self.tree.column(col, width=110, anchor="center")
        self.tree.pack(fill="x", pady=(0, 10))
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        # --- Form ---
        form = ttk.LabelFrame(self, text="Tariff Details", padding=10)
        form.pack(fill="x", pady=(0, 10))

        self.var_id = tk.StringVar()
        self.var_class = tk.StringVar(value="Residential")
        self.var_size = tk.StringVar(value="1/2 inch")
        self.var_period = tk.StringVar(value="2026-Q1")
        self.var_min = tk.StringVar(value="180.00")
        self.var_env = tk.StringVar(value="15.00")
        self.var_vat = tk.StringVar(value="0.12")

        fields = [
            ("Tariff ID:", ttk.Entry(form, textvariable=self.var_id, width=22)),
            ("Classification:", ttk.Combobox(form, textvariable=self.var_class, values=Tariff.VALID_CLASSIFICATIONS, state="readonly", width=20)),
            ("Meter Size:", ttk.Combobox(form, textvariable=self.var_size, values=Tariff.VALID_METER_SIZES, state="readonly", width=20)),
            ("Effective Period:", ttk.Entry(form, textvariable=self.var_period, width=22)),
            ("Minimum Charge:", ttk.Entry(form, textvariable=self.var_min, width=22)),
            ("Environmental Fee:", ttk.Entry(form, textvariable=self.var_env, width=22)),
            ("VAT Rate (0-1):", ttk.Entry(form, textvariable=self.var_vat, width=22)),
        ]
        for idx, (label, widget) in enumerate(fields):
            r, c = divmod(idx, 2)
            ttk.Label(form, text=label).grid(row=r, column=c * 2, sticky="w", padx=4, pady=3)
            widget.grid(row=r, column=c * 2 + 1, sticky="w", padx=4, pady=3)

        ttk.Label(form, text="Tier Brackets (JSON):").grid(row=4, column=0, sticky="nw", padx=4, pady=3)
        self.txt_tiers = tk.Text(form, height=4, width=62, font=("Consolas", 9))
        self.txt_tiers.grid(row=4, column=1, columnspan=3, sticky="we", padx=4, pady=3)
        self.txt_tiers.insert(
            "1.0",
            json.dumps(
                [
                    {"min_m3": 0, "max_m3": 10, "rate_per_m3": 0.0},
                    {"min_m3": 11, "max_m3": 20, "rate_per_m3": 20.5},
                    {"min_m3": 21, "max_m3": None, "rate_per_m3": 24.0},
                ]
            ),
        )

        # --- Buttons ---
        btn_row = ttk.Frame(self)
        btn_row.pack(fill="x")
        ttk.Button(btn_row, text="Add Tariff", command=self.add_tariff).pack(side="left", padx=(0, 6))
        ttk.Button(btn_row, text="Update Selected", command=self.update_tariff).pack(side="left", padx=(0, 6))
        ttk.Button(btn_row, text="Refresh", command=self.refresh_table).pack(side="left")

    def refresh_table(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        tariffs = getattr(self.data_store, "tariffs", [])
        for t in tariffs:
            self.tree.insert(
                "",
                "end",
                values=(
                    t.get_tariff_id(),
                    t.get_classification(),
                    t.get_meter_size(),
                    t.get_effective_period(),
                    f"{t.get_minimum_charge():.2f}",
                    f"{t.get_environmental_fee():.2f}",
                    f"{t.get_vat_rate() * 100:.0f}%",
                ),
            )

    def _on_select(self, _event=None) -> None:
        sel = self.tree.selection()
        if not sel:
            return
        tariff_id = self.tree.item(sel[0], "values")[0]
        for t in getattr(self.data_store, "tariffs", []):
            if t.get_tariff_id() == tariff_id:
                self.var_id.set(t.get_tariff_id())
                self.var_class.set(t.get_classification())
                self.var_size.set(t.get_meter_size())
                self.var_period.set(t.get_effective_period())
                self.var_min.set(f"{t.get_minimum_charge():.2f}")
                self.var_env.set(f"{t.get_environmental_fee():.2f}")
                self.var_vat.set(f"{t.get_vat_rate():.2f}")
                self.txt_tiers.delete("1.0", tk.END)
                self.txt_tiers.insert("1.0", json.dumps(t.get_tier_rates()))
                break

    def _parse_form(self) -> Tariff:
        tiers = json.loads(self.txt_tiers.get("1.0", tk.END).strip())
        return Tariff(
            tariff_id=self.var_id.get(),
            classification=self.var_class.get(),
            meter_size=self.var_size.get(),
            effective_period=self.var_period.get(),
            minimum_charge=float(self.var_min.get()),
            tier_rates=tiers,
            environmental_fee=float(self.var_env.get()),
            vat_rate=float(self.var_vat.get()),
        )

    def add_tariff(self) -> None:
        try:
            tariff = self._parse_form()
            tariffs = getattr(self.data_store, "tariffs", [])
            if any(t.get_tariff_id() == tariff.get_tariff_id() for t in tariffs):
                raise ValueError(f"Tariff ID '{tariff.get_tariff_id()}' already exists.")
            tariffs.append(tariff)
            if hasattr(self.data_store, "save_data"):
                self.data_store.save_data()
            self.refresh_table()
            messagebox.showinfo("Success", f"Added tariff {tariff.get_tariff_id()}.")
        except Exception as exc:
            messagebox.showerror("Validation Error", str(exc))

    def update_tariff(self) -> None:
        try:
            updated = self._parse_form()
            tariffs = getattr(self.data_store, "tariffs", [])
            for idx, t in enumerate(tariffs):
                if t.get_tariff_id() == updated.get_tariff_id():
                    tariffs[idx] = updated
                    if hasattr(self.data_store, "save_data"):
                        self.data_store.save_data()
                    self.refresh_table()
                    messagebox.showinfo("Success", f"Updated tariff {updated.get_tariff_id()}.")
                    return
            raise ValueError(f"Tariff ID '{updated.get_tariff_id()}' not found.")
        except Exception as exc:
            messagebox.showerror("Validation Error", str(exc))


if __name__ == "__main__":
    root = tk.Tk()
    root.title("COWD - Tariff Management (Standalone)")
    root.geometry("820x520")
    frame = TariffFrame(root)
    frame.pack(fill="both", expand=True)
    root.mainloop()
