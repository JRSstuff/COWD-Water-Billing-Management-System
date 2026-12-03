"""
base_frame.py
CS 112 PIT - M03: Base Module Frame Template
Author: Agent M03
Academic simulation only – not an official utility billing system.
"""

import tkinter as tk


class BaseModuleFrame(tk.Frame):
    """Base Tkinter Frame for all COWD Billing & Management System modules.

    Provides:
    - A standard header bar with module title and optional subtitle.
    - The mandatory academic simulation disclaimer banner.
    - A `content` container frame for child widgets.
    - A `refresh()` lifecycle hook invoked automatically on tab switch.
    """

    BANNER_TEXT = "Academic simulation only – not an official utility billing system."

    def __init__(self, parent, store=None, title="Module", subtitle="", **kwargs):
        kwargs.setdefault("bg", "#f0f0f0")
        super().__init__(parent, **kwargs)
        self.store = store
        self._title = title
        self._subtitle = subtitle

        self._build_header()

        # Main content area for subclasses
        self.content = tk.Frame(self, bg=self["bg"])
        self.content.pack(fill="both", expand=True, padx=12, pady=10)

    def _build_header(self):
        """Builds the standard module header and academic disclaimer banner."""
        header = tk.Frame(self, bg="#e1e8f0", pady=8, padx=12)
        header.pack(fill="x")

        title_block = tk.Frame(header, bg="#e1e8f0")
        title_block.pack(side="left", fill="x", expand=True)

        self._title_label = tk.Label(
            title_block,
            text=self._title,
            font=("Arial", 13, "bold"),
            bg="#e1e8f0",
            fg="#111111",
            anchor="w",
        )
        self._title_label.pack(anchor="w")

        if self._subtitle:
            self._subtitle_label = tk.Label(
                title_block,
                text=self._subtitle,
                font=("Arial", 9),
                bg="#e1e8f0",
                fg="#444444",
                anchor="w",
            )
            self._subtitle_label.pack(anchor="w")

        banner_label = tk.Label(
            header,
            text=self.BANNER_TEXT,
            font=("Arial", 8, "italic"),
            bg="#e1e8f0",
            fg="#444444",
        )
        banner_label.pack(side="right", padx=(10, 0))

    def refresh(self):
        """Lifecycle hook called by COWDApp when this module tab becomes active.

        Subclasses should override this method to reload data from `self.store`
        and update their UI widgets.
        """
        pass
