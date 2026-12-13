#!/usr/bin/env python3
"""Apply independent opacity/lifetime vectors to the actual non-Android body."""
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
subprocess.run([sys.executable, '-I', str(ROOT/'tests/test_android_hud_backing.py')],
               env=dict(os.environ, REFROZEN_TEST_HUD_PLATFORM='ios'),
               check=True, timeout=120)
