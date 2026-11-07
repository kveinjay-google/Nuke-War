#!/usr/bin/env python3
"""Fetch only LLVM 23.1.4 Demangle sources at its immutable release commit."""
import argparse
import concurrent.futures
import hashlib
import json
from pathlib import Path
import urllib.request

COMMIT = '7a941dfb2877a0b8cf30323fefa85ad019e0b0f5'
p = argparse.ArgumentParser()
p.add_argument('output', type=Path, help='new local source directory')
a = p.parse_args()
if a.output.exists():
    p.error('preserve existing sources; choose a new output directory')

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'refrozen-local-build'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()

pin = json.loads((Path(__file__).resolve().parents[2] / 'config/ios/llvm-demangle.json').read_text())
assert pin['commit'] == COMMIT
files = [(Path(entry['path']), entry['sha']) for entry in pin['files']]
a.output.mkdir(parents=True)

def fetch(item):
    path, blob = item
    data = get('https://raw.githubusercontent.com/llvm/llvm-project/' + COMMIT + '/' + path.as_posix())
    actual = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
    if actual != blob:
        raise RuntimeError('Git blob mismatch: ' + str(path))
    out = a.output / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    return {'path': path.as_posix(), 'git_blob': blob, 'sha256': hashlib.sha256(data).hexdigest()}

with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    manifest = list(pool.map(fetch, files))
license_data = get('https://raw.githubusercontent.com/llvm/llvm-project/' + COMMIT + '/llvm/LICENSE.TXT')
(a.output / 'llvm/LICENSE.TXT').write_bytes(license_data)
(a.output / 'source-manifest.json').write_text(json.dumps({'commit': COMMIT, 'version': '23.1.4',
    'files': manifest, 'license_sha256': hashlib.sha256(license_data).hexdigest()}, indent=2) + '\n')
print(f'Verified {len(manifest)} LLVM Demangle source blobs at {COMMIT}')
