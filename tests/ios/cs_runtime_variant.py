#!/usr/bin/env python3
"""Relink the real runtime with one O2, baseline ARM64 CS translation unit.

The baseline target reproduces TestFlight 10's LDAXR instruction. Newer Macs
can accept unaligned atomics within a granule, so crossing cases are required
to reproduce SIGBUS on those hosts. Production flags remain unchanged;
the HLE implementation is compiled directly, without a mock.
"""
import argparse
import json
import hashlib
from pathlib import Path
import shlex
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--build', type=Path, default=ROOT/'build/macos-fault-release')
p.add_argument('--source', type=Path, default=ROOT/'tools/x86recomp/src/runtime/hle/kernel32.cpp')
p.add_argument('--hle-source', type=Path)
p.add_argument('--out', type=Path, required=True)
a = p.parse_args()
build, out = a.build.resolve(), a.out.resolve()
out.mkdir(parents=True, exist_ok=True)
entries = json.loads((build/'compile_commands.json').read_text())
def run(command, name):
    (out/(name+'.command.txt')).write_text(shlex.join(command)+'\n')
    with (out/(name+'.log')).open('w') as log:
        subprocess.run([sys.executable, '-I', str(ROOT/'scripts/ios/run_bounded.py'),
                        '--seconds', '120', '--threads', '64', *command],
                       cwd=build, stdout=log, stderr=subprocess.STDOUT,
                       check=True, timeout=130)
objects = {}
source_hashes = {}
sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
for stem, source in [('kernel32', a.source), ('hle', a.hle_source)]:
    if source is None: continue
    entry = next(e for e in entries if e['file'].endswith('/hle/'+stem+'.cpp'))
    obj = out/(stem+'.o')
    cmd = shlex.split(entry['command'])
    old_obj = cmd[cmd.index('-o')+1]
    cmd[cmd.index('-o')+1] = str(obj)
    cmd[cmd.index('-c')+1] = str(source.resolve())
    cmd = [v for v in cmd if not v.startswith('-flto')]
    cmd += ['-O2', '-mcpu=generic', '-march=armv8-a', '-mno-outline-atomics']
    source_hashes[str(source.resolve())] = sha(source)
    run(cmd, 'compile-'+stem)
    objects[old_obj] = str(obj)
links = subprocess.check_output(['ninja','-t','commands','recomp_runtime'],cwd=build,text=True)
link = shlex.split(links.strip().splitlines()[-1])
assert link[:2] == [':','&&'] and link[-2:] == ['&&',':']
link = link[2:-2]
link[link.index('-o')+1] = str(out/'librecomp_runtime.dylib')
link = [objects.get(v, v) for v in link]
run(link, 'link')
(out/'build-identity.json').write_text(json.dumps(dict(
    compiler=subprocess.check_output(['xcrun','clang++','--version'],text=True),
    sources=source_hashes, objects={v:sha(v) for v in objects.values()},
    runtime_sha256=sha(out/'librecomp_runtime.dylib'), optimization='O2',
    replaced_tu_lto=False, target='generic armv8-a, no outline atomics'),indent=2)+'\n')
# Dependent runtime libraries remain in the existing cache via rpath.
print(out/'librecomp_runtime.dylib')
