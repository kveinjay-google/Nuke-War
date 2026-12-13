#!/usr/bin/env python3
"""Bounded native O2 entry traces with independent Mach-O UUID verification."""
from pathlib import Path
import os
import re
import subprocess
import sys

ROOT = Path(os.environ.get('REFROZEN_ROOT', Path(__file__).resolve().parents[1]))
SOURCE = Path(os.environ.get('REFROZEN_DIAGNOSTIC_SOURCE', ROOT/'platform/ios/game'))
out = ROOT/'build/mouse-placement-diagnostics/native-entry'
out.mkdir(parents=True, exist_ok=True)
if not (SOURCE/'NativeEntryDiagnostics.h').exists():
    sys.exit('FAIL native entry recorder available')

fixture = r'''
#include "NativeEntryDiagnostics.h"
#include <csignal>
#include <cstdio>
#include <unistd.h>
void ExistingFaultHandler(int) {}
__attribute__((noinline)) unsigned EntryCaller(const char* phase) {
  const auto count = refrozen::ios::RecordNativeEntryDiagnostics(stderr, phase);
  asm volatile("" ::: "memory");
  return count;
}
int main() {
  struct sigaction existing{};
  existing.sa_handler = ExistingFaultHandler;
  existing.sa_flags = SA_RESTART;
  sigemptyset(&existing.sa_mask);
  sigaction(SIGSEGV, &existing, nullptr);
  struct sigaction before{}, after{};
  sigaction(SIGSEGV, nullptr, &before);
  const auto first = EntryCaller("entry");
  const auto second = EntryCaller("game-running");
  sigaction(SIGSEGV, nullptr, &after);
  if (first != 1 || second != 2) {
    puts("FAIL invocation sequence"); return 1;
  }
  if (before.sa_handler != after.sa_handler || before.sa_flags != after.sa_flags) {
    puts("FAIL existing fault handler preserved"); return 1;
  }
  printf("PASS invocation sequence pid=%d\n", getpid());
}
'''
(out/'fixture.cpp').write_text(fixture)
binary = out/'test'
subprocess.run(['xcrun', 'clang++', '-std=c++20', '-O2', '-Wall', '-Wextra', '-Werror',
                '-I'+str(SOURCE), str(out/'fixture.cpp'), '-o', str(binary)],
               check=True, timeout=30)
result = subprocess.run([sys.executable, '-I', str(ROOT/'scripts/ios/run_bounded.py'),
                         '--seconds', '10', '--threads', '8', str(binary)],
                        capture_output=True, text=True, timeout=15)
(out/'run.log').write_text(result.stdout+result.stderr)
print(result.stdout, end='')
if result.returncode:
    print(result.stderr, end='')
    sys.exit(result.returncode)

def check(condition, label):
    if not condition:
        sys.exit('FAIL '+label)

pid = re.search(r'pid=(\d+)', result.stdout).group(1)
for count, phase in [(1, 'entry'), (2, 'game-running')]:
    check(re.search(rf'diagnostics-entry: invocation={count} pid={pid} main=1 previous-phase={phase}\b', result.stderr),
          'entry process and prior phase')
uuid_output = subprocess.run(['xcrun', 'dwarfdump', '--uuid', str(binary)],
                             capture_output=True, text=True, check=True, timeout=10).stdout
uuid = re.search(r'UUID: ([0-9A-Fa-f-]+)', uuid_output).group(1).replace('-', '').lower()
check(result.stderr.count('diagnostics-image: uuid='+uuid+' ') == 2,
      'Mach-O UUID matches linked image')
check(len(re.findall(r'diagnostics-stack: frames=([1-9]\d*)', result.stderr)) == 2,
      'native entry frames captured')
check(re.search(r'diagnostics-frame: index=\d+ pc=0x[0-9a-f]+ image=test base=0x[0-9a-f]+ offset=0x[0-9a-f]+', result.stderr),
      'symbolicatable image offsets captured')
for pc, base, offset in re.findall(r'pc=(0x[0-9a-f]+) image=\S+ base=(0x[0-9a-f]+) offset=(0x[0-9a-f]+)', result.stderr):
    check(int(pc, 16)-int(base, 16) == int(offset, 16), 'frame offset matches loaded image')
check(all(0 < int(count) <= 32 for count in re.findall(r'diagnostics-stack: frames=(\d+)', result.stderr)),
      'entry trace has bounded frames')
check(str(ROOT) not in result.stderr, 'private source path excluded')
print('PASS O2 native entry trace, UUID, frame offsets and preserved fault handler')
