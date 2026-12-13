"""Check iOS owns the software cursor policy throughout the game lifecycle."""
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[1]
source = Path(os.environ.get('REFROZEN_TOUCH_SOURCE', ROOT / 'platform/ios/game/TouchControls.mm')).read_text()

def check(text):
    install = text.split('void RFInstallTouchControls(){', 1)[1].split('void RFUninstallTouchControls(){', 1)[0]
    uninstall = text.split('void RFUninstallTouchControls(){', 1)[1]
    assert 'recomp::SetSoftwareCursor(true);' in install, 'game must hide SDL UIKit system pointer'
    assert 'recomp::SetSoftwareCursor(false);' in uninstall, 'launcher must restore system pointer'
    assert '[overlay.gamePointerInteraction.view removeInteraction:overlay.gamePointerInteraction]' in uninstall, 'remove game pointer override on exit'

assert '[(UIPointerInteraction*)interaction invalidate]' in source, 'refresh cached child pointer styles after reconnect'
assert 'ios-pointer: UIKit hidden style requested' in source, 'record UIKit hiding callback'
check(source)
# A missing lifecycle call must fail this focused wiring gate. The runtime
# semantics themselves are executed by test_macos_cursor.py with SDL fakes.
for old in ('recomp::SetSoftwareCursor(true);', 'recomp::SetSoftwareCursor(false);'):
    try:
        check(source.replace(old, '', 1))
    except AssertionError:
        continue
    raise AssertionError('SURVIVED: ' + old)
print('PASS iOS cursor lifecycle wiring; both missing-call mutants killed')
