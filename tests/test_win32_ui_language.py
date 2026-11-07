#!/usr/bin/env python3
"""Focused entry point for the system UI LANGID lifted-guest mutation gate."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_win32
sys.exit(test_win32.locale_ui_only())
