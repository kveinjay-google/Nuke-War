#!/usr/bin/env python3
"""Mach-O nm fixtures: only defined complete guest entry names count."""
import importlib.util
from pathlib import Path
import unittest
r=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('game_symbols',r/'scripts/ios/game_symbols.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class Symbols(unittest.TestCase):
    def test_defined_entries_only(self):
        name='__ZN6recomp3gen10f_6F397900ERNS_3CtxE'
        source='\n'.join(['0000000101230000 T '+name,
                         '0000000101230030 t '+name+'.cold.1',
                         '                 U '+name,
                         '0000000101230040 t __ZN6recomp3gen17f_6F397900_liftedERNS_3CtxE',
                         '0000000101230050 t __ZN6recomp3gen10f_6F3983E0ERNS_3CtxE',
                         '0000000101230060 D __ZN6recomp3gen10f_6F631490ERNS_3CtxE'])
        self.assertEqual(m.linked_guest_entry_symbols(source),[name,'__ZN6recomp3gen10f_6F3983E0ERNS_3CtxE'])
    def test_missing_entry_not_replaced_by_cold_fragment(self):
        self.assertEqual(m.linked_guest_entry_symbols('0000000101230030 t __ZN6recomp3gen10f_6F397900ERNS_3CtxE.cold.1'),[])
if __name__=='__main__':unittest.main()
