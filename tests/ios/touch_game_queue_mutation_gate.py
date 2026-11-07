#!/usr/bin/env python3
"""Serial behavior mutations of production wrappers, without modifying originals."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'platform/ios/game/TouchGameQueue.cpp'
OUT = ROOT / 'build/touch-game-queue-mutation'
OUT.mkdir(parents=True, exist_ok=True)
original = SOURCE.read_text()
identity = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
cases = [
    ('token', 'payload[0] == 9 ? token : 0', 'uint64_t(0)', 'exact dequeued native source reaches dispatcher'),
    ('consume', 'pending = {}; // Consume before', '// Consume before', 'dispatch consumes source once'),
    ('thread', 'candidate.tid == CurrentThread()->tid && ', '', 'guest thread switch on same host thread cannot steal source'),
    ('activation', 'candidate.stack == c.esp && ', '', 'different stack activation cannot inherit source'),
    ('payload', 'readPayload(current.candidate.pointers) == current.candidate.payload', 'true', 'edited pump output retires source'),
    ('nested', '} catch (...) { pending = {}; throw; }', '} catch (...) { throw; }', 'outer pump unwind clears nested pending source'),
    ('mask', 'NativeTouchCallbackScope scope(token)', 'NativeTouchCallbackScope scope(token ? token : hle::CurrentNativeTouchToken())', 'unknown dispatch masks outer callback'),
]
results = []
for name, before, after, expected in cases:
    assert original.count(before) == 1, name
    directory = OUT / name
    directory.mkdir(exist_ok=True)
    source = directory / 'TouchGameQueue.cpp'
    mutated = original.replace(before, after)
    if name == 'payload':
        mutated = mutated.replace('readPayload(candidate.pointers) == candidate.payload', 'true')
    source.write_text(mutated)
    command = [sys.executable, '-I', str(ROOT / 'tests/test_ios_touch_game_queue.py'),
               '--source', str(source), '--output-dir', str(directory / 'fixture')]
    result = subprocess.run(command, capture_output=True, text=True, timeout=85)
    output = result.stdout + result.stderr
    (directory / 'test.log').write_text(output)
    killed = result.returncode != 0 and ('FAIL ' + expected) in output and 'error:' not in output
    results.append(dict(name=name, killed=killed, returncode=result.returncode, assertion=expected))
    print(name, 'KILLED' if killed else 'FAILED GATE', flush=True)
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == identity
(OUT / 'results.json').write_text(json.dumps(dict(source_unchanged=True, results=results), indent=2) + '\n')
raise SystemExit(0 if all(row['killed'] for row in results) else 1)
