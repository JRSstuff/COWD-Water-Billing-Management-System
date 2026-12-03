"""
app.py
CS 112 PIT - M03: Main Tkinter App Shell & Sidebar Navigation
Author: Agent M03
Academic simulation only – not an official utility billing system.
"""

import os
import sys
import tkinter as tk

# Ensure `source/` is on sys.path for both direct execution (Thonny) and package imports
_UI_DIR = os.path.dirname(os.path.abspath(__file__))
_SOURCE_DIR = os.path.dirname(_UI_DIR)
if _SOURCE_DIR not in sys.path:
    sys.path.insert(0, _SOURCE_DIR)

from data_store import DataStore
from ui.base_frame import BaseModuleFrame


class _PlaceholderFrame(BaseModuleFrame):
    """Default placeholder frame for modules not yet plugged into COWDApp."""

    def __init__(self, parent, store=None, title="Module", subtitle=""):
        super().__init__(parent, store=store, title=title, subtitle=subtitle)
        tk.Label(
            self.content,
            text=f"{title} module is ready for integration.",
            font=("Arial", 11),
            bg=self.content["bg"],
            fg="#555555",
        ).pack(pady=40)


class _HelpAboutFrame(BaseModuleFrame):
    """Built-in Help / About screen."""

    def __init__(self, parent, store=None):
        super().__init__(
            parent,
            store=store,
            title="Help / About",
            subtitle="CS 112 PIT – COWD Water Billing & Management System",
        )
        info = (
            "COWD Water Billing & Management System (Academic Simulation)\n\n"
            "• Built with Python Standard Library & Tkinter.\n"
            "• Modules: Dashboard, Customers, Classification, Tariffs,\n"
            "  Meters & Readings, Billing, Payments & History, Reports.\n"
            "• Disclaimer: Academic simulation only – not an official utility billing system."
        )
        tk.Label(
            self.content,
            text=info,
            font=("Arial", 10),
            bg=self.content["bg"],
            fg="#222222",
            justify="left",
            anchor="nw",
        ).pack(fill="both", expand=True, padx=10, pady=10)


class COWDApp(tk.Tk):
    """Main Tkinter application shell with left sidebar navigation."""

    NAV_ITEMS = [
        "Dashboard",
        "Customers",
        "Classification",
        "Tariffs",
        "Meters & Readings",
        "Billing",
        "Payments & History",
        "Reports",
        "Help/About",
    ]

    def __init__(self, store=None):
        super().__init__()
        self.title("COWD Water Billing & Management System (Academic Simulation)")
        self.geometry("1100x680")
        self.minsize(900, 560)
        self.configure(bg="#f0f0f0")

        self.store = store if store is not None else DataStore()
        self.frames = {}
        self.nav_buttons = {}
        self.active_tab = None

        self._build_layout()
        self._init_default_frames()
        self.select_tab("Dashboard")

    def _build_layout(self):
        """Creates the left sidebar and main content container."""
        self.sidebar = tk.Frame(self, bg="#1e293b", width=210)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        tk.Label(
            self.sidebar,
            text="COWD Billing",
            font=("Arial", 14, "bold"),
            bg="#1e293b",
            fg="#ffffff",
            pady=16,
        ).pack(fill="x", padx=12)

        for name in self.NAV_ITEMS:
            btn = tk.Button(
                self.sidebar,
                text=name,
                font=("Arial", 10),
                bg="#1e293b",
                fg="#e2e8f0",
                activebackground="#334155",
                activeforeground="#ffffff",
                bd=0,
                anchor="w",
                padx=16,
                pady=10,
                cursor="hand2",
                command=lambda n=name: self.select_tab(n),
            )
            btn.pack(fill="x", padx=6, pady=2)
            self.nav_buttons[name] = btn

        self.container = tk.Frame(self, bg="#f0f0f0")
        self.container.pack(side="right", fill="both", expand=True)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

    def _init_default_frames(self):
        """Mounts default frames for all navigation items."""
        for name in self.NAV_ITEMS:
            if name == "Help/About":
                frame = _HelpAboutFrame(self.container, store=self.store)
            else:
                frame = _PlaceholderFrame(self.container, store=self.store, title=name)
            self.register_module(name, frame)

    def register_module(self, name, frame):
        """Mounts a module `tk.Frame` into the main container under `name`."""
        if name in self.frames and self.frames[name] is not frame:
            self.frames[name].destroy()
        self.frames[name] = frame
        frame.grid(row=0, column=0, sticky="nsew")

    def select_tab(self, name):
        """Switches to the named module frame and triggers its `refresh()` hook."""
        if name not in self.frames:
            return

        self.active_tab = name
        frame = self.frames[name]
        frame.tkraise()

        for tab_name, btn in self.nav_buttons.items():
            if tab_name == name:
                btn.configure(bg="#2563eb", fg="#ffffff", font=("Arial", 10, "bold"))
            else:
                btn.configure(bg="#1e293b", fg="#e2e8f0", font=("Arial", 10))

        if hasattr(frame, "refresh") and callable(frame.refresh):
            frame.refresh()


if __name__ == "__main__":
    app = COWDApp()
    app.mainloop()
