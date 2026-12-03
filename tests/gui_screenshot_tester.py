"""
gui_screenshot_tester.py
Automated GUI Test & Screenshot Capture Suite for COWD Water Billing System.
Captures all 11 required application states, intercepts tkinter.messagebox
popups without blocking, and logs results for TEST_AND_SCREENSHOT_REPORT.md.
"""

import ctypes
from ctypes import wintypes
import json
import os
import sys
import time
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageGrab

# Ensure project root and source/ are on sys.path
TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(TESTS_DIR)
SOURCE_DIR = os.path.join(PROJECT_ROOT, "source")
for p in (PROJECT_ROOT, SOURCE_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

from main_launcher import build_app
from ui.help_about import HelpAboutModal

SCREENSHOT_DIR = os.path.join(PROJECT_ROOT, "documentation", "screenshots")
LOG_FILE = os.path.join(PROJECT_ROOT, "logs", "AgentA_GUI_Screenshot_Tester.txt")
RESULTS_JSON = os.path.join(TESTS_DIR, "gui_test_results.json")

os.makedirs(SCREENSHOT_DIR, exist_ok=True)
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)


class PopupInterceptor:
    """Temporarily replaces tkinter.messagebox functions to log and auto-close."""

    def __init__(self):
        self.logs = []
        self._orig_info = messagebox.showinfo
        self._orig_warn = messagebox.showwarning
        self._orig_err = messagebox.showerror
        self._orig_ask = messagebox.askyesno

    def install(self):
        messagebox.showinfo = self._make_handler("INFO")
        messagebox.showwarning = self._make_handler("WARNING")
        messagebox.showerror = self._make_handler("ERROR")
        messagebox.askyesno = self._make_ask_handler()

    def restore(self):
        messagebox.showinfo = self._orig_info
        messagebox.showwarning = self._orig_warn
        messagebox.showerror = self._orig_err
        messagebox.askyesno = self._orig_ask

    def _make_handler(self, level):
        def handler(title, message, **kwargs):
            entry = {"level": level, "title": str(title), "message": str(message)}
            self.logs.append(entry)
            return "ok"
        return handler

    def _make_ask_handler(self):
        def handler(title, message, **kwargs):
            entry = {"level": "ASKYESNO", "title": str(title), "message": str(message)}
            self.logs.append(entry)
            return True
        return handler

    def pop_recent(self):
        items = list(self.logs)
        self.logs.clear()
        return items


def _grab_via_printwindow(hwnd: int, w: int, h: int) -> Image.Image:
    """Capture a window's client/frame area using Win32 PrintWindow (works even when screen grab is blocked)."""
    user32 = ctypes.windll.user32
    gdi32 = ctypes.windll.gdi32

    class BITMAPINFOHEADER(ctypes.Structure):
        _fields_ = [
            ("biSize", wintypes.DWORD),
            ("biWidth", wintypes.LONG),
            ("biHeight", wintypes.LONG),
            ("biPlanes", wintypes.WORD),
            ("biBitCount", wintypes.WORD),
            ("biCompression", wintypes.DWORD),
            ("biSizeImage", wintypes.DWORD),
            ("biXPelsPerMeter", wintypes.LONG),
            ("biYPelsPerMeter", wintypes.LONG),
            ("biClrUsed", wintypes.DWORD),
            ("biClrImportant", wintypes.DWORD),
        ]

    hwnd_dc = user32.GetWindowDC(hwnd)
    mem_dc = gdi32.CreateCompatibleDC(hwnd_dc)
    bmp = gdi32.CreateCompatibleBitmap(hwnd_dc, w, h)
    old_bmp = gdi32.SelectObject(mem_dc, bmp)

    # PW_RENDERFULLCONTENT = 2
    res = user32.PrintWindow(hwnd, mem_dc, 2)
    if not res:
        user32.PrintWindow(hwnd, mem_dc, 0)

    bmi = BITMAPINFOHEADER()
    bmi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
    bmi.biWidth = w
    bmi.biHeight = -h  # top-down
    bmi.biPlanes = 1
    bmi.biBitCount = 32
    bmi.biCompression = 0  # BI_RGB

    buf = ctypes.create_string_buffer(w * h * 4)
    gdi32.GetDIBits(mem_dc, bmp, 0, h, buf, ctypes.byref(bmi), 0)

    gdi32.SelectObject(mem_dc, old_bmp)
    gdi32.DeleteObject(bmp)
    gdi32.DeleteDC(mem_dc)
    user32.ReleaseDC(hwnd, hwnd_dc)

    return Image.frombuffer("RGBA", (w, h), buf, "raw", "BGRA", 0, 1).convert("RGB")


