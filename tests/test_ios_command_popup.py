#!/usr/bin/env python3
from pathlib import Path
import os, subprocess,sys
root=Path(os.environ.get('REFROZEN_ROOT',Path(__file__).resolve().parents[1]))
source=Path(os.environ.get('REFROZEN_POPUP_SOURCE',root/'platform/ios/game'))
out=root/'build/command-popup-tests';out.mkdir(parents=True,exist_ok=True)
cmd=['xcrun','clang++','-std=c++20','-O2','-Wall','-Wextra','-Werror','-fsanitize=address,undefined','-fno-sanitize-recover=all','-I'+str(source),str(root/'tests/ios/command_popup.cpp'),'-o',str(out/'model')]
subprocess.run(cmd,check=True,timeout=45)
subprocess.run([sys.executable,'-I',str(root/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(out/'model')],check=True,timeout=15)

# Compile the production bridge. Only external guest-memory, SDL and GPU
# boundaries are doubled; snapshot, rate limiting, queue and dispatch are real.
shim=out/'shim';(shim/'runtime/hle').mkdir(parents=True,exist_ok=True)
(shim/'runtime/runtime.h').write_text('#pragma once\n#include "runtime/ctx.h"\n#include <initializer_list>\nnamespace recomp {uint32_t CallGuest(Ctx&,uint32_t,std::initializer_list<uint32_t>);uint32_t Rd32(uint32_t);void Wr32(uint32_t,uint32_t);extern void* g_proc;bool EvalGuestExpr(const char*,uint32_t*); }\n')
(shim/'runtime/hle/present.h').write_text('#pragma once\n#include <atomic>\n#include <cstdint>\n#include <memory>\nnamespace recomp::gfx {struct Rect {int left,top,right,bottom;};enum class Format{X8R8G8B8};struct Presentation {int src_w,src_h,out_w,out_h;Rect rect;};Presentation LastPresentation();class Device {public:virtual ~Device()=default;std::shared_ptr<const void> life=std::make_shared<int>(0);std::weak_ptr<const void> ReadBackLifetime()const{return life;}virtual uint32_t StartReadBack(const Rect&)=0;virtual bool ReadBackReady(uint32_t)=0;virtual void FinishReadBack(uint32_t,void*,uint32_t,Format)=0;virtual void ReadBack(const Rect&,void*,uint32_t,Format)=0;};}\nnamespace recomp::hle {using PresentObserver=void(*)(gfx::Device&,int,int);inline std::atomic<PresentObserver> presentObserver{nullptr};}\n')
cmd=['xcrun','clang++','-std=c++20','-O2','-Wall','-Wextra','-Werror','-fsanitize=address,undefined','-fno-sanitize-recover=all','-I'+str(shim),'-I'+str(source),'-I'+str(Path(os.environ.get('REFROZEN_X86RECOMP',root/'tools/x86recomp'))/'src'),'-I'+str(root/'tools/ios-media/include'),str(root/'tests/ios/command_popup_bridge.cpp'),str(source/'CommandPopup.cpp'),'-o',str(out/'bridge')]
subprocess.run(cmd,check=True,timeout=45)
subprocess.run([sys.executable,'-I',str(root/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(out/'bridge')],check=True,timeout=15)
# Extract and execute the unmodified runtime helper; boundaries are Win32
# bookkeeping and the original wndproc. No copy of the helper is maintained.
runtime=Path(os.environ.get('REFROZEN_X86RECOMP',root/'tools/x86recomp'))
text=(runtime/'src/runtime/hle/user32_window.cpp').read_text()
a=text.index('void ClickNativeCommand(');b=text.index('\nnamespace {',a)
fixture=(root/'tests/ios/command_popup_runtime.cpp.in').read_text().replace('@HELPER@',text[a:b])
(out/'runtime.cpp').write_text(fixture)
cmd=['xcrun','clang++','-std=c++20','-O2','-Wall','-Wextra','-Werror','-fsanitize=address,undefined','-fno-sanitize-recover=all','-I'+str(runtime/'src'),'-I'+str(root/'tools/ios-media/include'),str(out/'runtime.cpp'),'-o',str(out/'runtime')]
subprocess.run(cmd,check=True,timeout=45)
subprocess.run([sys.executable,'-I',str(root/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(out/'runtime')],check=True,timeout=15)
