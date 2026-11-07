#!/usr/bin/env python3
"""Production ZIP filter: required PE/data and maps, not a whole installation."""
import pathlib, subprocess, tempfile, zipfile
ROOT = pathlib.Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as t:
 p = pathlib.Path(t)
 (p/'main.cpp').write_text('''#include "GameZipImport.h"
#include <iostream>
int main(int n,char**v){auto r=refrozen::ios::ExtractGameZip(v[1],v[2],1024,{},true);std::cout<<r.error;return r?0:1;}''')
 subprocess.run(['clang++','-std=c++20','-O2','-I'+str(ROOT/'platform/ios/game'),str(p/'main.cpp'),'-lz','-o',str(p/'test')],check=True,timeout=30)
 def run(name, items, ok=True):
  archive=p/(name+'.zip');dest=p/name
  with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
   for k,v in items:z.writestr(k,v)
  r=subprocess.run([str(p/'test'),str(archive),str(dest)],capture_output=True,text=True,timeout=10)
  assert (r.returncode==0)==ok,(name,r.stdout)
  return dest
 d=run('filtered', [('Wrapper/Game/War3.exe',b'exe'),('Wrapper/Game/Game.dll',b'dll'),('Wrapper/Game/Maps/Sub/a.w3x',b'map'),('Wrapper/Game/Movies/IntroX.mpq',b'x'*4096),('Wrapper/Game/World Editor.exe',b'editor'),('__MACOSX/._Game',b'junk'),('Wrapper/Game/redist/miles/Mp3dec.asi',b'audio'),('Wrapper/Game/Maps/readme.txt',b'ignore'),('Wrapper/Game/Maps/._a.w3x',b'metadata'),('Wrapper/Game/converter/war3.exe',b'old')])
 files={str(f.relative_to(d)) for f in d.rglob('*') if f.is_file()}
 assert files=={'Wrapper/Game/war3.exe','Wrapper/Game/game.dll','Wrapper/Game/Maps/Sub/a.w3x','Wrapper/Game/redist/miles/Mp3dec.asi'},files
 run('ambiguous',[('A/war3.exe',b'a'),('B/war3.exe',b'b')],False)
 run('missing',[('Maps/a.w3x',b'a')],False)
 run('retained-too-large',[('war3.exe',b'x'*1025)],False)
 run('unsafe-ignored',[('war3.exe',b'e'),('../ignored.txt',b'x')],False)
 print('PASS selective ZIP: canonical core, maps, ignored payload budget, metadata, nested old copies, ambiguous root, missing root, limits, unsafe ignored paths')
