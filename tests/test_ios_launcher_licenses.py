#!/usr/bin/env python3
"""Audit offline license packaging against retained upstream originals."""
from pathlib import Path
import hashlib,json,unittest
ROOT=Path(__file__).resolve().parents[1]
LEGAL=ROOT/'platform/ios/game/LauncherLegal'
class Licenses(unittest.TestCase):
 def test_required_runtime_and_host_components(self):
  entries=json.loads((LEGAL/'catalog.json').read_text())
  by_id={e['id']:e for e in entries}
  self.assertEqual(set(by_id),{'refrozen','x86recomp','sdl','ffmpeg','glslang','spirvtools','spirvheaders','spirvcross','softfloat','llvm','zydis','stormlib'})
  self.assertEqual(by_id['zydis']['scope'],'host')
  self.assertEqual(by_id['stormlib']['scope'],'runtime')
  for entry in entries:
   for field in ['zh','en','role_zh','role_en']:self.assertTrue(entry[field])
   self.assertTrue(entry['url'].startswith('https://'))
   for file in entry['files']:
    self.assertEqual(Path(file).name,file)
    self.assertGreater(len((LEGAL/file).read_bytes()),200)
  self.assertIn('LGPL-2.1-or-later',by_id['ffmpeg']['en'])
 def test_full_originals_and_recorded_hashes(self):
  for record in json.loads((LEGAL/'origins.json').read_text()):
   data=(LEGAL/record['file']).read_bytes()
   self.assertEqual(hashlib.sha256(data).hexdigest(),record['sha256'],record['file'])
   source=ROOT/record['source']
   if source.exists():self.assertEqual(source.read_bytes(),data,record['source'])
 def test_configured_ffmpeg_license(self):
  config=ROOT/'build/ios-ffmpeg/config.h'
  if not config.exists():self.skipTest('local target FFmpeg build not present')
  text=config.read_text()
  for flag in ['GPL','NONFREE','VERSION3']:self.assertIn('#define CONFIG_'+flag+' 0',text)
if __name__=='__main__':unittest.main()
