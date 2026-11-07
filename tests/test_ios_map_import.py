#!/usr/bin/env python3
"""Production standalone map import: direct/ZIP, filters, bounds and preservation."""
from pathlib import Path
import subprocess,tempfile,zipfile,struct,sys
root=Path(__file__).resolve().parents[1];out=root/'build/map-import-tests';out.mkdir(parents=True,exist_ok=True)
fixture=out/'maps.cpp';fixture.write_text(r'''
#include "GameMapImport.h"
#include <cstdio>
int main(int argc,char** argv){if(argc!=6)return 2;auto r=refrozen::ios::ImportStandaloneMaps(argv[1],argv[2],argv[3],argv[4],std::stoull(argv[5]));
 printf("%s\n%zu\n%llu\n",r.error.c_str(),r.files.size(),(unsigned long long)r.bytes);return r?0:1;}
''')
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-Wall','-Wextra','-Wno-deprecated-declarations','-I'+str(root/'platform/ios/game'),str(fixture),'-lz','-o',str(out/'maps')],check=True,timeout=30)
with tempfile.TemporaryDirectory(prefix='rf-maps-') as td:
 base=Path(td);stage=base/'private';stage.mkdir();game=base/'Game';game.mkdir();(game/'Maps').mkdir();(game/'Maps/Existing.w3x').write_bytes(b'existing');(game/'save.w3z').write_bytes(b'save')
 # Minimal container fixture, not a playable map. Test only importer validation.
 payload=b'HM3W'+bytes(508)+b'MPQ\x1a'+struct.pack('<IIHHIIII',32,32,0,3,32,32,0,0)
 one=base/'one.W3X';one.write_bytes(payload)
 def run(source,tag,ok=True,limit=1048576):
  r=subprocess.run([str(out/'maps'),str(source),str(stage),str(game),tag,str(limit)],capture_output=True,text=True,timeout=10)
  assert (r.returncode==0)==ok,(source,tag,r.stdout,r.stderr)
  assert (game/'Maps/Existing.w3x').read_bytes()==b'existing' and (game/'save.w3z').read_bytes()==b'save'
  return r.stdout
 run(one,'direct');assert (game/'Maps/Download/direct/one.W3X').read_bytes()==payload
 run(one,'direct',False) # never replace an import, even with the same chosen name
 pack=base/'maps.zip'
 with zipfile.ZipFile(pack,'w',compression=zipfile.ZIP_DEFLATED) as z:
  z.writestr('Pack/Forest.w3m',payload);z.writestr('Pack/Other.w3x',payload)
  z.writestr('Pack/readme.txt','not imported');z.writestr('game.dll',b'ignored');z.writestr('__MACOSX/._Forest.w3m',b'ignored')
 run(pack,'zip');dest=game/'Maps/Download/zip';assert len(list(dest.rglob('*.*')))==2;assert not (dest/'game.dll').exists()
 bad=base/'invalid.w3x';bad.write_text('not an MPQ map');run(bad,'invalid',False);assert not (game/'Maps/Download/invalid').exists()
 with zipfile.ZipFile(pack,'w') as z:z.writestr('ok.w3x',payload);z.writestr('bad.w3x',b'bad')
 run(pack,'atomic',False);assert not (game/'Maps/Download/atomic').exists()
 with zipfile.ZipFile(pack,'w') as z:z.writestr('../escape.w3x',payload)
 run(pack,'traversal',False)
 with zipfile.ZipFile(pack,'w') as z:z.writestr('readme.txt','no maps')
 run(pack,'empty',False)
 run(one,'limit',False,10);run(one,'../bad',False)
 link=base/'link.w3x';link.symlink_to(one);run(link,'symlink',False)
 print('PASS direct/ZIP maps, filtering, invalid container/path/limits, batch activation, collision and existing-data preservation')
