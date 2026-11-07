#!/usr/bin/env python3
"""ZIP spec fixtures generated independently with Python's zipfile."""
import pathlib,subprocess,tempfile,zipfile,io,struct,sys
def failure(kind,value,tb):
 print("FAIL "+str(value),flush=True);sys.__excepthook__(kind,value,tb)
sys.excepthook=failure
ROOT=pathlib.Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as t:
 p=pathlib.Path(t)
 (p/'main.cpp').write_text('''#include "GameZipImport.h"
#include <iostream>
int main(int n,char**v){ auto r=refrozen::ios::ExtractGameZip(v[1],v[2],1024*1024,[&](uint64_t){return n<4;}); std::cout<<r.error;return r?0:1; }''')
 subprocess.run(['clang++','-std=c++20','-O2','-I'+str(ROOT/'platform/ios/game'),str(p/'main.cpp'),'-lz','-o',str(p/'test')],check=True)
 def run(name,items,ok=True,mode=zipfile.ZIP_DEFLATED):
  archive=p/(name+'.zip');dest=p/name
  with zipfile.ZipFile(archive,'w',compression=mode) as z:
   for path,body in items:z.writestr(path,body)
  r=subprocess.run([str(p/'test'),str(archive),str(dest)],capture_output=True,text=True,timeout=10)
  assert (r.returncode==0)==ok,(name,r.stdout,r.stderr)
  return dest,archive
 d,_=run('normal',[('Warcraft/war3.exe',b'x'*65537),('Warcraft/Maps/test.w3x',b'map')]);assert (d/'Warcraft/war3.exe').read_bytes()==b'x'*65537
 run('stored',[('file',b'hello'),('empty',b''),('folder/',b'')],mode=zipfile.ZIP_STORED)
 class Streaming(io.BytesIO):
  def seekable(self):return False
  def seek(self,*args):raise io.UnsupportedOperation()
 stream=Streaming()
 with zipfile.ZipFile(stream,'w',compression=zipfile.ZIP_DEFLATED) as z:z.writestr('stream',b'abc'*30000)
 (p/'descriptor.zip').write_bytes(stream.getvalue())
 subprocess.run([str(p/'test'),str(p/'descriptor.zip'),str(p/'descriptor')],check=True,capture_output=True,timeout=10)
 assert (p/'descriptor/stream').read_bytes()==b'abc'*30000
 assert subprocess.run([str(p/'test'),str(p/'descriptor.zip'),str(p/'cancel'),'cancel'],capture_output=True,timeout=10).returncode!=0
 for name,path in [('traversal','../escape'),('absolute','/escape'),('backslash','foo\\..\\escape'),('drive','C:/escape'),('double-slash','a//b')]:run(name,[(path,b'bad')],False)
 run('duplicate',[('file',b'a'),('file',b'b')],False)
 run('casecollision',[('File',b'a'),('file',b'b')],False)
 run('bomb',[('large',b'a'*(1024*1024+1))],False)
 symlink=zipfile.ZipInfo('link');symlink.create_system=3;symlink.external_attr=(0o120777<<16);run('symlink',[(symlink,b'/tmp')],False)
 _,a=run('corruptsource',[('file',b'hello')]);data=bytearray(a.read_bytes());data[35]^=1;a.write_bytes(data)
 r=subprocess.run([str(p/'test'),str(a),str(p/'corrupt')],capture_output=True,timeout=10);assert r.returncode!=0,"corrupt"
 print('PASS ZIP stored/deflate, nested data, CRC, traversal, symlink, duplicate, case collision, bounded output')
