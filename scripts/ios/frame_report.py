#!/usr/bin/env python3
"""Compare complete windows from REFROZEN_FPS_REPORT logs."""

import argparse
import json
import math
from pathlib import Path
import re
from statistics import median


NUMBER = r"(\d+(?:\.\d+)?)"
FPS_LINE = re.compile(
    rf"fps: {NUMBER} at t={NUMBER} s \(interval ms: min {NUMBER} p1 {NUMBER} "
    rf"median {NUMBER} p99 {NUMBER} max {NUMBER}\)"
)


def summarize(path, start, end, max_window_seconds=2.5):
    if not (0 <= start < end < math.inf and 0 < max_window_seconds < math.inf):
        raise ValueError('Choose finite positive report bounds')
    windows = []
    previous = 0.0
    with path.open(encoding="utf-8", errors="replace") as stream:
        for line in stream:
            if not (match := FPS_LINE.search(line)):
                if 'fps:' in line:
                    raise ValueError(f'{path}: malformed/nonfinite presentation report')
                continue
            fps, elapsed, minimum, p1, middle, p99, maximum = map(float, match.groups())
            if not (0 < elapsed-previous <= max_window_seconds and 0 < fps < math.inf and
                    0 <= minimum <= p1 <= middle <= p99 <= maximum < math.inf):
                raise ValueError(f"{path}: invalid timing window ending at {elapsed}s (use one launch per log)")
            if previous >= start and elapsed <= end:
                windows.append(dict(start_s=previous, end_s=elapsed, fps=fps,
                                    median_ms=middle, p99_ms=p99, max_ms=maximum))
            previous = elapsed

    if not windows:
        raise ValueError(f"{path}: no complete presentation windows in the selected interval")
    if windows[0]['start_s']-start > max_window_seconds or end-windows[-1]['end_s'] >= max_window_seconds:
        raise ValueError(f'{path}: incomplete selected presentation interval')
    return dict(
        log=str(path), windows=windows,
        median_window_fps=median(w["fps"] for w in windows),
        median_window_median_ms=median(w["median_ms"] for w in windows),
        median_window_p99_ms=median(w["p99_ms"] for w in windows),
        worst_window_p99_ms=max(w["p99_ms"] for w in windows),
        max_frame_interval_ms=max(w["max_ms"] for w in windows),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from-seconds", type=float, required=True, dest="start")
    parser.add_argument("--to-seconds", type=float, required=True, dest="end")
    parser.add_argument("logs", nargs="+", type=Path)
    parser.add_argument('--max-window-seconds', type=float, default=2.5,
                        help='Maximum complete report window; default matches FPS_REPORT=2 with 0.5s tolerance.')
    args = parser.parse_args()
    if not 0 <= args.start < args.end < math.inf:
        parser.error("choose a finite interval from first presentation")
    try:
        reports = [summarize(log, args.start, args.end, args.max_window_seconds) for log in args.logs]
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps({"scope": "CPU-observed presentation intervals",
                      "requested_seconds": [args.start, args.end], "runs": reports}, indent=2))


if __name__ == "__main__":
    main()
