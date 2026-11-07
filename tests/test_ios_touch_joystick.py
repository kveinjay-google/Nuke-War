#!/usr/bin/env python3
"""Optimized production camera stick tests, independent of UIKit/device."""
from pathlib import Path
import subprocess, sys, os
root=Path(os.environ.get("REFROZEN_ROOT",Path(__file__).resolve().parents[1]))
controls=Path(os.environ.get("REFROZEN_CONTROLS_SOURCE",root/"platform/ios/game"))
out=root/'build/touch-joystick-tests';out.mkdir(parents=True,exist_ok=True)
fixture=out/'stick.cpp'
fixture.write_text(r'''
#include "TouchJoystickModel.h"
#include <cassert>
#include <limits>
#include <cstdio>
#include <cstdlib>
using namespace refrozen::ios;
void check(bool ok,const char* label){if(!ok){fprintf(stderr,"FAIL %s\n",label);std::exit(1);}}
int main(){
 CameraJoystick s;
 assert(s.update({0,0}).empty());
 check(s.update({.1,.1}).empty(),"joystick deadzone");
 auto e=s.update({1,0});assert(e.size()==1&&e[0].code==CameraJoystick::Right&&e[0].down);
 assert(s.update({2,0}).empty());
 e=s.update({1,-1});assert(e.size()==1&&e[0].code==CameraJoystick::Up&&e[0].down);
 e=s.update({-1,0});assert(e.size()==3&&!e[0].down&&!e[1].down&&e[2].code==CameraJoystick::Left&&e[2].down);
 e=s.cancel();check(e.size()==1&&e[0].code==CameraJoystick::Left&&!e[0].down,"joystick cancel releases key");
 assert(s.cancel().empty());
 s.update({0,1});e=s.update({std::numeric_limits<double>::quiet_NaN(),0});check(e.size()==1&&!e[0].down,"invalid joystick sample releases key");
 assert(s.update({0,std::numeric_limits<double>::infinity()}).empty());
 s.update({0,-1});e=s.update({.01,.01});assert(e.size()==1&&!e[0].down);
 for(int n=0;n<1000;n++){s.update({1,1});assert(s.cancel().size()==2);}
 puts("PASS optimized camera stick deadzone, directions, cancellation and invalid input");
}
''')
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-flto','-Wall','-Wextra','-Werror','-I'+str(controls),str(fixture),'-o',str(out/'stick')],check=True,timeout=30)
sys.exit(subprocess.run([sys.executable,'-I',str(root/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(out/'stick')],timeout=15).returncode)
