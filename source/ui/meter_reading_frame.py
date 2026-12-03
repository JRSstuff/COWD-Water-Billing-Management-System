"""
meter_reading_frame.py
CS 112 PIT - M08: Meter Specifications & Reading Validation Module
Author: Ryan G. Romero
Standalone runnable Tkinter screen in Thonny.
Academic simulation only - not an official utility billing system.
"""

import tkinter as tk
from tkinter import ttk, messagebox

try:
    from models.meter import Meter
    from utils.input_validation import (
        validate_readings,
        validate_multiplier,
        is_duplicate_meter_id,
        ERROR_CATALOG,
    )
except ImportError:
    try:
        from source.models.meter import Meter
        from source.utils.input_validation import (
            validate_readings,
            validate_multiplier,
            is_duplicate_meter_id,
            ERROR_CATALOG,
        )
    except ImportError:
        from meter import Meter
        from input_validation import (
            validate_readings,
            validate_multiplier,
            is_duplicate_meter_id,
            ERROR_CATALOG,
        )


class MeterReadingFrame(tk.Frame):
    """Tkinter Frame for Meter Specifications Assignment and Reading Validation."""

    def __init__(self, parent, data_store=None, shared_meters=None):
        super().__init__(parent, bg="#f0f0f0")
        self.data_store = data_store
        if self.data_store is not None:
            self.meters = self._load_from_store()
        elif shared_meters is not None:
            self.meters = shared_meters
        else:
            self.meters = self._seed_meters()
        self._build_ui()
        self._refresh_table()

    def _load_from_store(self) -> list:
        """Loads meters from DataStore, converting dicts to Meter objects if needed."""
        loaded = []
        for item in getattr(self.data_store, "meters", []):
            if isinstance(item, Meter):
                loaded.append(item)
            elif isinstance(item, dict):
                m = Meter(
                    meter_id=item.get("meter_id", ""),
                    account_id=item.get("account_id", ""),
                    utility_type=item.get("utility_type", "water"),
                    size_or_phase=item.get("size_or_phase", item.get("meter_size", "1/2 inch")),
                    multiplier=item.get("multiplier", 1.0),
                    previous_reading=item.get("previous_reading", item.get("prev_reading", 0.0)),
                )
                curr = item.get("current_reading", item.get("curr_reading", m.get_previous_reading()))
                if curr >= m.get_previous_reading():
                    m.set_readings(m.get_previous_reading(), curr)
                loaded.append(m)
        return loaded

    def refresh(self):
        """Reloads meters from DataStore when mounted in COWDApp."""
        if self.data_store is not None:
            self.meters = self._load_from_store()
        self._refresh_table()

    def _seed_meters(self) -> list:
        """Creates seed meters for standalone testing in Thonny."""
        m1 = Meter("MTR-101", "ACC-101", "water", "1/2 inch", 1.0, 100.0)
        m2 = Meter("MTR-202", "ACC-102", "electricity", "Single-Phase", 1.0, 1250.0)
        return [m1, m2]

    def _build_ui(self):
        # Title bar
        header = tk.Frame(self, bg="#e1e8f0", pady=6, padx=10)
        header.pack(fill="x")
        tk.Label(
            header,
            text="Meter Specifications & Reading Validation",
            font=("Arial", 12, "bold"),
            bg="#e1e8f0",
            fg="#111111",
        ).pack(side="left")
        tk.Label(
            header,
            text="Academic simulation only – not an official utility billing system.",
            font=("Arial", 8, "italic"),
            bg="#e1e8f0",
            fg="#444444",
        ).pack(side="right")

        # Section 1: Meter Specifications Form
        spec_frame = tk.LabelFrame(
            self,
            text="Assign / Update Meter Specifications",
            font=("Arial", 9),
            bg="#f0f0f0",
            padx=10,
            pady=8,
        )
        spec_frame.pack(fill="x", padx=12, pady=(8, 4))

        tk.Label(spec_frame, text="Meter ID:", bg="#f0f0f0").grid(row=0, column=0, sticky="w", padx=4, pady=3)
        self.meter_id_var = tk.StringVar(value="MTR-101")
        tk.Entry(spec_frame, textvariable=self.meter_id_var, width=14).grid(row=0, column=1, padx=4, pady=3)

        tk.Label(spec_frame, text="Account:", bg="#f0f0f0").grid(row=0, column=2, sticky="w", padx=4, pady=3)
        self.account_id_var = tk.StringVar(value="ACC-101")
        tk.Entry(spec_frame, textvariable=self.account_id_var, width=14).grid(row=0, column=3, padx=4, pady=3)

        tk.Label(spec_frame, text="Utility:", bg="#f0f0f0").grid(row=0, column=4, sticky="w", padx=4, pady=3)
        self.utility_var = tk.StringVar(value="water")
        utility_cb = ttk.Combobox(
            spec_frame,
            textvariable=self.utility_var,
            values=["water", "electricity"],
            state="readonly",
            width=12,
        )
        utility_cb.grid(row=0, column=5, padx=4, pady=3)
        utility_cb.bind("<<ComboboxSelected>>", self._on_utility_change)

        tk.Label(spec_frame, text="Size / Phase:", bg="#f0f0f0").grid(row=1, column=0, sticky="w", padx=4, pady=3)
        self.spec_var = tk.StringVar(value="1/2 inch")
        self.spec_cb = ttk.Combobox(
            spec_frame,
            textvariable=self.spec_var,
            values=list(Meter.VALID_WATER_SIZES),
            width=14,
        )
        self.spec_cb.grid(row=1, column=1, padx=4, pady=3)

        tk.Label(spec_frame, text="Multiplier:", bg="#f0f0f0").grid(row=1, column=2, sticky="w", padx=4, pady=3)
        self.mult_var = tk.StringVar(value="1.0")
        self.mult_entry = tk.Entry(spec_frame, textvariable=self.mult_var, width=14)
        self.mult_entry.grid(row=1, column=3, padx=4, pady=3)

        tk.Button(
            spec_frame,
            text="Save Meter",
            width=12,
            command=self._save_meter,
        ).grid(row=1, column=5, padx=4, pady=3, sticky="e")

        # Section 2: Meter Reading & Validation Form
        read_frame = tk.LabelFrame(
            self,
            text="Enter Meter Readings",
            font=("Arial", 9),
            bg="#f0f0f0",
            padx=10,
            pady=8,
        )
        read_frame.pack(fill="x", padx=12, pady=4)

        tk.Label(read_frame, text="Select Meter:", bg="#f0f0f0").grid(row=0, column=0, sticky="w", padx=4, pady=3)
        self.selected_meter_var = tk.StringVar(value="MTR-101")
        self.meter_select_cb = ttk.Combobox(
            read_frame,
            textvariable=self.selected_meter_var,
            state="readonly",
            width=14,
        )
        self.meter_select_cb.grid(row=0, column=1, padx=4, pady=3)
        self.meter_select_cb.bind("<<ComboboxSelected>>", self._on_meter_selected)

        tk.Label(read_frame, text="Previous:", bg="#f0f0f0").grid(row=0, column=2, sticky="w", padx=4, pady=3)
        self.prev_var = tk.StringVar(value="100")
        tk.Entry(read_frame, textvariable=self.prev_var, width=12).grid(row=0, column=3, padx=4, pady=3)

        tk.Label(read_frame, text="Current:", bg="#f0f0f0").grid(row=0, column=4, sticky="w", padx=4, pady=3)
        self.curr_var = tk.StringVar(value="145")
        tk.Entry(read_frame, textvariable=self.curr_var, width=12).grid(row=0, column=5, padx=4, pady=3)

        tk.Button(
            read_frame,
            text="Validate & Compute",
            width=16,
            command=self._validate_and_compute,
        ).grid(row=0, column=6, padx=6, pady=3)

        tk.Button(
            read_frame,
            text="Clear",
            width=8,
            command=self._clear_readings,
        ).grid(row=0, column=7, padx=2, pady=3)

        self.result_var = tk.StringVar(
            value="Previous: 100.0 | Current: 100.0 | Multiplier: 1.0 | Consumption: 0.00 m³"
        )
        tk.Label(
            read_frame,
            textvariable=self.result_var,
            font=("Arial", 9, "bold"),
            bg="#f0f0f0",
            fg="#1e293b",
        ).grid(row=1, column=0, columnspan=8, sticky="w", padx=4, pady=(6, 2))

        # Section 3: Stored Meters & Readings Table
        table_frame = tk.Frame(self, bg="#f0f0f0", padx=12, pady=6)
        table_frame.pack(fill="both", expand=True)

        columns = ("meter_id", "account", "utility", "spec", "mult", "prev", "curr", "consumption", "unit")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=8)
        headers = {
            "meter_id": "Meter ID",
            "account": "Account",
            "utility": "Utility",
            "spec": "Size / Phase",
            "mult": "Mult.",
            "prev": "Previous",
            "curr": "Current",
            "consumption": "Consumption",
            "unit": "Unit",
        }
        widths = {
            "meter_id": 85,
            "account": 85,
            "utility": 80,
            "spec": 100,
            "mult": 55,
            "prev": 80,
            "curr": 80,
            "consumption": 95,
            "unit": 55,
        }
        for col in columns:
            self.tree.heading(col, text=headers[col])
            self.tree.column(col, width=widths[col], anchor="center")

        self.tree.pack(fill="both", expand=True)

    def _on_utility_change(self, _event=None):
        util = self.utility_var.get()
        if util == "water":
            self.spec_cb["values"] = list(Meter.VALID_WATER_SIZES)
            self.spec_var.set("1/2 inch")
            self.mult_var.set("1.0")
        else:
            self.spec_cb["values"] = list(Meter.VALID_ELECTRIC_PHASES)
            self.spec_var.set("Single-Phase")

    def _on_meter_selected(self, _event=None):
        target_id = self.selected_meter_var.get()
        for m in self.meters:
            if m.get_meter_id() == target_id:
                self.prev_var.set(str(m.get_previous_reading()))
                self.curr_var.set(str(m.get_current_reading()))
                break

    def _save_meter(self):
        meter_id = self.meter_id_var.get().strip()
        account_id = self.account_id_var.get().strip()
        utility = self.utility_var.get().strip()
        spec = self.spec_var.get().strip()

        if not meter_id or not account_id:
            messagebox.showerror("Meter Validation", ERROR_CATALOG["ERR_BLANK_METER_ID"])
            return

        if is_duplicate_meter_id(meter_id, self.meters):
            messagebox.showerror("Meter Validation", ERROR_CATALOG["ERR_DUPLICATE_METER"])
            return

        try:
            mult = validate_multiplier(self.mult_var.get(), utility)
            new_meter = Meter(meter_id, account_id, utility, spec, mult, 0.0)
            self.meters.append(new_meter)
            if self.data_store is not None:
                self.data_store.meters = self.meters
                if hasattr(self.data_store, "save_data"):
                    self.data_store.save_data()
            self.selected_meter_var.set(new_meter.get_meter_id())
            self.prev_var.set("0.0")
            self.curr_var.set("0.0")
            self._refresh_table()
            messagebox.showinfo("Meter Saved", f"Meter {meter_id} assigned to {account_id}.")
        except ValueError as err:
            messagebox.showerror("Meter Validation", str(err))

    def _validate_and_compute(self):
        target_id = self.selected_meter_var.get().strip()
        target_meter = None
        for m in self.meters:
            if m.get_meter_id() == target_id:
                target_meter = m
                break

        if target_meter is None:
            messagebox.showerror("Reading Validation", "Please select a valid Meter ID.")
            return

        try:
            prev_val, curr_val = validate_readings(self.prev_var.get(), self.curr_var.get())
            target_meter.set_readings(prev_val, curr_val)
            if self.data_store is not None:
                self.data_store.meters = self.meters
                if hasattr(self.data_store, "save_data"):
                    self.data_store.save_data()
            consumption = target_meter.calculate_consumption()
            unit = target_meter.get_unit()
            self.result_var.set(
                f"Previous: {prev_val:.2f} | Current: {curr_val:.2f} | "
                f"Multiplier: {target_meter.get_multiplier():.2f} | "
                f"Consumption: {consumption:.2f} {unit}"
            )
            self._refresh_table()
        except ValueError as err:
            messagebox.showerror("Reading Validation", str(err))

    def _clear_readings(self):
        self.prev_var.set("")
        self.curr_var.set("")
        self.result_var.set("Inputs cleared. Ready for new meter reading.")

    def _refresh_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        meter_ids = []
        for m in self.meters:
            meter_ids.append(m.get_meter_id())
            self.tree.insert(
                "",
                "end",
                values=(
                    m.get_meter_id(),
                    m.get_account_id(),
                    m.get_utility_type().capitalize(),
                    m.get_size_or_phase(),
                    f"{m.get_multiplier():.2f}",
                    f"{m.get_previous_reading():.2f}",
                    f"{m.get_current_reading():.2f}",
                    f"{m.calculate_consumption():.2f}",
                    m.get_unit(),
                ),
            )
        self.meter_select_cb["values"] = meter_ids


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Meter Specifications & Reading Validation (Solo Test - M08)")
    root.geometry("760x430")
    app = MeterReadingFrame(root)
    app.pack(fill="both", expand=True)
    root.mainloop()