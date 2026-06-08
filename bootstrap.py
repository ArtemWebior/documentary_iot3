"""Підключення пакетів lab2 та lab4 до PYTHONPATH."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LAB2_ROOT = ROOT / "lab2"
LAB4_ROOT = ROOT / "lab4"

for path in (LAB2_ROOT, LAB4_ROOT):
    s = str(path)
    if s not in sys.path:
        sys.path.insert(0, s)
