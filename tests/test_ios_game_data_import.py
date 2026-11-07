#!/usr/bin/env python3
"""Atomic activation of private prepared data; synthetic files, no device."""
from pathlib import Path
import os,hashlib,subprocess,sys,tempfile,unittest,runpy
ROOT=Path(os.environ.get('REFROZEN_ROOT',Path(__file__).resolve().parents[1]))
INCLUDE=Path(os.environ.get('REFROZEN_GAME_DATA_INCLUDE',ROOT/'platform/ios/game'))
NAMES=runpy.run_path(str(ROOT/'tests/test_ios_game_data_validation.py'))['NAMES']
class Import(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.out=ROOT/'build/game-data-import';cls.out.mkdir(parents=True,exist_ok=True)
  src=cls.out/'check.cpp';src.write_text(r'''
#include "GameDataImport.h"
#include <fstream>
#include <iostream>
int main(int argc,char**argv){
 if(argc!=5&&argc!=6)return 2;
 std::ifstream input(argv[4]);std::map<std::string,std::string> hashes;
 std::string name,hash;while(input>>name>>hash)hashes.emplace(name,hash);
 auto r=argc==6?refrozen::ios::ActivateGameData(argv[1],argv[2],argv[3],hashes,argv[5]):refrozen::ios::ActivateGameData(argv[1],argv[2],argv[3],hashes);
 std::cout<<static_cast<int>(r.error)<<" "<<static_cast<int>(r.validation.error)<<" "<<r.previousRetained<<"\n";
}
''')
  cls.binary=cls.out/'check'
  subprocess.run(['xcrun','clang++','-std=c++20','-O2','-Wall','-Wextra','-Werror','-Wno-deprecated-declarations','-I'+str(INCLUDE),str(src),'-o',str(cls.binary)],check=True,timeout=30)
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
  self.parent=Path(self.temp.name);self.candidate=self.parent/'Incoming';self.active=self.parent/'Game'
  self.candidate.mkdir();self.hashes={}
  for name in NAMES:
   data=('new input '+name).encode();p=self.candidate/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
   self.hashes[name]=hashlib.sha256(data).hexdigest()
  self.manifest=self.parent/'hashes';self.manifest.write_text(''.join(f'{k} {v}\n' for k,v in self.hashes.items()))
 def old(self):
  self.active.mkdir();(self.active/'save.w3z').write_bytes(b'previous-save');(self.active/'game.dll').write_bytes(b'previous-game')
 def check(self,error,validation=0,retained=0,candidate='Incoming',active='Game',active_parent=None):
  r=subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),'--seconds','4','--threads','8',str(self.binary),str(self.parent),candidate,active,str(self.manifest),*([str(active_parent)] if active_parent else [])],capture_output=True,text=True,check=True,timeout=8)
  self.assertEqual(r.stdout.splitlines()[0],f'{error} {validation} {retained}')
 def test_private_preparation_can_swap_with_documents(self):
  documents=self.parent/'Documents';documents.mkdir();active=documents/'Game';active.mkdir()
  (active/'save.w3z').write_bytes(b'previous-save')
  self.check(0,retained=1,active_parent=documents)
  self.assertEqual((self.candidate/'save.w3z').read_bytes(),b'previous-save')
  self.assertEqual((active/'game.dll').read_bytes(),b'new input game.dll')
 def test_first_install_is_validated_and_renamed(self):
  self.check(0);self.assertFalse(self.candidate.exists());self.assertEqual((self.active/'game.dll').read_bytes(),b'new input game.dll')
 def test_replacement_retains_entire_previous_directory(self):
  self.old();self.check(0,retained=1)
  self.assertEqual((self.candidate/'save.w3z').read_bytes(),b'previous-save')
  self.assertEqual((self.candidate/'game.dll').read_bytes(),b'previous-game')
  self.assertEqual((self.active/'game.dll').read_bytes(),b'new input game.dll')
 def test_wrong_version_never_replaces_active(self):
  self.old();(self.candidate/'game.dll').write_bytes(b'wrong');self.check(3,6)
  self.assertEqual((self.active/'save.w3z').read_bytes(),b'previous-save');self.assertEqual((self.active/'game.dll').read_bytes(),b'previous-game')
 def test_missing_file_never_replaces_active(self):
  self.old();(self.candidate/'game.dll').unlink();self.check(3,3)
  self.assertTrue((self.active/'save.w3z').is_file())
 def test_rejects_link_candidate_and_active(self):
  real=self.parent/'Real';self.candidate.rename(real);self.candidate.symlink_to(real,target_is_directory=True);self.check(3,2)
  self.candidate.unlink();real.rename(self.candidate)
  self.active.symlink_to(self.candidate,target_is_directory=True);self.check(4)
  self.assertTrue(self.active.is_symlink());self.assertTrue((self.candidate/'game.dll').is_file())
 def test_leaf_names_cannot_alias_or_escape(self):
  for candidate,active in [('Incoming','Incoming'),('../Incoming','Game'),('Incoming','../Game'),('.','Game'),('Incoming','..'),('','Game')]:
   self.check(1,candidate=candidate,active=active)
  self.assertTrue(self.candidate.is_dir());self.assertFalse(self.active.exists())
 def test_failed_atomic_commit_keeps_both_directories(self):
  self.old();self.parent.chmod(0o500)
  try:self.check(5)
  finally:self.parent.chmod(0o700)
  self.assertEqual((self.active/'game.dll').read_bytes(),b'previous-game');self.assertEqual((self.candidate/'game.dll').read_bytes(),b'new input game.dll')
 def test_active_regular_file_is_preserved(self):
  self.active.write_bytes(b'not-a-folder');self.check(4)
  self.assertEqual(self.active.read_bytes(),b'not-a-folder')
if __name__=='__main__':unittest.main()
