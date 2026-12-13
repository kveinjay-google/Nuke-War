#!/usr/bin/env python3
"""Exercise production accounting and verify invalid intervals cannot look cheap."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'build/ios-performance-plan/cpu-attribution'
OUT.mkdir(parents=True, exist_ok=True)
HEADER = ROOT/'tools/x86recomp/src/runtime/active_cpu_accounting.h'
SOURCE = ROOT/'tests/ios/active_cpu_accounting.cpp'

def run(command, seconds, threads):
    return subprocess.run([sys.executable, '-I', str(ROOT/'scripts/ios/run_bounded.py'),
        '--seconds', str(seconds), '--threads', str(threads), *map(str, command)],
        capture_output=True, text=True, timeout=seconds+10)

mutations = {
    'baseline': None,
    'accept-clock-failure': ('anchored = valid = false; return;', 'return;'),
    'accept-backward-clock': ('now < last || category >= Categories', 'category >= Categories'),
    'forget-frame-reset': ('ns.fill(0);\n    valid = anchored;', 'valid = anchored;'),
    'accept-overflow': ('delta > std::numeric_limits<uint64_t>::max() - ns[category]', 'false'),
}
results = {}
for name, change in mutations.items():
    directory = OUT/name
    (directory/'runtime').mkdir(parents=True, exist_ok=True)
    text = HEADER.read_text()
    if change:
        assert text.count(change[0]) == 1
        text = text.replace(*change)
    (directory/'runtime/active_cpu_accounting.h').write_text(text)
    binary = directory/'test'
    built = run(['xcrun', 'clang++', '-std=c++20', '-O2', '-Wall', '-Wextra', '-Werror',
        '-fsanitize=address,undefined', '-fno-sanitize-recover=all', '-I'+str(directory),
        SOURCE, '-o', binary], 45, 16)
    assert built.returncode == 0, built.stdout+built.stderr
    tested = run([binary], 10, 8)
    (directory/'result.log').write_text(tested.stdout+tested.stderr)
    assert (tested.returncode == 0) == (change is None), name
    results[name] = tested.returncode
runtime = (ROOT/'tools/x86recomp/src/runtime/stall.cpp').read_text()
body = runtime[runtime.index('bool g_cpu_on = false;'):runtime.index('\nint16_t SlotOf(')]
body = body.replace('  timespec ts{};', '  ++clock_reads;\n  timespec ts{};')
fixture = '''#include "runtime/active_cpu_accounting.h"
#include <cassert>
#include <time.h>
#include <unistd.h>
using recomp::stall::ActiveCpuAccounting;
constexpr int kCatCount=3;
int clock_reads=0, g_cur=0, g_cur_imp=-1;
uint64_t g_last=0, g_cat_ticks[3]{};
struct Import { uint64_t ticks=0; };
Import g_imp[1];
''' + body + '''
int main() {
  Charge(5);
  assert(clock_reads==0 && g_cat_ticks[0]==5);
  uint64_t start=0, end=0;
  assert(ThreadCpuNs(start));
  g_cpu.Begin(start,true); g_cpu_on=true;
  usleep(20000); Charge(10);
  assert(g_cpu.valid && g_cpu.ns[0]<10000000); // sleep is not20ms of CPU
  g_cpu.ResetFrame(); g_cur=1;
  assert(ThreadCpuNs(start));
  volatile uint64_t work=0;
  do { for(int i=0;i<10000;++i) work=work+uint64_t(i); assert(ThreadCpuNs(end)); }
  while(end-start<2000000);
  Charge(20);
  assert(g_cpu.valid && g_cpu.ns[1]>=2000000 && g_cpu.ns[0]==0);
  const int before=clock_reads; g_cpu_on=false; Charge(30);
  assert(clock_reads==before);
}
'''
(OUT/'native-clock.cpp').write_text(fixture)
compiled = run(['xcrun','clang++','-std=c++20','-O2','-Wall','-Wextra','-Werror',
    '-I'+str(ROOT/'tools/x86recomp/src'), OUT/'native-clock.cpp', '-o', OUT/'native-clock'],45,16)
assert compiled.returncode == 0, compiled.stdout+compiled.stderr
native = run([OUT/'native-clock'],10,8)
(OUT/'native-clock.log').write_text(native.stdout+native.stderr)
assert native.returncode == 0, native.stdout+native.stderr
results['production-charge-native-clock'] = native.returncode
receipt = {'header_sha256': hashlib.sha256(HEADER.read_bytes()).hexdigest(),
    'test_sha256': hashlib.sha256(SOURCE.read_bytes()).hexdigest(), 'results': results,
    'scope': 'Accounting class, four mutants, production Charge/thread clock with sleep/busy/off; not device integration or savings.'}
(OUT/'accounting-receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
print('PASS accounting baseline; killed four invalid-interval/reset/overflow mutants')
