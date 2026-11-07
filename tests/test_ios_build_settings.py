#!/usr/bin/env python3
"""Configuration selection only: no CMake, resources, signing or device access."""
import importlib.util
import tempfile
import os,subprocess,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('settings',ROOT/'scripts/ios/build_settings.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def main():
 with tempfile.TemporaryDirectory() as tmp:
  root=Path(tmp).resolve();cache=root/'CMakeCache.txt'
  cache.write_text('REFROZEN_GENERATED:PATH=/local/generated atomic\nRECOMP_FAULTABLE_MEMORY:BOOL=ON\n')
  assert m.resolve(root,cache,{})==('/local/generated atomic','ON'),'cached-settings'
  try:m.resolve(root,cache,{'RF_FAULTABLE_MEMORY':'OFF'})
  except ValueError:pass
  else:raise AssertionError('conflicting-override')
  assert m.resolve(root,cache,{'RF_GENERATED':'/local/generated atomic','RF_FAULTABLE_MEMORY':'ON'})==('/local/generated atomic','ON'),'matching-override'
  cache.write_text('REFROZEN_GENERATED:PATH=/local/generated\n')
  try:m.resolve(root,cache,{})
  except ValueError:pass
  else:raise AssertionError('incomplete-cache')
  fresh=root/'absent'
  assert m.resolve(root,fresh,{})==(str(root/'game/generated/ios-126a-atomic'),'ON'),'fresh-defaults'
  try:m.resolve(root,fresh,{'RF_FAULTABLE_MEMORY':'-1'})
  except ValueError:pass
  else:raise AssertionError('invalid-mode')
  # Exercise the real shell entry in a synthetic checkout. The stamp sentinel
  # exits before any CMake/compiler call, so a broken guard cannot start a build.
  scripts=root/'scripts/ios';scripts.mkdir(parents=True)
  for name in ['build_game.sh','build_settings.py']:
   shutil.copy2(ROOT/'scripts/ios'/name,scripts/name)
  build=root/'build/ios-game';build.mkdir(parents=True)
  shellcache=build/'CMakeCache.txt'
  content='REFROZEN_GENERATED:PATH=/local/generated atomic\nRECOMP_FAULTABLE_MEMORY:BOOL=ON\n'
  shellcache.write_text(content)
  marker=root/'stamp-called'
  (scripts/'stamp_game_inputs.py').write_text('from pathlib import Path\nPath("stamp-called").write_text("called")\nraise SystemExit(17)\n')
  env=dict(os.environ,RF_FAULTABLE_MEMORY='OFF');env.pop('RF_GENERATED',None)
  result=subprocess.run(['bash',str(scripts/'build_game.sh')],env=env,capture_output=True,text=True,timeout=5)
  assert result.returncode!=0 and not marker.exists() and shellcache.read_text()==content,'wrapper-before-stamp'
  assert 'Override conflicts' in result.stderr,'wrapper-reason'
  print('PASS cached-settings conflicting-override matching-override incomplete-cache fresh-defaults invalid-mode wrapper-before-stamp')

if __name__=="__main__":
 try:main()
 except AssertionError as error:
  print("FAIL",str(error));raise SystemExit(1)
