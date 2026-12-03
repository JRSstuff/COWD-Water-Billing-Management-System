"""
main_launcher.py
CS 112 PIT - M01: Single Entry Point, Seed Loader & Module Integrator
Author: Danlord Farell A. Soriano (M01)
Academic simulation only – not an official utility billing system.
"""

import inspect
import os
import sys
import tkinter as tk

# Ensure both project root and `source/` are on sys.path for Thonny, CLI, and PyInstaller execution
if getattr(sys, "frozen", False):
    _SOURCE_DIR = getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    _PROJECT_ROOT = os.path.dirname(sys.executable)
else:
    _SOURCE_DIR = os.path.dirname(os.path.abspath(__file__))
    _PROJECT_ROOT = os.path.dirname(_SOURCE_DIR)

for _path in (_PROJECT_ROOT, _SOURCE_DIR):
    if _path not in sys.path:
        sys.path.insert(0, _path)

from data_store import DataStore
from seed_data import get_seed_data
from ui.app import COWDApp
from ui.billing_frame import BillingFrame
from ui.classification_frame import ClassificationFrame
from ui.customer_frame import CustomerFrame
from ui.dashboard_reports_frame import DashboardReportsFrame
from ui.help_about import HelpAboutModal
from ui.meter_reading_frame import MeterReadingFrame
from ui.payment_history_frame import PaymentHistoryFrame
from ui.tariff_frame import TariffFrame

DISCLAIMER_TEXT = "Academic simulation only – not an official utility billing system."


def load_seeded_store() -> DataStore:
    """Create a DataStore populated with default tariffs and seed_data.py records."""
    store = DataStore(auto_seed=True)
    seed = get_seed_data()

    if seed.get("customers"):
        store.customers = list(seed["customers"])
    if seed.get("meters"):
        store.meters = list(seed["meters"])
    if seed.get("bills"):
        store.bills = list(seed["bills"])
    if seed.get("payments"):
        store.payments = list(seed["payments"])

    return store


def _add_disclaimer_banner(app: COWDApp) -> None:
    """Display the academic simulation disclaimer banner at the top of the window."""
    banner = tk.Label(
        app,
        text=DISCLAIMER_TEXT,
        font=("Arial", 9, "bold"),
        bg="#fef3c7",
        fg="#92400e",
        pady=4,
    )
    banner.pack(side="top", fill="x", before=app.sidebar)


def _mount_help_about_button(app: COWDApp) -> None:
    """Add a quick-launch button for the M12 HelpAboutModal in the Help/About frame."""
    help_frame = app.frames.get("Help/About")
    if help_frame is None:
        return
    target = getattr(help_frame, "content", help_frame)
    tk.Button(
        target,
        text="Open Detailed Help & About (M12)",
        font=("Arial", 10, "bold"),
        bg="#2563eb",
        fg="#ffffff",
        padx=12,
        pady=6,
        cursor="hand2",
        command=lambda: HelpAboutModal(app),
    ).pack(anchor="w", padx=10, pady=(0, 12))


def _instantiate_frame(frame_cls, parent, store: DataStore):
    """Instantiate a UI frame matching its __init__ parameter names."""
    params = inspect.signature(frame_cls.__init__).parameters
    if "store" in params:
        return frame_cls(parent, store=store)
    if "data_store" in params:
        return frame_cls(parent, data_store=store)
    if "customers" in params:
        return frame_cls(parent, customers=store.customers)
    return frame_cls(parent)


def build_app(store: DataStore | None = None) -> COWDApp:
    """Initialize COWDApp, mount all M04-M10 & M12 frames, and return the app."""
    active_store = store if store is not None else load_seeded_store()
    app = COWDApp(store=active_store)
    _add_disclaimer_banner(app)

    module_specs = [
        ("Dashboard", DashboardReportsFrame),
        ("Customers", CustomerFrame),
        ("Classification", ClassificationFrame),
        ("Tariffs", TariffFrame),
        ("Meters & Readings", MeterReadingFrame),
        ("Billing", BillingFrame),
        ("Payments & History", PaymentHistoryFrame),
        ("Reports", DashboardReportsFrame),
    ]

    for nav_name, frame_cls in module_specs:
        frame = _instantiate_frame(frame_cls, app.container, app.store)
        app.register_module(nav_name, frame)

    _mount_help_about_button(app)
    app.select_tab("Dashboard")
    return app


def main() -> None:
    """Launch the COWD Water Billing & Management System GUI."""
    app = build_app()
    app.mainloop()


if __name__ == "__main__":
    main()
