#!/usr/bin/env python3
"""Incrementally apply manifest replace names to a previously validated lift.

A fresh lift already emits these names from config/game.manifest. This avoids
regenerating/recompiling unrelated owner code for the text wrapper hooks.
Only function definition names change; original instruction bodies stay intact.
"""
from pathlib import Path
import argparse,re
p=argparse.ArgumentParser();p.add_argument('generated',type=Path);args=p.parse_args()
for address in ['6F6159B0','6F594CB0','6F615940']:
 old=f'void f_{address}(::recomp::Ctx& c) {{'
 new=f'void f_{address}_lifted(::recomp::Ctx& c) {{'
 matches=[]
 for source in args.generated.glob('gen_game_*.cpp'):
  data=source.read_text()
  if old in data or new in data:matches.append((source,data))
 if len(matches)!=1:raise SystemExit(f'Expected exactly one definition: {address}')
 source,data=matches[0]
 if old in data:source.write_text(data.replace(old,new,1))
 print(f'{address}: retained original body as _lifted in {source.name}')
