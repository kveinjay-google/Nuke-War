#!/usr/bin/env python3
"""Adopt world update/render observers without changing lifted instruction bodies.

Validate the complete cache before any writes. Only definition names change;
call sites and generated tables retain the public wrapper symbols.
"""
from pathlib import Path
import argparse
ENTRIES=('6F39C090','6F6081C0','6F6058F0','6F606770')
def prepare(generated):
 changes={}
 sources={p:p.read_text() for p in generated.glob('gen_game_*.cpp')}
 for entry in ENTRIES:
  old=f'void f_{entry}(::recomp::Ctx& c) {{'
  new=f'void f_{entry}_lifted(::recomp::Ctx& c) {{'
  matches=[(p,s) for p,s in sources.items() if old in s or new in s]
  if len(matches)!=1 or matches[0][1].count(old)+matches[0][1].count(new)!=1:
   raise ValueError('Expected exactly one original definition for '+entry)
  p,s=matches[0];changes[p]=changes.get(p,s).replace(old,new,1)
 for p,s in changes.items():
  if s!=sources[p]:p.write_text(s)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('generated',type=Path)
 prepare(p.parse_args().generated)
