#!/usr/bin/env python3
"""Bounded text fixtures compile their production code for every mutation.

Use the shared registry/scratch/result machinery without rebuilding unrelated
lifter/LLVM targets. Both selected tests invoke Apple Clang themselves.
"""
from pathlib import Path
import importlib.util,sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tests'))
spec=importlib.util.spec_from_file_location('text_mutation_runner',root/'tests/mutate.py')
runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner)
ids={'IOS-TEXT1','IOS-TEXT2','IOS-TEXT3','IOS-TEXT4','IOS-TEXT5','IOS-TEXT6','IOS-CHAT-BYTES','IOS-CHAT-ACP'}
selected=[m for m in runner.MUTANTS if m['id'] in ids]
assert len(selected)==8 and all(m['test'] in ('ios-native-text-event','ios-touch-text','ios-touch-event-origin') for m in selected)
runner.configure=lambda:None
runner.build=lambda:(True,'production code compiled inside each bounded fixture')
sys.argv=[sys.argv[0],'--only',','.join(sorted(ids)),'--timeout','90','--tsv',str(root/'build/native-text-mutations.tsv')]
sys.exit(runner.main())
