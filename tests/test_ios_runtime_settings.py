#!/usr/bin/env python3
"""Optimized telemetry arithmetic and physical-pointer preference boundary."""
from pathlib import Path
import subprocess, sys, os
root=Path(os.environ.get("REFROZEN_ROOT",Path(__file__).resolve().parents[1]))
x86=Path(os.environ.get("REFROZEN_X86RECOMP",root/"tools/x86recomp"))
controls=Path(os.environ.get("REFROZEN_CONTROLS_SOURCE",root/"platform/ios/game"))
out=root/'build/runtime-settings-tests';out.mkdir(parents=True,exist_ok=True)
p=out/'settings.cpp'
p.write_text(r'''
#include "PerformanceStats.h"
#include "runtime/hle/native_runtime_options.h"
#include <cstdlib>
#include <cstdio>
#include "ProcessStats.h"
#include <cmath>
#include <limits>
using namespace refrozen::ios;
void check(bool ok,const char* name){if(!ok){std::fprintf(stderr,"FAIL %s\n",name);std::exit(1);}}
int main(){
 auto usage=ReadProcessUsage();check(usage.cpuValid&&usage.memoryValid&&usage.footprint>0,"process usage");
 auto initial=usage.cpuSeconds;
 volatile double sum=0;for(int i=0;i<2000000;++i)sum=sum+std::sqrt(double(i));
 auto later=ReadProcessUsage();check(sum>0&&later.cpuValid&&later.cpuSeconds>initial,"CPU snapshot advances with real work");
 PerformanceStats meter;
 check(!meter.sample(10,100,3,4).valid,"first sample baseline");
 auto s=meter.sample(12,190,4.5,4);
 check(s.valid&&s.fps==45&&s.cpuPercent==18.75,"elapsed frame and CPU rates");
 s=meter.sample(13,190,6.5,4);check(s.valid&&s.fps==0&&s.cpuPercent==50,"CPU percent of total device capacity");
 check(!meter.sample(13,190,6.5,4).valid,"zero elapsed invalid");
 check(!meter.sample(14,2,1).valid,"counter regression invalid");
 check(!meter.sample(15,200,7,0).valid,"zero CPU capacity rejected");
 check(!meter.sample(16,201,8,-1).valid,"negative CPU capacity rejected");
 meter.reset();check(!meter.sample(100,300,10,4).valid,"reset discards prior sample");
 check(!meter.sample(NAN,300,10).valid,"nonfinite sample invalid");
 using namespace recomp::hle;
 check(PhysicalMouseY(3.5f,false)==3.5f,"default mouse direction");
 SetMouseInvertY(true);
 check(PhysicalMouseY(3.5f,false)==-3.5f,"inverted mouse positive");
 check(PhysicalMouseY(-2.f,false)==2.f,"inverted mouse negative");
 check(PhysicalMouseY(3.5f,true)==3.5f,"touch direction preserved"); // UIKit touch must retain coordinates
 SetMouseInvertY(false);check(PhysicalMouseY(-2.f,false)==-2.f,"restored mouse direction");
 auto before=PresentedFrameCount();RecordPresentedFrame();RecordPresentedFrame();
 check(PresentedFrameCount()==before+2,"present count");
 puts("PASS real-frame telemetry, process CPU deltas, reset and mouse/touch Y boundary");
}
''')
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-flto','-Wall','-Wextra','-Werror','-I'+str(controls),'-I'+str(x86/'src'),str(p),'-o',str(out/'settings')],check=True,timeout=30)
sys.exit(subprocess.run([sys.executable,'-I',str(root/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(out/'settings')],timeout=15).returncode)
