#!/usr/bin/env python3
"""Exercise only the media builder's patch step, without compiling dependencies."""
import hashlib
from pathlib import Path
import subprocess
import tarfile
import tempfile

ROOT=Path(__file__).resolve().parents[1]
(ROOT/'build').mkdir(exist_ok=True)
scratch=Path(tempfile.mkdtemp(prefix='sdl-patch-replay-',dir=ROOT/'build'))
script=(ROOT/'scripts/ios/build_target_media.sh').read_text()
block=script[script.index('SDL_SOURCE='):script.index('cmake -S')]
archive=ROOT/'tools/macos-deps-archives/SDL3-3.4.18.tar.gz'
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='9c75cf16330322c217dedd2e0609f1124f1b54b8633e763467b4684d0f4334a3'
with tarfile.open(archive) as tar:
 members=[m for m in tar.getmembers() if m.name.endswith('/src/gpu/metal/SDL_gpu_metal.m')]
 assert len(members)==1
 upstream=tar.extractfile(members[0]).read()
patches=[ROOT/'patches/sdl3'/name for name in (
 '0008-ios-metal-completion-timing.patch','0009-ios-presented-feedback.patch',
 '0010-ios-independent-presented-feedback.patch')]
def tree(name,count):
 prefix=scratch/name;source=prefix/'.sources/SDL3-3.4.18'
 metal=source/'src/gpu/metal';metal.mkdir(parents=True)
 (metal/'SDL_gpu_metal.m').write_bytes(upstream)
 for patch in patches[:count]:
  subprocess.run(['git','apply',str(patch)],cwd=source,check=True,capture_output=True,timeout=10)
 return prefix,source,metal
def apply(prefix):
 import shlex
 return subprocess.run(['bash','-c','set -euo pipefail\nROOT='+shlex.quote(str(ROOT))+
  '\nPREFIX='+shlex.quote(str(prefix))+'\n'+block],capture_output=True,text=True,timeout=15)
_,_,expected=tree('expected',3)
expected_bytes={p.name:p.read_bytes() for p in expected.iterdir()}
for prior in range(4):
 prefix,_,metal=tree('state'+str(prior),prior)
 for _ in range(2):
  result=apply(prefix);assert result.returncode==0,result.stderr
  assert {p.name:p.read_bytes() for p in metal.iterdir()}==expected_bytes,'patch replay bytes differ'
for filename in ('SDL_nukewar_presented.h','SDL_nukewar_presented_objc.h','SDL_gpu_metal.m'):
 prefix,_,metal=tree('partial-'+filename,3)
 p=metal/filename
 text=p.read_text()
 # Corrupt a 0009 hunk that 0010's allocation-condition reverse check cannot see.
 if filename.endswith('.m'):
  old='NWPresentedAttach(windowData->drawable, (__bridge NWPresentedState *)windowData->nukewarPresentedState);'
  assert text.count(old)==1
  text=text.replace(old,'/* missing presentation callback */')
 else:
  text='/* incomplete diagnostic header */\n'
 p.write_text(text)
 result=apply(prefix)
 assert result.returncode!=0,'FAIL partial 0009 source must be rejected: '+filename
print('PASS fresh and repeated SDL patch replay, all prior states, partial-source rejection')
