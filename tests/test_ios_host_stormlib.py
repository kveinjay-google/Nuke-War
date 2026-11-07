#!/usr/bin/env python3
"""Host library resolution; never opens game files or a physical device."""
import importlib.util
from pathlib import Path
import subprocess
import shutil
import sys
import tempfile
ROOT=Path(__file__).resolve().parents[1]
path=ROOT/'scripts/host_stormlib.py'
if not path.exists():
 print('FAIL host-stormlib-module');raise SystemExit(1)
spec=importlib.util.spec_from_file_location('host_stormlib',path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
failures=[]
def check(name,ok):
 print(('ok ' if ok else 'FAIL ')+name,flush=True)
 if not ok:failures.append(name)
with tempfile.TemporaryDirectory() as tmp:
 root=Path(tmp);homebrew=root/'brew/libstorm.dylib';homebrew.parent.mkdir();homebrew.write_bytes(b'fixture')
 local=root/'tools/macos-stormlib/lib/libstorm.dylib';local.parent.mkdir(parents=True);local.write_bytes(b'fixture')
 kit=root/'lib/libstorm.dylib';kit.parent.mkdir();kit.write_bytes(b'fixture')
 check('packaged-priority',Path(m.stormlib_path(root,homebrew))==kit)
 # A directory is not a dylib and must not shadow a usable host build.
 kit.unlink();kit.mkdir()
 check('local-host-prefix',Path(m.stormlib_path(root,homebrew))==local)
 local.unlink()
 check('homebrew-fallback',Path(m.stormlib_path(root,homebrew))==homebrew)
 homebrew.unlink()
 try:m.stormlib_path(root,homebrew);missing=False
 except FileNotFoundError as e:missing='macos-stormlib' in str(e) and 'libstorm.dylib' in str(e)
 check('missing-dependency-diagnostic',missing)
# On the development Mac the actual pinned host library must load with all
# native install bindings; --help does not access installers, keys or game data.
if (ROOT/'tools/macos-stormlib/lib/libstorm.dylib').is_file():
 r=subprocess.run([sys.executable,'-I',str(ROOT/'scripts/native_install.py'),'--help'],capture_output=True,text=True,timeout=10)
 check('native-install-help',r.returncode==0 and '--roc' in r.stdout)
 if r.returncode:print(r.stderr)
 with tempfile.TemporaryDirectory() as tmp:
  kit=Path(tmp);(kit/'scripts').mkdir();(kit/'lib').mkdir()
  for name in ['native_install.py','font_keydata.py','host_stormlib.py']:
   shutil.copyfile(ROOT/'scripts'/name,kit/'scripts'/name)
  (kit/'lib/libstorm.dylib').symlink_to(ROOT/'tools/macos-stormlib/lib/libstorm.dylib')
  r=subprocess.run([sys.executable,'-I',str(kit/'scripts/native_install.py'),'--help'],capture_output=True,text=True,timeout=10)
  check('packaged-install-help',r.returncode==0 and '--tft' in r.stdout)
  if r.returncode:print(r.stderr)
for name in ['scripts/poc/make_kit.sh','scripts/release/make_release_app.sh']:
 s=(ROOT/name).read_text()
 check('package-helper-'+Path(name).stem, '"$ROOT/scripts/host_stormlib.py"' in s)
 r=subprocess.run(['bash','-n',str(ROOT/name)],capture_output=True,text=True,timeout=5)
 check('shell-syntax-'+Path(name).stem,r.returncode==0)
if failures:raise SystemExit(1)
