#!/usr/bin/env python3
"""Ten-second condition records must continue through sustained gameplay."""
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path(os.environ.get('REFROZEN_DISPLAY_SOURCE', ROOT/'platform/ios/game'))
OUT = ROOT/'build/display-sampling-test'
OUT.mkdir(parents=True, exist_ok=True)
fixture = r'''
#include "DisplayPolicy.h"
#include <cmath>
#include <cstdio>
#include <cstdlib>
void check(bool b,const char* s){if(!b){std::fprintf(stderr,"FAIL %s\n",s);std::exit(1);}}
int main(){
  using refrozen::ios::DisplaySampleClock;
  DisplaySampleClock clock;
  check(clock.take(0),"first condition sample is immediate");
  for(double now : {0., 1., 9., 9.999})
    check(!clock.take(now),"condition samples are rate limited");
  check(clock.take(10),"ten second boundary is included");
  check(!clock.take(10)&&!clock.take(19.999),"duplicate samples do not change cadence");
  check(clock.take(20),"second boundary is measured from last emission");
  // Independent schedule: 0,10,...,3600 gives 361 records, beyond the old
  // 120-record cutoff, without allocating or waiting for real time.
  DisplaySampleClock sustained;
  unsigned records=0;
  for(unsigned halfSeconds=0;halfSeconds<=7200;++halfSeconds)
    records+=sustained.take(halfSeconds*.5);
  check(records==361,"condition samples continue for an hour");
  check(!sustained.take(NAN)&&!sustained.take(INFINITY)&&!sustained.take(-1),
        "invalid time does not produce conditions");
  check(!sustained.take(3609)&&sustained.take(3610),"invalid time preserves last emission");
  check(sustained.take(3)&&!sustained.take(12)&&sustained.take(13),
        "clock rollback starts a fresh cadence");
  check(sustained.take(1.e12)&&!sustained.take(1.e12+9)&&sustained.take(1.e12+10),
        "large uptimes remain bounded");
  std::puts("PASS sustained display condition cadence");
}
'''
(OUT/'fixture.cpp').write_text(fixture)

def run(seconds, threads, command):
    subprocess.run([sys.executable, '-I', ROOT/'scripts/ios/run_bounded.py',
                    '--seconds', str(seconds), '--threads', str(threads), *command],
                   check=True, timeout=seconds+10)

run(45, 16, ['xcrun', 'clang++', '-std=c++20', '-O2', '-Wall', '-Wextra', '-Werror',
             '-fsanitize=address,undefined', '-fno-sanitize-recover=all',
             '-I'+str(SOURCE), OUT/'fixture.cpp', '-o', OUT/'test'])
run(10, 8, [OUT/'test'])
source = (SOURCE/'TouchControls.mm').read_text()
update = source.split('void UpdateDisplayWake(){', 1)[1].split('// Guest hook', 1)[0]
for expected, label in [
    ('sampleClock.take(now)', 'display condition cadence wired into main-thread timer'),
    ('epoch_ms=%.3f', 'display conditions include wall clock for alignment'),
    ('NSDate.date.timeIntervalSince1970*1000.', 'display condition epoch uses device time')]:
    if expected not in update:
        raise SystemExit('FAIL '+label)
if 'samples<120' in update:
    raise SystemExit('FAIL display conditions have no startup cutoff')
print('PASS display conditions wired with device epoch')
