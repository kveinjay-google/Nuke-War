#!/usr/bin/env python3
"""Retain inline XCTest pixels without following device-supplied paths."""
import importlib.util
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace as Obj
import unittest
spec = importlib.util.spec_from_file_location('dvt', Path(__file__).resolve().parents[1] / 'scripts/ios/run_dvt_acceptance.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

class AttachmentTests(unittest.TestCase):
    def test_inline_pixels_and_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = m.AttachmentStore(Path(tmp) / 'images')
            store.record('Camera', 'testPinch', Obj(title='before', attachments=[Obj(name='../../escape', uniformTypeIdentifier='public.png', data=b'\x89PNG\r\n\x1a\nfixture')]))
            rows = json.loads((Path(tmp) / 'images/index.json').read_text())
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]['status'], 'saved')
            saved = Path(tmp) / 'images' / rows[0]['file']
            self.assertEqual(saved.parent, Path(tmp) / 'images')
            self.assertEqual(saved.read_bytes(), b'\x89PNG\r\n\x1a\nfixture')
            self.assertEqual(len(rows[0]['sha256']), 64)
    def test_missing_delayed_payload_is_explicit(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = m.AttachmentStore(Path(tmp) / 'images')
            store.record('Camera', 'testPinch', Obj(title='after', attachments=[Obj(name='after', uniformTypeIdentifier='public.png', data=None, additional_data={'file-path':'/private/never-read'})]))
            row = json.loads((Path(tmp) / 'images/index.json').read_text())[0]
            self.assertEqual(row['status'], 'payload_unavailable')
            self.assertNotIn('file', row)
    def test_unknown_data_is_not_written_as_image(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = m.AttachmentStore(Path(tmp) / 'images')
            store.record('Camera', 'testPinch', Obj(title='log', attachments=[Obj(name='x', uniformTypeIdentifier='public.png', data=b'not pixels')]))
            row = json.loads((Path(tmp) / 'images/index.json').read_text())[0]
            self.assertEqual(row['status'], 'unsupported_payload')
if __name__ == '__main__': unittest.main()
