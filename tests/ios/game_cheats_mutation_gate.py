#!/usr/bin/env python3
"""Bounded serial fault injection; scratch copy only, with identity receipts."""
from pathlib import Path
import hashlib,json,shutil,sys
root=Path(__file__).resolve().parents[2];sys.path.insert(0,str(root/'tests'))
import mutate
from game_cheat_mutants import CHEAT_MUTANTS
scratch=root/'build/game-cheats-mutation';mutate.SCRATCH=str(scratch)
files=['platform/ios/game/'+n for n in ['GameCheats.h','GameCheatBridge.h','GameCheatBridge.cpp']]+['tests/test_ios_game_cheats.py','tests/ios/game_cheats.cpp','scripts/ios/run_bounded.py','tools/x86recomp/src/runtime/ctx.h','tools/x86recomp/src/runtime/x87.h']
def sync():
    for name in files:
        dest=scratch/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/name,dest)
mutate.sync=sync;mutate.configure=lambda:None;mutate.build=lambda:(True,'Production bridge compiled by the focused test')
original=mutate.env;mutate.env=lambda:dict(original(),REFROZEN_CHEAT_SOURCE=str(scratch/'platform/ios/game'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before={name:sha(root/name) for name in files}
sys.argv=[__file__,'--only',','.join(m['id'] for m in CHEAT_MUTANTS),'--timeout','50','--tsv',str(scratch/'results.tsv')]
try:result=mutate.main()
finally:
    identity={n:{'normal_unchanged':sha(root/n)==h,'scratch_restored':sha(scratch/n)==h} for n,h in before.items()}
    (scratch/'identity.json').write_text(json.dumps(identity,indent=2)+'\n')
    assert all(all(v.values()) for v in identity.values())
sys.exit(result)
