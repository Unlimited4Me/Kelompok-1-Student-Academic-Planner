"""Shared asset paths and scrollbar styling."""
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = Path(sys._MEIPASS) if getattr(sys, "frozen", False) else BASE_DIR.parent


def widen_scrollbar(frame, horizontal=False):
    bar = frame._scrollbar
    bar.configure(**({"height": 18} if horizontal else {"width": 18}))
    bar.configure(button_color=("#8494A8", "#71839C"),
                  button_hover_color=("#526B88", "#A1B5CF"))
