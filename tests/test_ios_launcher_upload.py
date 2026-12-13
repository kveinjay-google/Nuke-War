#!/usr/bin/env python3
import pathlib,tempfile,subprocess,socket,time,sys
def failure(kind,value,tb):
 print("FAIL "+str(value),flush=True);sys.__excepthook__(kind,value,tb)
sys.excepthook=failure
ROOT=pathlib.Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as t:
 p=pathlib.Path(t);(p/'main.cpp').write_text('''#include "LauncherUpload.h"
#include <iostream>
int main(int n,char**v){refrozen::ios::LauncherUpload s;std::atomic<bool> done=false;if(!s.start("secret",v[1],1024,[&](bool ok,std::string path){if(ok)std::cout<<path<<std::endl;done=ok;}))return 1;std::cout<<s.port<<std::endl;if(n>2){std::this_thread::sleep_for(std::chrono::milliseconds(300));s.stop();return 0;}for(int i=0;i<100&&!done;++i)std::this_thread::sleep_for(std::chrono::milliseconds(100));s.stop();return done?0:2;}''')
 subprocess.run(['clang++','-std=c++20','-O2','-pthread','-I'+str(ROOT/'platform/ios/game'),str(p/'main.cpp'),'-o',str(p/'test')],check=True)
 proc=subprocess.Popen([str(p/'test'),str(p/'upload.zip')],stdout=subprocess.PIPE,text=True)
 try:
  port=int(proc.stdout.readline())
  def request(data):
   with socket.create_connection(('127.0.0.1',port),timeout=3) as s:
    s.sendall(data);out=b''
    try:
     while block:=s.recv(4096):out+=block
    except ConnectionResetError:pass
    return out
  page=request(b'GET /secret HTTP/1.1\r\nHost: localhost\r\n\r\n')
  assert b'200 OK' in page and b'value="maps"' in page and b'value="campaigns"' in page,'upload-page-types'
  for name,req in [('upload-route',b'POST /wrong HTTP/1.1\r\nContent-Length: 2\r\n\r\nab'),('invalid-type',b'POST /secret/maps/exe HTTP/1.1\r\nContent-Length: 2\r\n\r\nab'),('upload-size',b'POST /secret HTTP/1.1\r\nContent-Length: 1025\r\n\r\n'+b'x'*1025),('duplicate-length',b'POST /secret HTTP/1.1\r\nContent-Length: 2\r\nContent-Length: 2\r\n\r\nab')]:
   assert b'400 Bad Request' in request(req),name
  assert b'200 OK' in request(b'POST /secret HTTP/1.1\r\nContent-Length: 5\r\n\r\nhello')
  assert proc.wait(timeout=3)==0 and (p/'upload.zip').read_bytes()==b'hello'
  for route,suffix in [('maps/w3x','.maps.w3x'),('maps/w3m','.maps.w3m'),('maps/zip','.maps.zip'),('campaigns/w3n','.campaigns.w3n'),('campaigns/zip','.campaigns.zip')]:
   typed=subprocess.Popen([str(p/'test'),str(p/'typed')],stdout=subprocess.PIPE,text=True)
   try:
    typed_port=int(typed.stdout.readline())
    with socket.create_connection(('127.0.0.1',typed_port),timeout=3) as sock:
     sock.sendall(('POST /secret/'+route+' HTTP/1.1\r\nContent-Length: 5\r\n\r\nhello').encode())
     response=b''
     try:
      while block:=sock.recv(4096):response+=block
     except ConnectionResetError:pass
    assert b'200 OK' in response,'typed-upload-route '+route
    assert typed.wait(timeout=3)==0,'typed-upload-completion'
    assert typed.stdout.read().strip()==str(p/'typed')+suffix,'typed-upload-dispatch '+route
    assert pathlib.Path(str(p/'typed')+suffix).read_bytes()==b'hello','typed-upload-payload'
   finally:
    if typed.poll() is None:typed.terminate();typed.wait(timeout=3)
  partial=subprocess.Popen([str(p/'test'),str(p/'partial.zip'),'stop'],stdout=subprocess.PIPE,text=True)
  try:
   partial_port=int(partial.stdout.readline())
   with socket.create_connection(('127.0.0.1',partial_port),timeout=2) as sock:
    sock.sendall(b'POST /secret HTTP/1.1\r\nContent-Length: 100\r\n\r\npartial')
    assert partial.wait(timeout=3)==0,'partial-stop-join'
  finally:
   if partial.poll() is None:partial.terminate();partial.wait(timeout=3)
  print('PASS single-worker upload, token route, length limits, duplicate length, exact payload, stop/join')
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=3)
