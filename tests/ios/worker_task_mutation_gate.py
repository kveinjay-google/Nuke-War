#!/usr/bin/env python3
"""Serial scratch-only production wrapper mutation gate; no runtime rebuild."""
from pathlib import Path
import hashlib,json,shutil,sys,os
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'tests'))
import mutate
from worker_task_mutants import WORKER_MUTANTS
scratch=root/'build/worker-task-mutation'
mutate.SCRATCH=str(scratch)
files=['platform/ios/game/TouchGameTarget.cpp',
    'tests/test_ios_touch_context.py','tests/ios/test_touch_context.cpp','tests/ios/test_touch_context_bridge.cpp',
    'scripts/ios/run_bounded.py','scripts/ios/prepare_worker_hooks.py','tests/test_ios_worker_hooks.py']
files += [str(p.relative_to(root)) for p in (root/'platform/ios/game').glob('*.h')]
files += [str(p.relative_to(root)) for p in (root/'tools/x86recomp/src/runtime').rglob('*.h')]
def target(name):return scratch/name
def sync():
    for name in files:
        dst=target(name);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/name,dst)
    (scratch/'build').mkdir(exist_ok=True)
mutate.env=lambda:dict(os.environ,REFROZEN_ROOT=str(scratch))
mutate.sync=sync;mutate.configure=lambda:None;mutate.build=lambda:(True,'Focused test compiles production wrappers')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before={n:sha(root/n) for n in files}
original=mutate.run_test
count=0
def run(name,timeout):
    global count
    count+=1;code,output=original(name,timeout)
    (scratch/f'test-{count}.log').write_text(output)
    return code,output
mutate.run_test=run
sys.argv=[__file__,'--only',','.join(m['id'] for m in WORKER_MUTANTS),'--timeout','45','--tsv',str(scratch/'results.tsv')]
try:result=mutate.main()
finally:
    identity={n:{'normal_unchanged':sha(root/n)==h,'scratch_restored':sha(target(n))==h} for n,h in before.items()}
    (scratch/'identity.json').write_text(json.dumps(identity,indent=2)+'\n')
    assert all(all(v.values()) for v in identity.values())
sys.exit(result)
