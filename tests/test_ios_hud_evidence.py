"""Fail-closed resource reading; never infer match success from XCTest exit."""
from pathlib import Path
import importlib.util
import unittest
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('hud',ROOT/'scripts/ios/check_hud_evidence.py')
hud=importlib.util.module_from_spec(spec);spec.loader.exec_module(hud)

def row(text,x,y=.97,confidence=.99):
    return dict(text=text,x=x,y=y,width=.02,height=.015,confidence=confidence)

class Resources(unittest.TestCase):
    def test_resource_strip_only(self):
        self.assertEqual(hud.resources([row('425',.65),row('150',.76),row('6/12',.86),row('75',.75,.40)]),dict(gold=425,lumber=150,food_used=6,food_cap=12))
    def test_missing_ambiguous_and_low_confidence_rejected(self):
        base=[row('425',.65),row('150',.76),row('6/12',.86)]
        for rows in [base[:2],base+[row('999',.64)], [dict(r,confidence=.1) for r in base]]:
            with self.assertRaises(ValueError):hud.resources(rows)
    def test_no_ocr_digit_guessing(self):
        with self.assertRaises(ValueError):hud.resources([row('42S',.65),row('150',.76),row('6/12',.86)])
    def test_malformed_observations_fail_closed(self):
        for rows in [None, {}, [row('425',float('nan'))], [dict(row('425',.65),confidence=True)], [{'text':'425'}]]:
            with self.assertRaises(ValueError):hud.resources(rows)
    def test_delta_and_failure(self):
        before=dict(gold=500,lumber=150,food_used=5,food_cap=12)
        after=dict(gold=425,lumber=150,food_used=6,food_cap=12)
        self.assertTrue(hud.matches_delta(before,after,dict(gold=-75,food_used=1)))
        self.assertFalse(hud.matches_delta(before,after,dict(gold=10)))
        with self.assertRaises(ValueError):hud.matches_delta(before,after,{})
        with self.assertRaises(ValueError):hud.matches_delta(before,after,dict(victory=1))

if __name__=='__main__':unittest.main()