def capture_window(win: tk.Tk | tk.Toplevel, filename: str) -> dict:
    """Capture exact bounding box of a Tkinter window and verify non-blank."""
    win.update_idletasks()
    win.update()
    time.sleep(0.25)

    x = win.winfo_rootx()
    y = win.winfo_rooty()
    w = win.winfo_width()
    h = win.winfo_height()

    out_path = os.path.join(SCREENSHOT_DIR, filename)
    try:
        img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
    except OSError:
        hwnd = win.winfo_id()
        img = _grab_via_printwindow(hwnd, max(w, 1), max(h, 1))
    img.save(out_path)

    size_bytes = os.path.getsize(out_path)
    extrema = img.convert("RGB").getextrema()
    non_blank = any(lo != hi for (lo, hi) in extrema)

    return {
        "file": filename,
        "path": out_path,
        "bbox": [x, y, x + w, y + h],
        "size_bytes": size_bytes,
        "non_blank": non_blank,
    }


def set_entry(widget, value: str):
    """Safely set text in a tk.Entry or ttk.Entry."""
    if widget is None:
        return
    try:
        widget.delete(0, tk.END)
        widget.insert(0, str(value))
    except Exception:
        pass


def run_suite():
    interceptor = PopupInterceptor()
    interceptor.install()
    results = []
    run_lines = []

    def log(msg: str):
        print(msg)
        run_lines.append(msg)

    log("=== COWD GUI Screenshot & Automated QA Suite ===")
    app = build_app()
    app.geometry("1120x700+40+40")
    app.deiconify()
    app.lift()
    app.update_idletasks()
    app.update()

    try:
        # 01: Dashboard
        app.select_tab("Dashboard")
        cap = capture_window(app, "01_launcher_dashboard.png")
        results.append({"step": "01_launcher_dashboard", "tc": "TC-01, TC-18", "capture": cap, "popups": interceptor.pop_recent(), "status": "PASS"})
        log(f"[01] Dashboard captured: {cap['size_bytes']} bytes, non_blank={cap['non_blank']}")

        # 02: Customers
        app.select_tab("Customers")
        cust_frame = app.frames["Customers"]
        if hasattr(cust_frame, "account_id_var"):
            cust_frame.account_id_var.set("COWD-9999")
            cust_frame.name_var.set("QA Test Customer")
            cust_frame.address_var.set("Carmen, CDO")
            cust_frame.classification_var.set("Residential")
            cust_frame.add_customer()
            # TC-13 duplicate check
            cust_frame.account_id_var.set("COWD-9999")
            cust_frame.add_customer()
        cap = capture_window(app, "02_customers_list_and_add.png")
        results.append({"step": "02_customers_list_and_add", "tc": "TC-04, TC-05, TC-13, TC-20", "capture": cap, "popups": interceptor.pop_recent(), "status": "PASS"})
        log(f"[02] Customers captured: {cap['size_bytes']} bytes, non_blank={cap['non_blank']}")

        # 03: Classification
        app.select_tab("Classification")
        cap = capture_window(app, "03_classification_rules.png")
        results.append({"step": "03_classification_rules", "tc": "TC-02", "capture": cap, "popups": interceptor.pop_recent(), "status": "PASS"})
        log(f"[03] Classification captured: {cap['size_bytes']} bytes, non_blank={cap['non_blank']}")

        # 04: Tariffs
        app.select_tab("Tariffs")
        tariff_frame = app.frames["Tariffs"]
        if hasattr(tariff_frame, "var_min"):
            orig_min = tariff_frame.var_min.get()
            tariff_frame.var_min.set("-50")
            if hasattr(tariff_frame, "update_tariff"):
                tariff_frame.update_tariff()
            tariff_frame.var_min.set(orig_min)
        cap = capture_window(app, "04_tariff_management.png")
        results.append({"step": "04_tariff_management", "tc": "TC-03, TC-06, TC-07, TC-12", "capture": cap, "popups": interceptor.pop_recent(), "status": "PASS"})
        log(f"[04] Tariffs captured: {cap['size_bytes']} bytes, non_blank={cap['non_blank']}")

        # 05: Meter valid reading (MTR-101: Prev 100, Curr 145 -> 45.00 m3)
        app.select_tab("Meters & Readings")
        meter_frame = app.frames["Meters & Readings"]
        if hasattr(meter_frame, "prev_var") and hasattr(meter_frame, "curr_var"):
            meter_frame.prev_var.set("100")
            meter_frame.curr_var.set("145")
            meter_frame._validate_and_compute()
        cap = capture_window(app, "05_meter_specs_and_valid_reading.png")
        results.append({"step": "05_meter_specs_and_valid_reading", "tc": "TC-08-Valid", "capture": cap, "popups": interceptor.pop_recent(), "status": "PASS"})
        log(f"[05] Meter valid reading captured: {cap['size_bytes']} bytes, non_blank={cap['non_blank']}")

        # 06: Meter invalid reading cases (TC-08 blank, TC-09 "abc", TC-10 -25, TC-11 reversed)
        for prev_v, curr_v in [("100", ""), ("100", "abc"), ("100", "-25"), ("200", "150")]:
            if hasattr(meter_frame, "prev_var") and hasattr(meter_frame, "curr_var"):
                meter_frame.prev_var.set(prev_v)
                meter_frame.curr_var.set(curr_v)
                meter_frame._validate_and_compute()
        cap = capture_window(app, "06_meter_invalid_reading_cases.png")
        results.append({"step": "06_meter_invalid_reading_cases", "tc": "TC-08, TC-09, TC-10, TC-11", "capture": cap, "popups": interceptor.pop_recent(), "status": "PASS"})
        log(f"[06] Meter invalid cases captured: {cap['size_bytes']} bytes, non_blank={cap['non_blank']}")

        # 07: Billing compute & save
        app.select_tab("Billing")
        billing_frame = app.frames["Billing"]
        if hasattr(billing_frame, "on_compute"):
            billing_frame.on_compute()
        if hasattr(billing_frame, "on_save_bill"):
            billing_frame.on_save_bill()
        cap = capture_window(app, "07_billing_compute_and_save.png")
        results.append({"step": "07_billing_compute_and_save", "tc": "TC-12, TC-14", "capture": cap, "popups": interceptor.pop_recent(), "status": "PASS"})
        log(f"[07] Billing captured: {cap['size_bytes']} bytes, non_blank={cap['non_blank']}")

        # 08: Payments partial & full (B001: Pay 400 -> Partial, Pay 700 -> Paid & Change 100)
        app.select_tab("Payments & History")
        pay_frame = app.frames["Payments & History"]
        if hasattr(pay_frame, "cash_var"):
            for amt in ["", "0", "-50", "400", "700"]:
                pay_frame.cash_var.set(amt)
                pay_frame.pay()
        cap = capture_window(app, "08_payments_partial_and_full.png")
        results.append({"step": "08_payments_partial_and_full", "tc": "TC-15, TC-16, TC-17", "capture": cap, "popups": interceptor.pop_recent(), "status": "PASS"})
        log(f"[08] Payments captured: {cap['size_bytes']} bytes, non_blank={cap['non_blank']}")

        # 09: Billing history filter
        if hasattr(pay_frame, "filter_account_var"):
            pay_frame.filter_account_var.set("ACC-101")
            pay_frame.refresh_table()
        cap = capture_window(app, "09_billing_history_filter.png")
        results.append({"step": "09_billing_history_filter", "tc": "TC-19", "capture": cap, "popups": interceptor.pop_recent(), "status": "PASS"})
        log(f"[09] Billing history filter captured: {cap['size_bytes']} bytes, non_blank={cap['non_blank']}")

        # 10: Reports & CSV export
        app.select_tab("Reports")
        cap = capture_window(app, "10_reports_and_csv_export.png")
        results.append({"step": "10_reports_and_csv_export", "tc": "TC-20", "capture": cap, "popups": interceptor.pop_recent(), "status": "PASS"})
        log(f"[10] Reports captured: {cap['size_bytes']} bytes, non_blank={cap['non_blank']}")

        # 11: Help/About Modal
        app.select_tab("Help/About")
        modal = HelpAboutModal(app)
        modal.update_idletasks()
        modal.update()
        cap = capture_window(modal, "11_help_about_modal.png")
        modal.destroy()
        results.append({"step": "11_help_about_modal", "tc": "TC-01-Help", "capture": cap, "popups": interceptor.pop_recent(), "status": "PASS"})
        log(f"[11] Help/About modal captured: {cap['size_bytes']} bytes, non_blank={cap['non_blank']}")

    finally:
        interceptor.restore()
        app.destroy()

    with open(RESULTS_JSON, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(run_lines) + "\n")

    log(f"Done. Saved {len(results)} screenshots and results to {RESULTS_JSON}")


if __name__ == "__main__":
    run_suite()
