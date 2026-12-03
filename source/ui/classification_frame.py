"""
classification_frame.py
CS 112 PIT - M04: Official Tariffs & Classification UI
Author: Agent M04
Academic simulation only – not an official utility billing system.
"""

import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox

# Ensure `source/` is on sys.path for standalone execution
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_SOURCE_DIR = os.path.dirname(_THIS_DIR)
if _SOURCE_DIR not in sys.path:
    sys.path.insert(0, _SOURCE_DIR)

from classification_rules import (
    ClassificationRule,
    VALID_CLASSIFICATIONS,
    NON_BUSINESS_CLASSIFICATIONS,
    VALID_METER_SIZES,
    CONSUMPTION_BRACKETS,
)
from ui.base_frame import BaseModuleFrame


class ClassificationFrame(BaseModuleFrame):
    """Standalone-runnable Tkinter frame for COWD Classification, Business Type
    validation, documented Tariff lookup, and Rate-Snapshot (TC-01 & TC-18).
    """

    def __init__(self, parent, store=None, **kwargs):
        super().__init__(
            parent,
            store=store,
            title="Official Tariffs & Classification (M04)",
            subtitle="COWD / LWUA Classification Lookup, Business Type Validation & Rate Snapshot",
            **kwargs,
        )
        self._build_ui()
        self._on_classification_change()

    def _build_ui(self):
        form = tk.LabelFrame(self.content, text="Account Classification & Meter", padx=10, pady=8, bg="#f0f0f0")
        form.pack(fill="x", pady=(0, 8))

        tk.Label(form, text="Classification:", bg="#f0f0f0").grid(row=0, column=0, sticky="w", padx=4, pady=4)
        self.class_var = tk.StringVar(value=VALID_CLASSIFICATIONS[0])
        self.class_combo = ttk.Combobox(
            form, textvariable=self.class_var, values=VALID_CLASSIFICATIONS, state="readonly", width=24
        )
        self.class_combo.grid(row=0, column=1, sticky="w", padx=4, pady=4)
        self.class_combo.bind("<<ComboboxSelected>>", lambda _e: self._on_classification_change())

        tk.Label(form, text="Business Type:", bg="#f0f0f0").grid(row=0, column=2, sticky="w", padx=4, pady=4)
        self.biz_var = tk.StringVar(value="N/A")
        self.biz_entry = tk.Entry(form, textvariable=self.biz_var, width=24)
        self.biz_entry.grid(row=0, column=3, sticky="w", padx=4, pady=4)

        tk.Label(form, text="Meter Size:", bg="#f0f0f0").grid(row=1, column=0, sticky="w", padx=4, pady=4)
        self.meter_var = tk.StringVar(value=VALID_METER_SIZES[0])
        self.meter_combo = ttk.Combobox(
            form, textvariable=self.meter_var, values=VALID_METER_SIZES, state="readonly", width=12
        )
        self.meter_combo.grid(row=1, column=1, sticky="w", padx=4, pady=4)
        self.meter_combo.bind("<<ComboboxSelected>>", lambda _e: self._lookup_tariff())

        self.senior_var = tk.BooleanVar(value=False)
        self.senior_chk = tk.Checkbutton(
            form, text="Registered Senior Citizen (RA 9994)", variable=self.senior_var, bg="#f0f0f0"
        )
        self.senior_chk.grid(row=1, column=2, columnspan=2, sticky="w", padx=4, pady=4)

        btn_row = tk.Frame(form, bg="#f0f0f0")
        btn_row.grid(row=2, column=0, columnspan=4, sticky="w", pady=(6, 2))
        tk.Button(btn_row, text="Lookup Tariff (TC-01)", command=self._lookup_tariff).pack(side="left", padx=4)
        tk.Button(btn_row, text="Capture Rate Snapshot (TC-18)", command=self._capture_snapshot).pack(side="left", padx=4)

        # Output display
        out_frame = tk.LabelFrame(self.content, text="Tariff Schedule & Rate Snapshot Output", padx=10, pady=8, bg="#f0f0f0")
        out_frame.pack(fill="both", expand=True)

        self.output_text = tk.Text(out_frame, height=16, width=78, font=("Consolas", 9), state="disabled")
        self.output_text.pack(fill="both", expand=True)

    def _on_classification_change(self):
        cls = self.class_var.get()
        if cls in NON_BUSINESS_CLASSIFICATIONS:
            self.biz_var.set("N/A")
            self.biz_entry.config(state="disabled")
        else:
            self.biz_entry.config(state="normal")
            if self.biz_var.get().strip().upper() == "N/A":
                self.biz_var.set("Retail")
        self._lookup_tariff()

    def _build_rule(self):
        return ClassificationRule(
            classification=self.class_var.get(),
            business_type=self.biz_var.get(),
            meter_size=self.meter_var.get(),
            is_senior_citizen=self.senior_var.get(),
        )

    def _write_output(self, text):
        self.output_text.config(state="normal")
        self.output_text.delete("1.0", tk.END)
        self.output_text.insert("1.0", text)
        self.output_text.config(state="disabled")

    def _lookup_tariff(self):
        try:
            rule = self._build_rule()
        except ValueError as exc:
            messagebox.showerror("Validation Error", str(exc))
            return

        sched = rule.get_tariff_schedule()
        senior_info = rule.check_senior_discount(25.0)
        lines = [
            f"Classification : {rule.classification}",
            f"Business Type  : {rule.business_type} (does NOT auto-override tariff)",
            f"Meter Size     : {rule.meter_size}",
            f"Effective Date : {sched['effective_date']}",
            f"Status         : {sched['modeled_status']}",
            f"Source         : {sched['source']}",
            "-" * 60,
            "Progressive Brackets (m³):",
        ]
        for b in CONSUMPTION_BRACKETS:
            val = sched.get(b)
            disp = f"PHP {val:.2f}" if val is not None else "Not Modeled"
            lines.append(f"  {b:>6} m³ : {disp}")
        lines.append("-" * 60)
        lines.append(f"Senior Discount (25 m³ sample): {senior_info['reason']}")
        self._write_output("\n".join(lines))

    def _capture_snapshot(self):
        try:
            rule = self._build_rule()
        except ValueError as exc:
            messagebox.showerror("Validation Error", str(exc))
            return

        snap = rule.create_rate_snapshot()
        lines = ["=== IMMUTABLE RATE SNAPSHOT (TC-18) ==="]
        for k, v in snap.items():
            lines.append(f"{k}: {v}")
        self._write_output("\n".join(lines))


if __name__ == "__main__":
    root = tk.Tk()
    root.title("COWD - Classification & Tariffs (Standalone)")
    root.geometry("720x480")
    frame = ClassificationFrame(root)
    frame.pack(fill="both", expand=True)
    root.mainloop()
