#!/usr/bin/env python3
"""Actual platform wrappers against controlled guest boundary, optimized + ASan.
Not a replacement for device CEditBox/IME acceptance.
"""
from pathlib import Path
import subprocess
r=Path(__file__).resolve().parents[1];o=r/'build/text-bridge-test';(o/'shim/runtime').mkdir(parents=True,exist_ok=True)
(o/'shim/runtime/runtime.h').write_text('''#pragma once
#include "runtime/ctx.h"
#include <string>
#include <initializer_list>
namespace recomp {uint32_t Rd32(uint32_t);uint8_t ReadByte(uint32_t);struct Mem{template<class T>T read(uint32_t a){return T(ReadByte(a));}};struct Proc{Mem mem;};extern Proc* g_proc;struct Thread {unsigned tid;};Thread* CurrentThread();void PutStr(uint32_t,const std::string&);uint32_t CallGuest(Ctx&,uint32_t,std::initializer_list<uint32_t>);}
''')
(o/'test.cpp').write_text(r'''
#include "TouchTextBridge.h"
#include "runtime/runtime.h"
#include "runtime/hle/native_touch_dispatch.h"
#include <map>
#include <cassert>
namespace recomp {
Proc proc;Proc* g_proc=&proc;Thread thread{7};Thread* CurrentThread(){return &thread;}
std::map<uint32_t,uint32_t> memory;std::string value="Nuke Hour",buffer;unsigned calls=0;
uint32_t Rd32(uint32_t a){return memory.at(a);}uint8_t ReadByte(uint32_t a){return value.at(a-0x3000);}
void PutStr(uint32_t,const std::string& s){buffer=s;}
uint32_t CallGuest(Ctx& c,uint32_t va,std::initializer_list<uint32_t> args){assert(c.ecx==0x2000);if(va==0x6F5FAF10){assert(args.size()==3);memory[0x6FACE67C]=0;return 0;}++calls;if(va==0x6F615810){assert(args.size()==4);value="";}else{assert(va==0x6F615700||va==0x6F615B50);value=buffer;}memory[0x21e8]=value.size();c.eax=99;c.ecx=123;c.esp-=100;return 0;}
namespace hle {uint64_t token=1;uint64_t CurrentNativeTouchToken(){return token;}}
namespace gen {
void f_6F615940(Ctx&);void f_6F594CB0(Ctx&);void f_6F6162C0(Ctx&);void f_6F6159B0(Ctx&);
void f_6F615940_lifted(Ctx& c){c.eax=17;c.esp+=12;}
void f_6F594CB0_lifted(Ctx& c){c.eax=1;c.esp+=12;}
void f_6F6162C0_lifted(Ctx& c){c.eax=1;c.esp+=8;}
void f_6F6159B0_lifted(Ctx& c){c.eax=8;}
}
}
uint64_t token;unsigned prompts=0;
void prompt(uint64_t t,const std::string& s,size_t n){token=t;++prompts;assert(s=="Nuke Hour"&&n==15);}
int main(){using namespace recomp;using namespace refrozen::ios;memory={{0x6FACE67C,0x2000},{0x1004,0x4000},{0x4010,0x201},{0x2000,0x6F95CA6C},{0x21e4,0x3000},{0x21e8,9},{0x21f0,15}};gameTextPrompt.store(prompt);Ctx c{};
value="";memory[0x21e8]=0;memory[0x527c]=0x2000;c.ecx=0x5000;c.esp=0x1000;
gen::f_6F594CB0(c);assert(value=="Nuke Hour"&&c.eax==1&&c.esp==0x100c);calls=0;
c.ecx=0x2000;c.esp=0x1000;
gen::f_6F615940(c);assert(prompts==1&&c.eax==17&&c.esp==0x100c);assert(gameTextSession.submit(token,"Air"));auto saved=c;PumpGameText(c);assert(value=="Air"&&calls==2&&c.eax==saved.eax&&c.ecx==saved.ecx&&c.esp==saved.esp);PumpGameText(c);assert(calls==2&&memory[0x6FACE67C]==0);
value="Nuke Hour";memory[0x21e8]=9;c.ecx=0x2000;c.esp=0x1000;hle::token=0;gen::f_6F615940(c);assert(prompts==1);hle::token=1;c.esp=0x1000;gen::f_6F615940(c);assert(prompts==2);assert(gameTextSession.submit(token,"New"));c.ecx=0x2000;gen::f_6F6159B0(c);PumpGameText(c);assert(calls==2&&value=="Nuke Hour");
c.ecx=0x2000;c.esp=0x1000;gen::f_6F615940(c);assert(gameTextSession.submit(token,"New"));thread.tid=8;PumpGameText(c);assert(calls==2);thread.tid=7;value="Changed";memory[0x21e8]=7;PumpGameText(c);assert(calls==2);
c.ecx=0x2000;c.esp=0x1000;value="Nuke Hour";memory[0x21e8]=9;memory[0x6FACE67C]=0x2000;gen::f_6F615940(c);gameTextSession.cancel(token);PumpGameText(c);assert(value=="Nuke Hour"&&calls==2&&memory[0x6FACE67C]==0);
}
''')
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-fsanitize=address,undefined','-Wall','-Wextra','-Werror','-I'+str(o/'shim'),'-I'+str(r/'platform/ios/game'),'-I'+str(r/'tools/x86recomp/src'),str(o/'test.cpp'),str(r/'platform/ios/game/TouchTextBridge.cpp'),'-o',str(o/'test')],check=True,timeout=45)
subprocess.run([str(o/'test')],check=True,timeout=10);print('PASS actual wrappers: native tap only, original return, replace, context restoration, focus loss, owner thread, stale text')
