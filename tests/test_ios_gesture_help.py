#!/usr/bin/env python3
"""Foundation-only semantic checks; no simulator or game launch."""
from pathlib import Path
import os
import subprocess
import sys

root = Path(os.environ.get('REFROZEN_ROOT', Path(__file__).resolve().parents[1]))
source = Path(os.environ.get('REFROZEN_TOUCH_SOURCE', root / 'platform/ios/game'))
out = root / 'build/gesture-help-tests'
out.mkdir(parents=True, exist_ok=True)
subprocess.run(['xcrun', 'clang++', '-std=c++20', '-fobjc-arc', '-O2', '-flto', '-Wall', '-Wextra',
                '-Werror', '-framework', 'Foundation', '-I' + str(source),
                str(root / 'tests/ios/gesture_help_content.mm'), '-o', str(out / 'content')],
               check=True, timeout=30)
subprocess.run([sys.executable, '-I', str(root / 'scripts/ios/run_bounded.py'),
                '--seconds', '10', '--threads', '8', str(out / 'content')],
               check=True, timeout=20)
