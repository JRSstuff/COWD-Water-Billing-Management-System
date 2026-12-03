"""
help_about.py
CS 112 PIT - M12: Help & About Modal
Authors: Joelay Mae A. Ubaub & Glyza R. Sabarket
Academic simulation only - not an official utility billing system.
"""

import tkinter as tk
from tkinter import scrolledtext


HELP_TEXT = """COWD WATER BILLING & MANAGEMENT SYSTEM — USER GUIDE
===================================================

DISCLAIMER:
Academic simulation only – not an official utility billing system.

1. SYSTEM OVERVIEW
This application simulates the Cagayan de Oro Water District (COWD)
customer registry, meter reading validation, tiered water billing,
payment processing, and statement reporting.

2. QUICK USER GUIDE
- Customer Registry (M06):
  Add, search, edit, or deactivate/delete customer accounts.
  * Duplicate Account IDs are rejected (TC-13).
  * Accounts with existing bills cannot be deleted; they are
    deactivated instead to preserve billing history (TC-20).
- Meter Reading & Validation (M08):
  Record previous/current meter readings and compute consumption (m³).
- Billing & Tariff Engine (M03/M04):
  Computes tiered water charges across 0–10, 11–20, 21–30, 31–40,
  and 41+ m³ brackets plus fixed Environmental Fee.
- Payments & History (M09):
  Processes full/partial payments and calculates change.

3. PHP 2-DECIMAL ROUNDING RULE
All monetary values in Philippine Pesos (PHP / ₱) are rounded to
exactly two (2) decimal places using standard half-up / currency
precision (e.g., ₱218.40, ₱1,000.00).

4. COWD DATA SOURCES & REFERENCES
- Cagayan de Oro Water District (COWD) Official Portal:
  https://www.cowd.gov.ph (Current Water Rates & Meter Calculator)
- Local Water Utilities Administration (LWUA) Tariff Framework:
  Standard progressive block structure (0–10, 11–20, 21–30, 31–40,
  41+ m³) and classification categories (Residential, Commercial,
  Government/Institutional).
- Republic Act No. 9994 (Expanded Senior Citizens Act of 2010),
  IRR Art. 12, Sec. 1: 5% Senior Citizen water bill discount for
  qualified Residential accounts consuming <= 30 m³/month.
- Publicly Reported COWD Rate Disclosures (2014–2025).

5. PROJECT CREDITS
University of Science and Technology of Southern Philippines (USTP CDO)
Bachelor of Science in Computer Science (BSCS) — CS 112 PIT
Instructor: Mr. Kenneth C. Ampolitod
Academic Year: December 2026
"""


class HelpAboutModal(tk.Toplevel):
    """Pluggable Help & About modal window with scrollable User Guide."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.title("Help & About — COWD Billing Simulation")
        self.geometry("680x500")
        self.resizable(True, True)

        if parent is not None:
            self.transient(parent)

        self._build_ui()

    def _build_ui(self) -> None:
        tk.Label(
            self,
            text="COWD Water Billing & Management System",
            font=("Segoe UI", 13, "bold"),
        ).pack(anchor="w", padx=14, pady=(12, 2))

        tk.Label(
            self,
            text="Academic simulation only – not an official utility billing system.",
            font=("Segoe UI", 9, "italic"),
            fg="#555555",
        ).pack(anchor="w", padx=14, pady=(0, 8))

        text_area = scrolledtext.ScrolledText(
            self,
            wrap=tk.WORD,
            font=("Consolas", 10),
            padx=10,
            pady=10,
        )
        text_area.pack(fill="both", expand=True, padx=14, pady=(0, 10))
        text_area.insert("1.0", HELP_TEXT)
        text_area.configure(state="disabled")

        tk.Button(self, text="Close", command=self.destroy, width=12).pack(
            pady=(0, 12)
        )


def show_help_about(parent=None) -> HelpAboutModal:
    """Helper to open HelpAboutModal from app.py or other frames."""
    return HelpAboutModal(parent)


if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    modal = HelpAboutModal(root)
    modal.protocol("WM_DELETE_WINDOW", root.destroy)
    root.mainloop()
