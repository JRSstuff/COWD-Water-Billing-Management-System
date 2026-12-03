"""
build_zip.py
CS 112 PIT - M01: Final Submission ZIP Packager
Author: Danlord Farell A. Soriano (M01)
Packages source/, documentation/, references/, tests/, presentation/, and README.txt
into dist/CS112_Section_GroupNumber_COWDBillingSystem.zip.
"""

import os
import zipfile

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
DIST_DIR = os.path.join(PROJECT_ROOT, "dist")
ZIP_PATH = os.path.join(DIST_DIR, "CS112_Section_GroupNumber_COWDBillingSystem.zip")

INCLUDE_DIRS = ("source", "documentation", "references", "tests", "presentation")
INCLUDE_FILES = ("README.txt",)
EXCLUDE_PARTS = {"__pycache__", ".pyc"}


def _should_exclude(path: str) -> bool:
    return "__pycache__" in path.split(os.sep) or path.endswith(".pyc")


def build_zip() -> str:
    os.makedirs(DIST_DIR, exist_ok=True)
    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel_file in INCLUDE_FILES:
            full_path = os.path.join(PROJECT_ROOT, rel_file)
            if os.path.isfile(full_path):
                zf.write(full_path, arcname=rel_file)

        for rel_dir in INCLUDE_DIRS:
            dir_path = os.path.join(PROJECT_ROOT, rel_dir)
            if not os.path.isdir(dir_path):
                continue
            for root, _, files in os.walk(dir_path):
                if _should_exclude(root):
                    continue
                for fname in sorted(files):
                    full_path = os.path.join(root, fname)
                    if _should_exclude(full_path):
                        continue
                    arcname = os.path.relpath(full_path, PROJECT_ROOT)
                    zf.write(full_path, arcname=arcname)

    return ZIP_PATH


if __name__ == "__main__":
    out = build_zip()
    print(f"Created submission archive: {out}")
