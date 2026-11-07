#!/usr/bin/env python3
"""Private core preparation uses production code and synthetic inputs only."""
import hashlib, os, subprocess, tempfile, unittest, runpy
from pathlib import Path
ROOT=Path(os.environ.get('REFROZEN_ROOT',Path(__file__).resolve().parents[1]))
INCLUDE=Path(os.environ.get('REFROZEN_GAME_DATA_INCLUDE',ROOT/'platform/ios/game'))
NAMES=runpy.run_path(str(ROOT/'tests/test_ios_game_data_validation.py'))['NAMES']
class Prepare(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.out=ROOT/'build/game-data-prepare';cls.out.mkdir(parents=True,exist_ok=True)
  src=cls.out/'check.cpp';src.write_text(r'''
#include "GameDataPrepare.h"
#include <fstream>
#include <iostream>
#include <sys/resource.h>
#include <signal.h>
int main(int argc,char**argv){
 if(argc!=7)return 2;
 std::ifstream in(argv[4]);std::map<std::string,std::string> hashes;std::string n,h;
 while(in>>n>>h)hashes.emplace(n,h);
 if(getenv("RF_TEST_WRITE_FAILURE")){signal(SIGXFSZ,SIG_IGN);struct rlimit r{0,0};if(setrlimit(RLIMIT_FSIZE,&r)!=0)return 3;}
 uint64_t progress=0;auto limit=std::stoull(argv[5]);auto cancel=std::stoull(argv[6]);
 auto r=refrozen::ios::PrepareGameData(argv[1],argv[2],argv[3],hashes,limit,
 [&](uint64_t bytes){progress=bytes;return bytes<cancel;});
 std::cout<<static_cast<int>(r.error)<<" "<<progress<<"\n";
}
''')
  cls.binary=cls.out/'check'
  subprocess.run(['xcrun','clang++','-std=c++20','-O2','-Wall','-Wextra','-Werror','-Wno-deprecated-declarations','-I'+str(INCLUDE),str(src),'-o',str(cls.binary)],check=True,timeout=30)
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
  self.root=Path(self.temp.name);self.source=self.root/'source';self.source.mkdir();self.private=self.root/'private';self.private.mkdir()
  self.hashes={}
  for n in NAMES:
   p=self.source/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(('input '+n).encode());self.hashes[n]=hashlib.sha256(p.read_bytes()).hexdigest()
  self.manifest=self.root/'manifest';self.manifest.write_text(''.join(f'{n} {h}\n' for n,h in self.hashes.items()))
  self.active=self.private/'Game';self.active.mkdir();(self.active/'save').write_bytes(b'old')
 def check(self,error,name='Incoming',limit=1000000,cancel=1000000,write_failure=False):
  before={n:((self.source/n).read_bytes(),(self.source/n).stat().st_mtime_ns) for n in NAMES if (self.source/n).is_file()}
  r=subprocess.run([str(self.binary),str(self.source),str(self.private),name,str(self.manifest),str(limit),str(cancel)],capture_output=True,text=True,check=True,timeout=5,env=dict(os.environ,RF_TEST_WRITE_FAILURE="1") if write_failure else os.environ)
  self.assertEqual(int(r.stdout.split()[0]),error,r.stdout)
  self.assertEqual((self.active/'save').read_bytes(),b'old')
  for n,v in before.items():self.assertEqual(((self.source/n).read_bytes(),(self.source/n).stat().st_mtime_ns),v)
 def test_copy_exact_core_and_do_not_copy_unapproved_data(self):
  (self.source/'secret.key').write_bytes(b'private');self.check(0)
  self.assertFalse((self.private/'Incoming/secret.key').exists())
  for n in NAMES:self.assertEqual((self.private/'Incoming'/n).read_bytes(),(self.source/n).read_bytes())
 def test_cancellation_preserves_active(self):self.check(5,cancel=1)
 def test_real_write_failure_preserves_active(self):self.check(7,write_failure=True)
 def test_capacity_budget_preserves_active(self):self.check(4,limit=1)
 def test_existing_candidate_never_merged(self):
  p=self.private/'Incoming';p.mkdir();(p/'sentinel').write_bytes(b'keep');self.check(2);self.assertEqual((p/'sentinel').read_bytes(),b'keep')
 def test_wrong_version_does_not_become_ready(self):
  (self.source/'game.dll').write_bytes(b'wrong');self.check(6)
 def test_symlink_source_rejected(self):
  p=self.source/'game.dll';p.unlink();p.symlink_to(self.source/'war3.exe');self.check(3)
 def test_traversal_rejected(self):self.check(1,name='../escape');self.assertFalse((self.root/'escape').exists())
if __name__=='__main__':unittest.main()
