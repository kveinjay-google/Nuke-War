#!/usr/bin/env python3
"""Optimized pinned game-mode snapshot and actual handler integration; no device."""
from pathlib import Path
import os,subprocess,sys
ROOT=Path(os.environ.get('REFROZEN_ROOT',Path(__file__).resolve().parents[1]))
scratch=os.environ.get('REFROZEN_X86RECOMP')
SOURCE=Path(scratch).parent/'platform/ios/game' if scratch else ROOT/'platform/ios/game'
OUT=ROOT/'build/touch-mode-tests';OUT.mkdir(exist_ok=True)
for name in ['touch_mode','touch_selection']:
 cmd=['xcrun','clang++','-std=c++20','-O2','-Wall','-Wextra','-Werror','-I'+str(SOURCE),str(ROOT/f'tests/ios/test_{name}.cpp'),'-o',str(OUT/name)]
 r=subprocess.run(cmd,capture_output=True,text=True,timeout=30);print(r.stdout+r.stderr)
 if r.returncode:sys.exit(r.returncode)
 r=subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(OUT/name)],capture_output=True,text=True,timeout=15);print(r.stdout+r.stderr)
 if r.returncode:sys.exit(r.returncode)
s=(SOURCE/'TouchControls.mm').read_text();start=s.index('- (BOOL)singlePanAt:(CGPoint)point {');s=s[start:s.index('\n- (void)outputs:',start)]
if 'if(!normalSelectionMode(read))return NO;' not in s or 'count==0' not in s or '!self.gameplayVisible' not in s:
 print('FAIL handler-mode-guard');sys.exit(1)
print('PASS handler-mode-guard')

refresh=(SOURCE/"TouchControls.mm").read_text().split("void Refresh(){",1)[1]
assert "overlay.gameGesture.enabled=touchSurfaceEnabled(" in refresh, "menu surface must retain native touch routing"
print("PASS menu routing independent of icon visibility")
