"""Actual Metal drawable presentation windows, with mergeable bounded bins."""
import math
from datetime import datetime
import json
from pathlib import Path

INTEGER_FIELDS = ('layer', 'seq', 'start_ns', 'end_ns', 'valid', 'intervals',
                  'skipped', 'invalid', 'overflow', 'gt33', 'gt50', 'gt100')
FLOAT_FIELDS = ('epoch_end_ms', 'duration_ms', 'first_time', 'last_time', 'max_ms')
FIELDS = set(INTEGER_FIELDS + FLOAT_FIELDS + ('hist',))

def _validate(row):
    if set(row) != FIELDS:
        raise ValueError('Missing or unknown presented field')
    if any(type(row[k]) is not int or row[k] < 0 for k in INTEGER_FIELDS):
        raise ValueError('Invalid presented integer')
    if any(type(row[k]) not in (int, float) or not math.isfinite(row[k]) or row[k] < 0
           for k in FLOAT_FIELDS):
        raise ValueError('Invalid presented timestamp/duration')
    if not row['layer'] or not row['seq'] or row['end_ns'] <= row['start_ns']:
        raise ValueError('Invalid presented identity/window')
    histogram = [0]*513
    if not isinstance(row['hist'], str):
        raise ValueError('Invalid presented histogram')
    for part in row['hist'].split(',') if row['hist'] else []:
        pair = part.split(':')
        if len(pair) != 2 or any(not v.isascii() or not v.isdigit() for v in pair):
            raise ValueError('Invalid presented histogram pair')
        i, count = map(int, pair)
        if not 1 <= i <= 512 or count <= 0 or histogram[i]:
            raise ValueError('Invalid, repeated or out-of-range histogram bin')
        histogram[i] = count
    return histogram

def decode(lines):
    rows = []
    for line in lines:
        if 'metal-presented:' not in line:
            continue
        pairs = [p.split('=', 1) for p in line.split('metal-presented:', 1)[1].split()]
        if any(len(p) != 2 for p in pairs) or len({p[0] for p in pairs}) != len(pairs):
            raise ValueError('Malformed/repeated presented log field')
        row = dict(pairs)
        if set(row) != FIELDS:
            raise ValueError('Missing or unknown presented log field')
        try:
            for key in INTEGER_FIELDS:
                row[key] = int(row[key])
            for key in FLOAT_FIELDS:
                row[key] = float(row[key])
        except ValueError as error:
            raise ValueError('Invalid presented numeric log field') from error
        _validate(row)
        rows.append(row)
    return rows

def summarize(rows, *, start_epoch=None, end_epoch=None, min_seconds=0):
    selected = []
    for row in rows:
        _validate(row)
        end = row['epoch_end_ms']/1000
        start = end-(row['end_ns']-row['start_ns'])/1e9
        if start_epoch is not None and start < start_epoch:
            continue
        if end_epoch is not None and end > end_epoch:
            continue
        selected.append(row)
    if not selected:
        raise ValueError('No complete actual-presentation windows')
    merged = [0]*513
    total = duration = skipped = gt33 = gt50 = gt100 = 0
    previous = last_time = None
    for row in selected:
        hist = _validate(row)
        n = row['intervals']
        if row['valid'] != 1 or row['invalid'] or row['overflow']:
            raise ValueError('Invalid or overflowed presentation window')
        if previous and (row['layer'] != previous['layer'] or row['seq'] != previous['seq']+1
                         or row['start_ns'] != previous['end_ns']
                         or row['epoch_end_ms'] <= previous['epoch_end_ms']):
            raise ValueError('Repeated, restarted, mixed-layer or missing presentation window')
        if sum(hist) != n or n > 2048 or not 0 <= row['gt100'] <= row['gt50'] <= row['gt33'] <= n:
            raise ValueError('Inconsistent presented counts')
        ms = row['duration_ms']
        if abs((row['last_time']-row['first_time'])*1000-ms) > .005:
            raise ValueError('Presentation elapsed time does not match intervals')
        if n:
            if ms <= 0 or row['max_ms'] <= 0:
                raise ValueError('Nonpositive displayed interval')
            if last_time is not None and abs(last_time-row['first_time']) > 1.e-6:
                raise ValueError('Missing displayed boundary interval')
            lower = sum((i-1)*.25*c for i,c in enumerate(hist[:-1]))+128*hist[-1]
            upper = sum(i*.25*c for i,c in enumerate(hist))
            if ms < lower-.005 or (not hist[-1] and ms > upper+.005):
                raise ValueError('Histogram inconsistent with elapsed presentation time')
            last_time = row['last_time']
        elif ms != 0 or row['max_ms'] != 0:
            raise ValueError('Empty window contains fabricated intervals')
        elif row['last_time']:
            last_time = row['last_time']
        for i,c in enumerate(hist):
            merged[i] += c
        total += n
        duration += ms
        skipped += row['skipped']
        gt33 += row['gt33']
        gt50 += row['gt50']
        gt100 += row['gt100']
        previous = row
    if not total or duration/1000 < min_seconds:
        raise ValueError('Missing actual-presentation coverage')
    result = dict(windows=len(selected), displayed_intervals=total, duration_ms=duration,
        interval_throughput_fps=1000*total/duration, skipped_drawables=skipped,
        gt33_3_ms=gt33, gt50_ms=gt50, gt100_ms=gt100,
        histogram_bin_ms=.25, histogram=merged,
        scope='Actual drawable presentation intervals; quantiles are histogram upper bounds, final bin >=128ms.')
    for name, q in [('p95', .95), ('p99', .99)]:
        rank = math.ceil(q*total)
        cumulative = 0
        for i,c in enumerate(merged):
            cumulative += c
            if cumulative >= rank:
                result[name+'_ms_upper_bound'] = i*.25 if i < 512 else None
                result[name+'_ms_lower_bound'] = (i-1)*.25 if i < 512 else 128
                break
    return result

