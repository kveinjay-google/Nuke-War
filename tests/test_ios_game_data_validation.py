#!/usr/bin/env python3
"""Synthetic read-only game-data preflight; no owner files and no device."""
import hashlib
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(os.environ.get("REFROZEN_ROOT", Path(__file__).resolve().parents[1]))
INCLUDE = Path(os.environ.get("REFROZEN_GAME_DATA_INCLUDE", ROOT/"platform/ios/game"))
NAMES = ['war3.exe','game.dll','Storm.dll','Mss32.dll','msvcr80.dll','ijl15.dll',
         'redist/miles/Mp3dec.asi','redist/miles/Mssfast.m3d','redist/miles/Msseax2.m3d',
         'redist/miles/Mssdolby.m3d','redist/miles/Reverb3.flt',
         'war3.mpq','War3x.mpq','War3xLocal.mpq','War3Patch.mpq']

class GameData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = ROOT/'build/game-data-validation'
        cls.out.mkdir(parents=True,exist_ok=True)
        fixture = cls.out/'check.cpp'
        fixture.write_text(r'''
#include "GameDataValidation.h"
#include <fstream>
#include <iostream>
int main(int argc,char** argv){
  if(argc!=3)return 2;
  std::ifstream input(argv[2]);std::map<std::string,std::string> hashes;
  std::string name,hash;while(input>>name>>hash)hashes.emplace(name,hash);
  auto result=refrozen::ios::ValidateGameData(argv[1],hashes);
  std::cout<<static_cast<int>(result.error)<<" "<<result.file<<"\n";
}
''')
        cls.binary=cls.out/'check'
        subprocess.run(['xcrun','clang++','-std=c++20','-O2','-Wall','-Wextra','-Werror',
                        '-Wno-deprecated-declarations','-I'+str(INCLUDE),
                        str(fixture),'-o',str(cls.binary)],check=True,timeout=30)

    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base=Path(self.temp.name)
        self.folder=self.base/'Game';self.folder.mkdir()
        self.hashes={}
        for name in NAMES:
            data=('synthetic validated TFT input: '+name).encode()
            path=self.folder/name;path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(data)
            self.hashes[name]=hashlib.sha256(data).hexdigest()
        self.manifest=self.base/'hashes.txt'

    def check(self, expected, name=''):
        self.manifest.write_text(''.join(f'{k} {v}\n' for k,v in self.hashes.items()))
        result=subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),
                               '--seconds','3','--threads','8',str(self.binary),str(self.folder),str(self.manifest)],
                              capture_output=True,text=True,timeout=8,check=True)
        self.assertEqual(result.stdout.splitlines()[0],f'{expected} {name}')

    def test_exact_matching_data_and_read_only(self):
        before={name:((self.folder/name).read_bytes(),(self.folder/name).stat().st_mtime_ns) for name in NAMES}
        self.check(0)
        for name,(data,mtime) in before.items():
            self.assertEqual((self.folder/name).read_bytes(),data)
            self.assertEqual((self.folder/name).stat().st_mtime_ns,mtime)

    def test_missing_and_wrong_version(self):
        (self.folder/'game.dll').unlink();self.check(3,'game.dll')
        (self.folder/'game.dll').write_bytes(b'wrong version');self.check(6,'game.dll')

    def test_manifest_must_be_exact_and_lowercase_sha256(self):
        original=self.hashes.copy()
        for invalid in ['', 'not-a-hash', '0'*63, '0'*65, 'G'*64, 'A'*64]:
            self.hashes=original.copy();self.hashes['game.dll']=invalid
            # An empty field is omitted by this test adapter, still an invalid manifest.
            self.check(1)
        self.hashes=original.copy();self.hashes.pop('game.dll');self.check(1)
        self.hashes=original.copy();self.hashes['../outside.dll']=self.hashes.pop('game.dll');self.check(1)
        self.hashes=original.copy();self.hashes['extra.dll']='0'*64;self.check(1)

    def test_rejects_file_symlink_without_reading_outside(self):
        file=self.folder/'game.dll';outside=self.base/'outside.dll';file.rename(outside)
        file.symlink_to(outside);self.check(4,'game.dll')
        self.assertEqual(hashlib.sha256(outside.read_bytes()).hexdigest(),self.hashes['game.dll'])

    def test_rejects_symlink_component_and_root(self):
        miles=self.folder/'redist/miles';outside=self.base/'miles';miles.rename(outside)
        miles.symlink_to(outside,target_is_directory=True);self.check(4,'redist/miles/Mp3dec.asi')
        real=self.base/'real';self.folder.rename(real);self.folder.symlink_to(real,target_is_directory=True)
        self.check(2)

    def test_rejects_directory_and_fifo_without_blocking(self):
        path=self.folder/'game.dll';path.unlink();path.mkdir();self.check(4,'game.dll')
        path.rmdir();os.mkfifo(path);self.check(4,'game.dll')

    def test_streams_large_file(self):
        data=b'0123456789abcdef'*20000
        (self.folder/'game.dll').write_bytes(data)
        self.hashes['game.dll']=hashlib.sha256(data).hexdigest();self.check(0)
        with (self.folder/'game.dll').open('ab') as stream:stream.write(b'x')
        self.check(6,'game.dll')

if __name__=='__main__':unittest.main()
