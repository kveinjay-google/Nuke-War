#!/usr/bin/env python3
"""Complete preparation/maps/atomic activation, synthetic data, no device."""
import hashlib,os,runpy,subprocess,tempfile,unittest
from pathlib import Path
ROOT=Path(os.environ.get('REFROZEN_ROOT',Path(__file__).resolve().parents[1]))
INCLUDE=Path(os.environ.get('REFROZEN_GAME_DATA_INCLUDE',ROOT/'platform/ios/game'))
NAMES=runpy.run_path(str(ROOT/'tests/test_ios_game_data_validation.py'))['NAMES']
class Transaction(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  out=ROOT/'build/game-data-transaction';out.mkdir(parents=True,exist_ok=True)
  src=out/'check.cpp';src.write_text(r'''
#include "GameDataTransaction.h"
#include <fstream>
#include <iostream>
int main(int argc,char**argv){
 if(argc!=8)return 2;
 std::ifstream in(argv[4]);std::string n,h;std::map<std::string,std::string> hashes;
 while(in>>n>>h)hashes.emplace(n,h);
 uint64_t atEnd=0;auto r=refrozen::ios::ImportGameData(argv[1],argv[2],"Incoming",argv[3],hashes,
 std::stoull(argv[5]),std::stoull(argv[6]),[&](uint64_t bytes){if(getenv("RF_TEST_FINAL_CANCEL")&&bytes==std::stoull(argv[7]))return ++atEnd<3;return getenv("RF_TEST_FINAL_CANCEL")||bytes<std::stoull(argv[7]);});
 std::cout<<static_cast<int>(r.error)<<" "<<r.activation.previousRetained<<" "<<r.maps.files.size()<<"\n";
 for(auto& f:r.maps.files)std::cout<<f.path<<" "<<f.sha256<<"\n";
}
''')
  cls.binary=out/'check'
  subprocess.run(['xcrun','clang++','-std=c++20','-O2','-Wall','-Wextra','-Werror','-Wno-deprecated-declarations','-I'+str(INCLUDE),str(src),'-o',str(cls.binary)],check=True,timeout=30)
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
  self.root=Path(self.temp.name);self.source=self.root/'source';self.source.mkdir();self.private=self.root/'private';self.private.mkdir();self.documents=self.root/'Documents';self.documents.mkdir()
  self.active=self.documents/'Game';self.active.mkdir();(self.active/'save.w3z').write_bytes(b'old-save')
  hashes={};self.core_bytes=0
  for n in NAMES:
   p=self.source/n;p.parent.mkdir(parents=True,exist_ok=True);data=('input '+n).encode();p.write_bytes(data);hashes[n]=hashlib.sha256(data).hexdigest();self.core_bytes+=len(data)
  self.manifest=self.root/'manifest';self.manifest.write_text(''.join(f'{n} {h}\n' for n,h in hashes.items()))
 def run_import(self,error=0,limit=10000000,reserve=0,cancel=10000000,final_cancel=False):
  r=subprocess.run([str(self.binary),str(self.source),str(self.private),str(self.documents),str(self.manifest),str(limit),str(reserve),str(cancel)],capture_output=True,text=True,check=True,timeout=6,env=dict(os.environ,RF_TEST_FINAL_CANCEL="1") if final_cancel else os.environ)
  self.assertEqual(int(r.stdout.split()[0]),error,r.stdout)
  if error:self.assertEqual((self.active/'save.w3z').read_bytes(),b'old-save')
  return r.stdout
 def map(self,name='Download/Map.w3x',data=b'map-data'):
  p=self.source/'Maps'/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data);return p
 def test_success_copies_maps_and_retains_whole_old_directory(self):
  self.map();self.map('Normal.w3m');self.map('notes.txt',b'do not copy');s=self.run_import()
  self.assertIn('0 1 2',s);self.assertIn(hashlib.sha256(b'map-data').hexdigest(),s)
  self.assertEqual((self.active/'Maps/Download/Map.w3x').read_bytes(),b'map-data')
  self.assertFalse((self.active/'Maps/notes.txt').exists());self.assertEqual((self.private/'Incoming/save.w3z').read_bytes(),b'old-save')
 def test_absent_maps_are_optional(self):self.run_import();self.assertTrue((self.active/'game.dll').is_file())
 def test_map_symlink_never_activates(self):
  p=self.map();p.unlink();p.symlink_to(self.source/'game.dll');self.run_import(2)
 def test_map_root_symlink_never_activates(self):
  (self.source/'Maps').symlink_to(self.source,target_is_directory=True);self.run_import(2)
 def test_map_budget_failure_never_activates(self):self.map(data=b'x'*100000);self.run_import(2,limit=self.core_bytes+1)
 def test_cancel_during_map_copy_never_activates(self):
  self.map(data=b'x'*150000);self.run_import(4,cancel=self.core_bytes+1)
 def test_final_cancellation_never_activates(self):self.run_import(4,cancel=self.core_bytes,final_cancel=True)
 def test_capacity_reserve_rejects_before_candidate_creation(self):
  self.run_import(3,reserve=2**64-1);self.assertFalse((self.private/'Incoming').exists())
 def test_corrupt_core_never_activates(self):
  (self.source/'game.dll').write_bytes(b'bad');self.run_import(1)
 def test_deep_map_tree_is_bounded(self):self.map('/'.join(['nested']*10)+ '/map.w3x');self.run_import(2)
 def test_map_entry_count_is_bounded(self):
  for i in range(4097):self.map(f'{i}.txt')
  self.run_import(2)
if __name__=='__main__':unittest.main()