def capture_report(folder):
    """Postprocess one completed capture, excluding retained prior sessions.

    CPU sample receipt times provide the capture wallclock. Complete five-second
    callback windows are retained; up to two boundary windows are excluded.
    This wallclock alignment is not a device clock synchronization guarantee.
    """
    folder = Path(folder)
    read = lambda name: json.loads((folder/name).read_text())
    result, collectors = read('result.json'), read('collectors.json')
    if result.get('status') != 'captured' or result.get('exit_code') != 0 or collectors.get('all_reaped') is not True:
        raise ValueError('Unsuccessful capture cannot produce presented metrics')
    manifest = read('manifest.json')
    pid = manifest['identity']['process']['processIdentifier']
    metric = manifest.get('measurement', {}).get('cpu_metric', 'intervals')
    if metric not in ('intervals', 'cumulative'):
        raise ValueError('Unknown CPU metric in completed capture')
    session = read('summary.json')['diagnostics_session']
    if session.get('pid') != pid:
        raise ValueError('Diagnostic process does not match capture')
    samples = [json.loads(line) for line in (folder/'process-samples.jsonl').read_text().splitlines() if line.strip()]
    kinds = ('sample', 'missing') if metric == 'cumulative' else ('sample',)
    if len(samples) < 2 or samples[0].get('kind') != 'sample' or samples[-1].get('kind') != 'sample' or any(
            r.get('kind') not in kinds or r.get('pid') != pid
            or r.get('startAbsTime') != samples[0].get('startAbsTime') for r in samples):
        raise ValueError('Invalid CPU sample window')
    times = [datetime.fromisoformat(r['timestamp']).timestamp() for r in samples]
    if any(not 0 < b-a <= 2.5 for a,b in zip(times,times[1:])):
        raise ValueError('Invalid CPU sample window')
    matches = [p.parent for p in (folder/'diagnostics').glob('session*/session.json')
               if json.loads(p.read_text()) == session]
    if len(matches) != 1:
        raise ValueError('Diagnostic process/session is missing or ambiguous')
    lines = []
    for part in sorted(matches[0].glob('part*.log')):
        lines.extend(part.read_text(errors='replace').splitlines())
    actual = summarize(decode(lines), start_epoch=times[0], end_epoch=times[-1],
                       min_seconds=max(0, times[-1]-times[0]-11))
    return dict(pid=pid, cpu_metric=metric,
        missing_cpu_sample_indices=[i for i, r in enumerate(samples) if r.get('kind') == 'missing'],
        capture_start_epoch=times[0], capture_end_epoch=times[-1],
        alignment='Host CPU sample receipt wallclock; only complete drawable callback windows.',
        presented=actual)

def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = capture_report(args.capture)
    with args.output.open('x') as stream:
        stream.write(json.dumps(result, indent=2, allow_nan=False)+'\n')
    print(json.dumps({k:v for k,v in result['presented'].items() if k != 'histogram'}, indent=2))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
