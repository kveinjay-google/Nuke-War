#!/usr/bin/env python3
"""Exercise production campaign import with real MPQ metadata, not gameplay fixtures."""
from pathlib import Path
import tempfile,subprocess,ctypes,struct,zipfile,hashlib
root=Path(__file__).resolve().parents[1]
out=root/'build/campaign-import-tests';out.mkdir(parents=True,exist_ok=True)
storm=root/'tools/macos-stormlib';lib=ctypes.CDLL(str(storm/'lib/libstorm.dylib'))
for name,args in {'SFileCreateArchive':[ctypes.c_char_p,ctypes.c_uint32,ctypes.c_uint32,ctypes.POINTER(ctypes.c_void_p)],'SFileAddFileEx':[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_char_p,ctypes.c_uint32,ctypes.c_uint32,ctypes.c_uint32],'SFileCloseArchive':[ctypes.c_void_p]}.items():
 f=getattr(lib,name);f.argtypes=args;f.restype=ctypes.c_bool
cpp=out/'campaign.cpp';cpp.write_text('''#include "GameMapImport.h"
#include <iostream>
int main(int argc,char**v){if(argc!=5)return 2;auto r=refrozen::ios::ImportStandaloneMaps(v[1],v[2],v[3],v[4],1048576,{},true);std::cout<<r.error<<"\\n"<<r.files.size()<<"\\n"<<r.duplicates;return r?0:1;}
''')
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-Wno-deprecated-declarations','-I'+str(root/'platform/ios/game'),'-I'+str(storm/'source/StormLib-9.40/src'),str(cpp),str(storm/'lib/libstorm.dylib'),'-Wl,-rpath,'+str(storm/'lib'),'-lz','-o',str(out/'campaign')],check=True,timeout=30)
with tempfile.TemporaryDirectory() as td:
 b=Path(td);stage=b/'stage';stage.mkdir();game=b/'Game';game.mkdir();(game/'save.w3z').write_bytes(b'save')
 def archive(name,version=1,member=b'war3campaign.w3f'):
  p=b/name;meta=b/'meta';meta.write_bytes(struct.pack('<III',version,1,1)+b'Test\0Author\0Description\0'+bytes(64));h=ctypes.c_void_p()
  assert lib.SFileCreateArchive(str(p).encode(),0,16,ctypes.byref(h))
  assert lib.SFileAddFileEx(h,str(meta).encode(),member,0x80000200,2,2)
  assert lib.SFileCloseArchive(h)
  return p
 def run(p,tag,ok=True):
  r=subprocess.run([str(out/'campaign'),str(p),str(stage),str(game),tag],capture_output=True,text=True,timeout=10)
  assert (r.returncode==0)==ok,(tag,r.stdout,r.stderr)
  assert (game/'save.w3z').read_bytes()==b'save'
  return r.stdout
 p=archive('test.w3n');run(p,'direct');assert (game/'Campaigns/test.w3n').read_bytes()==p.read_bytes()
 assert run(p,'duplicate').splitlines()[-1]=='1'
 long=archive('神界危机自定义战役超长中文名称测试测试测试测试测试.w3n');run(long,'long-name');assert all(len(p.name.encode())<=32 for p in (game/'Campaigns').iterdir())
 short=archive('中文战役.W3N');run(short,'short-unicode')
 alias='map-'+hashlib.sha256(short.read_bytes()).hexdigest()[:24]+'.w3n'
 assert (game/'Campaigns'/alias).read_bytes()==short.read_bytes()
 assert run(short,'short-unicode-repeat').splitlines()[-1]=='1'
 bad=archive('bad.w3n',2);run(bad,'new-format',False)
 missing=archive('missing.w3n',member=b'other');run(missing,'missing-info',False)
 z=b/'campaigns.zip'
 with zipfile.ZipFile(z,'w') as f:
  f.write(p,'nested/second.W3N');f.writestr('ignored.w3x',b'not map');f.writestr('ignored.exe',b'executable')
 run(z,'zip');assert (game/'Campaigns/second.W3N').read_bytes()==p.read_bytes()
 assert not (game/'Campaigns/ignored.exe').exists()
 before={p.name:p.read_bytes() for p in (game/'Campaigns').iterdir()}
 with zipfile.ZipFile(z,'w') as f:f.write(p,'good.w3n');f.write(bad,'bad.w3n')
 run(z,'atomic',False);assert before=={p.name:p.read_bytes() for p in (game/'Campaigns').iterdir()}
print('PASS campaign direct/ZIP, metadata rejection, duplicates and preservation; gameplay not tested')
