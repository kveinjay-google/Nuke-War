"""Bounds on normal-player XCTest operations; no guest state access."""
import runpy,unittest
from pathlib import Path
validate=runpy.run_path(str(Path(__file__).resolve().parents[1]/'scripts/ios/run_player_sequence.py'))['validate']
class PlayerSequence(unittest.TestCase):
 def test_drag_then_hold_bounds(self):
  base={'kind':'drag','x':.1,'y':.8,'toX':.13,'toY':.8,'seconds':.1}
  validate([dict(base,holdSeconds=2)])
  for value in [-1,True,float('nan'),float('inf'),4,'2']:
   with self.subTest(value=value),self.assertRaises(ValueError):validate([dict(base,holdSeconds=value)])
  with self.assertRaises(ValueError):validate([dict(base,seconds=3,holdSeconds=3)]*41)
 def test_normal_touch_and_native_text(self):
  validate([{'kind':'hold','x':.5,'y':.9,'seconds':.6},
            {'kind':'drag','x':.7,'y':.8,'toX':.5,'toY':.5,'seconds':.3},
            {'kind':'input','text':'PickupBackup-20261103'}])
 def test_invalid_bounds(self):
  for step in [{'kind':'input','text':''},{'kind':'input','text':'a'*101},
               {'kind':'input','text':'a\nb'},{'kind':'hold','x':.5,'y':.5,'seconds':-1},
               {'kind':'hold','x':float('nan'),'y':.5,'seconds':.5},
               {'kind':'drag','x':.5,'y':.5,'toX':2,'toY':.5,'seconds':.5},
               {'kind':'drag','x':.5,'y':.5,'toX':.2,'toY':.5,'seconds':5}]:
   with self.subTest(step=step),self.assertRaises(ValueError):validate([step])
if __name__=='__main__':unittest.main()
