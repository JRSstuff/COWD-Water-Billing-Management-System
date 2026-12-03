"""
dashboard_reports_frame.py
CS 112 PIT - M10: Dashboard, Reports & Innovation 1 UI Frame
Author: Agent M10 (Josh Vincent Rombines)
Academic simulation only – not an official utility billing system.
"""

import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox

# Ensure project root is on sys.path for standalone execution
_PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from source.ui.base_frame import BaseModuleFrame
from source.reports_innovation import ReportsInnovationEngine, CONSERVATION_TIPS


class DashboardReportsFrame(BaseModuleFrame):
    """Dashboard, Classification Reports & Innovation 1 (High-Consumption Alerts)."""

    def __init__(self, parent, store=None, **kwargs):
        super().__init__(
            parent,
            store=store,
            title="Dashboard & Reports (Innovation 1)",
            subtitle="KPI Overview, Classification Summary & High-Consumption Alerts",
            **kwargs,
        )
        self.engine = ReportsInnovationEngine(store=self.store)
        self._kpi_vars = {}
        self._abs_threshold_var = tk.StringVar(value="30.0")
        self._spike_threshold_var = tk.StringVar(value="30.0")

        self._build_ui()
        self.refresh()

    def _build_ui(self):
        # 1. KPI Cards Row
        kpi_frame = tk.Frame(self.content, bg=self.content["bg"])
        kpi_frame.pack(fill="x", pady=(0, 10))

        kpi_specs = [
            ("total_customers", "Total Customers", "#1f4e78"),
            ("total_consumption_m3", "Total Consumption (m³)", "#2e75b6"),
            ("total_billed_php", "Total Billed (PHP)", "#385723"),
            ("total_collected_php", "Total Collected (PHP)", "#548235"),
            ("outstanding_balance_php", "Outstanding (PHP)", "#c55a11"),
        ]

        for idx, (key, label, accent) in enumerate(kpi_specs):
            card = tk.Frame(kpi_frame, bg="#ffffff", bd=1, relief="solid", padx=10, pady=8)
            card.grid(row=0, column=idx, sticky="nsew", padx=4)
            kpi_frame.columnconfigure(idx, weight=1)

            tk.Label(card, text=label, font=("Arial", 9, "bold"), bg="#ffffff", fg="#555555").pack(anchor="w")
            var = tk.StringVar(value="0")
            self._kpi_vars[key] = var
            tk.Label(card, textvariable=var, font=("Arial", 14, "bold"), bg="#ffffff", fg=accent).pack(anchor="w", pady=(4, 0))

        # 2. Classification-wise Summary Table
        cls_group = tk.LabelFrame(
            self.content,
            text="Classification-wise Summary (Reconciled)",
            font=("Arial", 10, "bold"),
            bg=self.content["bg"],
            padx=8,
            pady=6,
        )
        cls_group.pack(fill="x", pady=(0, 10))

        cls_cols = ("classification", "customers", "consumption_m3", "billed_php", "collected_php", "outstanding_php")
        self._cls_tree = ttk.Treeview(cls_group, columns=cls_cols, show="headings", height=4)
        headings = {
            "classification": "Classification",
            "customers": "Customers",
            "consumption_m3": "Consumption (m³)",
            "billed_php": "Billed (PHP)",
            "collected_php": "Collected (PHP)",
            "outstanding_php": "Outstanding (PHP)",
        }
        for col in cls_cols:
            self._cls_tree.heading(col, text=headings[col])
            self._cls_tree.column(col, width=120, anchor="center" if col != "classification" else "w")
        self._cls_tree.pack(fill="x")

        # 3. Innovation 1: High-Consumption Alerts & Conservation Tips
        alert_group = tk.LabelFrame(
            self.content,
            text="Innovation 1: High-Consumption Alerts & Water Conservation Tips",
            font=("Arial", 10, "bold"),
            bg=self.content["bg"],
            padx=8,
            pady=6,
        )
        alert_group.pack(fill="both", expand=True)

        # Threshold Controls
        ctrl_bar = tk.Frame(alert_group, bg=self.content["bg"])
        ctrl_bar.pack(fill="x", pady=(0, 6))

        tk.Label(ctrl_bar, text="Max Threshold (m³):", bg=self.content["bg"]).pack(side="left")
        tk.Entry(ctrl_bar, textvariable=self._abs_threshold_var, width=7).pack(side="left", padx=(4, 12))

        tk.Label(ctrl_bar, text="Spike Threshold (%):", bg=self.content["bg"]).pack(side="left")
        tk.Entry(ctrl_bar, textvariable=self._spike_threshold_var, width=7).pack(side="left", padx=(4, 12))

        tk.Button(
            ctrl_bar,
            text="Apply & Refresh",
            command=self._apply_thresholds,
            bg="#1f4e78",
            fg="#ffffff",
            padx=10,
        ).pack(side="left")

        # Alerts Table
        alert_cols = ("account_id", "customer_name", "classification", "consumption_m3", "severity", "reason")
        self._alert_tree = ttk.Treeview(alert_group, columns=alert_cols, show="headings", height=5)
        alert_headings = {
            "account_id": "Account ID",
            "customer_name": "Customer",
            "classification": "Class",
            "consumption_m3": "Usage (m³)",
            "severity": "Severity",
            "reason": "Alert Reason",
        }
        for col in alert_cols:
            self._alert_tree.heading(col, text=alert_headings[col])
            width = 220 if col == "reason" else 100
            self._alert_tree.column(col, width=width, anchor="w" if col in ("customer_name", "reason") else "center")
        self._alert_tree.pack(fill="both", expand=True, pady=(0, 6))

        # Conservation Tips Box
        tips_frame = tk.Frame(alert_group, bg="#eef6fc", bd=1, relief="solid", padx=8, pady=6)
        tips_frame.pack(fill="x")
        tk.Label(
            tips_frame,
            text="Water Conservation & Leak-Check Tips:",
            font=("Arial", 9, "bold"),
            bg="#eef6fc",
            fg="#1f4e78",
        ).pack(anchor="w")
        for tip in CONSERVATION_TIPS[:4]:
            tk.Label(tips_frame, text=f"• {tip}", font=("Arial", 8), bg="#eef6fc", fg="#222222", anchor="w").pack(anchor="w")

    def _apply_thresholds(self):
        try:
            self.engine.absolute_threshold_m3 = float(self._abs_threshold_var.get())
            self.engine.spike_percent_threshold = float(self._spike_threshold_var.get())
        except ValueError as exc:
            messagebox.showerror("Invalid Threshold", str(exc))
            return
        self.refresh()

    def refresh(self):
        """Reloads KPIs, classification summary, and alerts from `self.store`."""
        self.engine.store = self.store
        kpis = self.engine.compute_kpis()

        self._kpi_vars["total_customers"].set(str(kpis["total_customers"]))
        self._kpi_vars["total_consumption_m3"].set(f"{kpis['total_consumption_m3']:,.2f}")
        self._kpi_vars["total_billed_php"].set(f"₱{kpis['total_billed_php']:,.2f}")
        self._kpi_vars["total_collected_php"].set(f"₱{kpis['total_collected_php']:,.2f}")
        self._kpi_vars["outstanding_balance_php"].set(f"₱{kpis['outstanding_balance_php']:,.2f}")

        for item in self._cls_tree.get_children():
            self._cls_tree.delete(item)
        for row in self.engine.compute_classification_summary():
            self._cls_tree.insert(
                "",
                "end",
                values=(
                    row["classification"],
                    row["customers"],
                    f"{row['consumption_m3']:,.2f}",
                    f"{row['billed_php']:,.2f}",
                    f"{row['collected_php']:,.2f}",
                    f"{row['outstanding_php']:,.2f}",
                ),
            )

        for item in self._alert_tree.get_children():
            self._alert_tree.delete(item)
        for alert in self.engine.detect_high_consumption_alerts():
            self._alert_tree.insert(
                "",
                "end",
                values=(
                    alert["account_id"],
                    alert["customer_name"],
                    alert["classification"],
                    f"{alert['consumption_m3']:,.2f}",
                    alert["severity"],
                    alert["reason"],
                ),
            )


if __name__ == "__main__":
    from source.data_store import DataStore

    root = tk.Tk()
    root.title("COWD - Dashboard & Reports (Standalone)")
    root.geometry("920x640")
    store = DataStore(auto_seed=True)
    frame = DashboardReportsFrame(root, store=store)
    frame.pack(fill="both", expand=True)
    root.mainloop()
