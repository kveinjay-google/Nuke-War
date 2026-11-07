#!/usr/bin/env python3
"""Check the actual linked iPhoneOS App, map, symbols and dependency boundary."""
import argparse
import json
from pathlib import Path
import plistlib
import re
import subprocess
import importlib.util

_spec = importlib.util.spec_from_file_location("game_symbols", Path(__file__).with_name("game_symbols.py"))
_symbols = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_symbols)

p = argparse.ArgumentParser()
p.add_argument('app', type=Path)
p.add_argument('--map', type=Path, required=True)
p.add_argument('--report', type=Path, required=True)
a = p.parse_args()
info = plistlib.loads((a.app / 'Info.plist').read_bytes())
binary = a.app / info['CFBundleExecutable']
def run(*args):
    return subprocess.check_output(args, text=True)
headers = run('otool', '-l', str(binary))
platforms = sorted(set(re.findall(r'^\s+platform (\d+)', headers, re.M)))
if platforms != ['2']:
    p.error('final Mach-O is not exclusively iOS: ' + repr(platforms))
dependencies = [line.strip().split(' (')[0] for line in run('otool', '-L', str(binary)).splitlines()[1:]]
bad = [name for name in dependencies if not name.startswith(('/System/Library/', '/usr/lib/'))]
if bad:
    p.error('unexpected external dependency: ' + repr(bad))
symbols = run('nm', str(binary))
for token in ['kLiftedFunctionCount', 'RegisterLiftedFunctions', 'rf_game_main', 'SDL_main',
              'hle_CreateWindowExA', 'hle_GetProcAddress', 'hle_DirectSoundCreate8']:
    if token not in symbols:
        p.error('required linked symbol absent: ' + token)
linkmap = a.map.read_text(errors="replace")  # ld emits raw guest string bytes too
objects = ['lifted_table.cpp.o', 'table.cpp.o', 'kernel32.cpp.o', 'kernel32_seh.cpp.o',
           'user32_window.cpp.o', 'opengl32.cpp.o', 'dsound.cpp.o', 'dbghelp.cpp.o',
           'mss32.cpp.o', 'binkw32.cpp.o']
missing = [obj for obj in objects if obj not in linkmap]
if missing:
    p.error('static registrar/table object absent from map: ' + repr(missing))
if '/opt/homebrew/' in '\n'.join(line for line in linkmap.splitlines() if '.a(' in line):
    p.error('Homebrew archive appears in iPhoneOS link map')
entries = _symbols.linked_guest_entry_symbols(symbols)
if len(entries) != len(set(entries)):
    p.error("duplicate defined generated entry symbols")
count = len(entries)
if count != 94560:
    p.error('expected 94560 linked generated functions, got ' + str(count))
report = {'bundle_id': info['CFBundleIdentifier'], 'platforms': platforms,
          'dependencies': dependencies, 'map_objects_checked': objects,
          'linked_guest_functions_nm_pattern_count': count,
          'status': 'LINK_VERIFIED_NOT_GAMEPLAY', 'binary_bytes': binary.stat().st_size}
a.report.write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
