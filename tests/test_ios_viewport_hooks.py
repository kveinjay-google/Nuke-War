#!/usr/bin/env python3
"""Cached hook adoption preserves original bodies, callers and function table."""
from pathlib import Path
import importlib.util,tempfile,unittest
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('hooks',ROOT/'scripts/ios/prepare_viewport_hook.py')
class Hooks(unittest.TestCase):
 def test_atomic_adoption(self):
  self.assertTrue(Path(spec.origin).is_file(),'viewport hooks must have a safe cache adopter')
  mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);a=p/'gen_game_001.cpp';b=p/'gen_game_002.cpp'
   original='void f_6F39C090(::recomp::Ctx& c) {\n original_update(c);\n}\nvoid caller(){ f_6F39C090(c); }\n'
   a.write_text(original)
   with self.assertRaises(ValueError):mod.prepare(p)
   self.assertEqual(a.read_text(),original,'invalid cache must not be partially rewritten')
   render='void f_6F6081C0(::recomp::Ctx& c) {\n original_render(c);\n}\n'
   resolve="void f_6F6058F0(::recomp::Ctx& c) { original_resolve(c); }\n"
   grid="void f_6F606770(::recomp::Ctx& c) { original_set_point(c); }\n"
   b.write_text(render+resolve+grid);table=p/'functions.cpp';table.write_text('{0x6F39C090, f_6F39C090}, {0x6F6081C0, f_6F6081C0}')
   mod.prepare(p);mod.prepare(p)
   self.assertEqual(a.read_text(),original.replace('void f_6F39C090(', 'void f_6F39C090_lifted('))
   self.assertEqual(b.read_text(),render.replace('void f_6F6081C0(', 'void f_6F6081C0_lifted(')+
                    resolve.replace('void f_6F6058F0(', 'void f_6F6058F0_lifted(')+
                    grid.replace('void f_6F606770(', 'void f_6F606770_lifted('))
   self.assertEqual(table.read_text(),'{0x6F39C090, f_6F39C090}, {0x6F6081C0, f_6F6081C0}')
if __name__=='__main__':unittest.main()
