#!/usr/bin/env python3
"""Reject truncated/mixed presentation reports; keep window quantiles honest."""
import importlib.util
import os
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('frame_report', Path(os.environ.get(
    'REFROZEN_FRAME_REPORT', ROOT/'scripts/ios/frame_report.py')))
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)


def line(t, p99=20):
    return f'fps: 50 at t={t} s (interval ms: min 10 p1 11 median 15 p99 {p99} max 40)\n'


class Reports(unittest.TestCase):
    def summarize(self, text):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'runtime.log'
            path.write_text(text)
            return report.summarize(path, 0, 6)

    def test_window_median_is_not_overall_p99(self):
        result = self.summarize(line(2, 20)+line(4, 30)+line(6, 40))
        self.assertEqual(result['median_window_p99_ms'], 30)
        self.assertEqual(result['worst_window_p99_ms'], 40)
        self.assertNotIn('p99_ms', result)

    def test_nan_or_malformed_fps_is_not_silently_ignored(self):
        for bad in [line(4).replace('fps: 50', 'fps: nan'), line(4).replace('p99 20', 'p99 nan'),
                    'fps: truncated\n']:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.summarize(line(2)+bad+line(6))

    def test_repeated_restarted_and_missing_window_rejected(self):
        for text in [line(2)+line(2)+line(4), line(2)+line(4)+line(2), line(2)+line(6), line(2)]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.summarize(text)


if __name__ == '__main__':
    unittest.main()
