#!/usr/bin/env python3
"""Real lifted guest SEH diagnostic; default preserves optimized leaf failure.

--prototype makes generated scalar Rd/Wr call an opaque assembled memory
boundary. This is an experiment, not a production implementation: x87, SIMD,
string, atomic accesses and HLE bulk memory paths need a complete design.
"""
import sys, pathlib, subprocess, os, struct, argparse, shlex
p=argparse.ArgumentParser()
p.add_argument("--emit-only",action="store_true",help="Generate the portable guest fault fixture without compiling or executing it")
p.add_argument("--output-dir",type=pathlib.Path,help="isolated fixture and evidence directory")
p.add_argument("--wrapped-functions",action="store_true",help="exercise existing manifest replacements for leaf/nonleaf through original lifted bodies")
p.add_argument("--native-touch",action="store_true",help="verify native callback provenance through real lifted SEH and Resume")
p.add_argument("--prototype",action="store_true")
p.add_argument("--lto",action="store_true")
p.add_argument("--thread-exit",action="store_true",help="real ExitThread returns from RunProcess and verifies signal-stack cleanup")
p.add_argument("--runtime-dir",type=pathlib.Path)
a=p.parse_args()
root=pathlib.Path(os.environ.get('REFROZEN_ROOT',pathlib.Path(__file__).resolve().parents[1]));
x86=pathlib.Path(os.environ.get('REFROZEN_X86RECOMP',root/'tools/x86recomp'));
lifter=pathlib.Path(os.environ['REFROZEN_X86RECOMP_BUILD'])/'tools/lifter/recomp_lift' if 'REFROZEN_X86RECOMP_BUILD' in os.environ else root/'build/host-tools/lifter/recomp_lift'; sys.path.insert(0,str(root/'tests')); import test_loader as t
out=a.output_dir or root/'build/fault-runtime/generated'; out.mkdir(parents=True,exist_ok=True); sym=out/'sym';sym.mkdir(exist_ok=True)
exit_import='ExitThread' if a.thread_exit else 'ExitProcess'
d=t.Data(t.EXE); iat,imp=d.imports([('kernel32.dll',['VirtualAlloc','VirtualFree',exit_import]),('faulttest.dll',['Mode','Finish','Touch','Callback']+(['CheckOrigin'] if a.native_touch else []))]); K=lambda n:hex(iat[('kernel32.dll',n)]); H=lambda n:hex(iat[('faulttest.dll',n)])
src=f'''
main:
 push ebp
 mov ebp,esp
 push 4
 push 0x2000
 push 0x4000
 push 0x20000000
 call dword ptr [{K('VirtualAlloc')}]
 push 4
 push 0x2000
 push 0x4000
 push 0x21000000
 call dword ptr [{K('VirtualAlloc')}]
 call dword ptr [{H('Mode')}]
 mov dword ptr [0x402F00],eax
 push 0x401300
 push dword ptr fs:[0]
 mov dword ptr fs:[0],esp
 test eax,16
 jnz callback
 test eax,4
 jnz indirect
 test eax,2
 jnz direct_nonleaf
 call leaf
 jmp done
direct_nonleaf:
 call nonleaf
 jmp done
indirect:
 mov ecx,0x401100
 test eax,2
 jz doindirect
 mov ecx,0x401200
doindirect:
 call ecx
 jmp done
callback:
 push 0x401100
 call dword ptr [{H('Callback')}]
done:
 mov eax,dword ptr [ebp-8]
 mov dword ptr fs:[0],eax
 mov esp,ebp
 pop ebp
 push 0
 call dword ptr [{H('Finish')}]
 push 0
 call dword ptr [{K(exit_import)}]
 .org 0x100
leaf:
 test dword ptr [0x402F00],8
 jnz reading
 mov dword ptr [0x20000000],0x12345678
 ret
reading:
 mov eax,dword ptr [0x20000000]
 ret
 .org 0x200
nonleaf:
 call dword ptr [{H('Touch')}]
 call leaf
 ret
 .org 0x300
handler:
 inc dword ptr [0x402F08]
 mov eax,dword ptr [esp+4]
 cmp dword ptr [eax],0xC0000005
 jne invalid
 cmp dword ptr [eax+0x10],2
 jne invalid
 cmp dword ptr [eax+0x18],0x21000000
 je check_nested
 cmp dword ptr [eax+0x18],0x20000000
 jne invalid
 mov ecx,dword ptr [0x402F00]
 shr ecx,3
 and ecx,1
 xor ecx,1
 cmp dword ptr [eax+0x14],ecx
 jne invalid
 jmp check_primary
check_nested:
 test dword ptr [0x402F00],32
 jz invalid
 cmp dword ptr [eax+0x14],1
 jne invalid
 jmp nested
check_primary:
 test dword ptr [0x402F00],32
 jz dispatch
 mov dword ptr [0x21000000],0x2468
dispatch:
 test dword ptr [0x402F00],1
 jnz unwind
 push 4
 push 0x1000
 push 0x4000
 push 0x20000000
 call dword ptr [{K('VirtualAlloc')}]
 xor eax,eax
 ret 16
nested:
 push 4
 push 0x1000
 push 0x4000
 push 0x21000000
 call dword ptr [{K('VirtualAlloc')}]
 xor eax,eax
 ret 16
invalid:
 mov dword ptr [0x402F0C],1
 jmp dispatch
unwind:
 mov ebp,dword ptr [esp+8]
 add ebp,8
 mov eax,0x401500
 jmp resume_site
 .org 0x3E0
resume_site:
 jmp eax
 .org 0x500
continuation:
 test dword ptr [0x402F00],64
 jz finish_continuation
 cmp dword ptr [0x402F10],0
 jne finish_continuation
 inc dword ptr [0x402F10]
 push 0x4000
 push 0x4000
 push 0x20000000
 call dword ptr [{K('VirtualFree')}]
 call leaf
finish_continuation:
 mov eax,dword ptr [ebp-8]
 mov dword ptr fs:[0],eax
 mov esp,ebp
 pop ebp
 push 1
 call dword ptr [{H('Finish')}]
 push 0
 call dword ptr [{K(exit_import)}]
'''
if a.native_touch:
    origin = lambda stage: f" push {stage}\n call dword ptr [{H('CheckOrigin')}]\n"
    src = src.replace('leaf:\n test', 'leaf:\n'+origin(1)+' test')
    post = ' push eax\n'+origin(1)+' pop eax\n ret'
    src = src.replace(' mov dword ptr [0x20000000],0x12345678\n ret', ' mov dword ptr [0x20000000],0x12345678\n'+post)
    src = src.replace(' mov eax,dword ptr [0x20000000]\n ret', ' mov eax,dword ptr [0x20000000]\n'+post)
    src = src.replace('handler:\n inc', 'handler:\n'+origin(2)+' inc')
    src = src.replace('continuation:\n test', 'continuation:\n'+origin(3)+' test')
(out/'m.s').write_text('.intel_syntax noprefix\n.text\n'+src)
subprocess.run(['xcrun','clang','-target','i386-unknown-linux-gnu','-c',str(out/'m.s'),'-o',str(out/'m.o')],check=True)
elf=(out/'m.o').read_bytes(); shoff=struct.unpack_from('<I',elf,32)[0]; shsize,nsh,idx=struct.unpack_from('<HHH',elf,46)
headers=[struct.unpack_from('<10I',elf,shoff+j*shsize) for j in range(nsh)]; st=headers[idx]; names=elf[st[4]:st[4]+st[5]]
text=next(elf[h[4]:h[4]+h[5]] for h in headers if names[h[0]:].split(b'\0')[0]==b'.text'); (out/'t.exe').write_bytes(t.image(t.EXE,text,d,False,imp))
(sym/'functions.tsv').write_text('entry\tmin\tmax\tchunks\tthunk\tnoreturn\tcallconv\tname\n'+''.join(f'{a:08X}\t{a:08X}\t{a:08X}\t1\t0\t0\t__stdcall\tFUN_{a:08X}\n' for a in [0x401000,0x401100,0x401200,0x401300,0x401500]))
(sym/'jumptables.tsv').write_text('jmp\ttargets\n');(sym/'exports.tsv').write_text('va\tkind\tmangled\tdemangled\n');(sym/'m.manifest').write_text('resume 004013E0\n'+('replace 00401100\nreplace 00401200\n' if a.wrapped_functions else ''))
subprocess.run([str(lifter),'--exe',str(out/'t.exe'),'--symbols',str(sym),'--manifest',str(sym/'m.manifest'),'--out',str(out/'lifted')],check=True)
(out/'harness.cpp').write_text(r'''
#include "runtime/runtime.h"
#include "runtime/hle/hle.h"
#include <cstdio>
#include <cstdlib>
static int mode, finished, touched;
static uint32_t Mode(recomp::Ctx&) { return mode; }
static uint32_t Finish(recomp::Ctx& c) {
 ++finished;
 unsigned resumed=recomp::hle::Arg(c,0);
 unsigned faults=recomp::Rd32(0x402F08), invalid=recomp::Rd32(0x402F0C);
 std::fprintf(stderr,"FINISH mode=%d touched=%d resumed=%u hle_depth=%d\n",mode,touched,resumed,recomp::hle::t_hle_depth);
 if (faults!=unsigned(1+bool(mode&32)+bool(mode&64)) || invalid || resumed!=unsigned(mode&1) || recomp::hle::t_hle_depth!=1 || touched!=int((mode&2)!=0 && !(mode&16))) std::abort();
 return 0;
}
static uint32_t Touch(recomp::Ctx&) { ++touched; return 0; }
static uint32_t Callback(recomp::Ctx& c) { return recomp::CallGuest(c,recomp::hle::Arg(c,0),{}); }
static recomp::hle::Registrar a("faulttest.dll","Mode",0,Mode),b("faulttest.dll","Finish",1,Finish),c("faulttest.dll","Touch",0,Touch),d("faulttest.dll","Callback",1,Callback);
int main(int argc,char** argv) { mode=std::atoi(argv[2]); recomp::GameConfig g;g.id="faulttest";g.guest_dir="C:\\T";g.exe_name="t.exe";int r=recomp::RunProcess(g,argv[1],std::string(argv[1]).substr(0,std::string(argv[1]).find_last_of('/'))," ");return r?r:finished!=1; }
''')


if a.native_touch:
    harness=out/'harness.cpp'
    text=harness.read_text()
    text=text.replace('#include "runtime/hle/hle.h"', '#include "runtime/hle/hle.h"\n#include "runtime/hle/native_touch_dispatch.h"')
    text=text.replace('static int mode, finished, touched;', 'static int mode, finished, touched;\nstatic unsigned origin_stages;')
    text=text.replace(' ++finished;', ' ++finished;\n if(recomp::hle::CurrentNativeTouchToken() || (origin_stages&6)!=6 || ((mode&1) && !(origin_stages&8))) std::abort();')
    old='static uint32_t Callback(recomp::Ctx& c) { return recomp::CallGuest(c,recomp::hle::Arg(c,0),{}); }'
    new=r'''static uint32_t CheckOrigin(recomp::Ctx& c) {
 unsigned stage=recomp::hle::Arg(c,0);
 uint64_t expected=(stage==1 && (mode&16))?41:0;
 uint64_t token=recomp::hle::CurrentNativeTouchToken();
 std::fprintf(stderr,"PROVENANCE stage=%u token=%llu expected=%llu\n",stage,(unsigned long long)token,(unsigned long long)expected);
 if(stage<1 || stage>3 || token!=expected) std::abort();
 origin_stages|=1u<<stage;return 0;
}
static recomp::hle::Registrar origin("faulttest.dll","CheckOrigin",1,CheckOrigin);
static uint32_t Callback(recomp::Ctx& c) {
 if(recomp::hle::CurrentNativeTouchToken()) std::abort();
 uint32_t result=recomp::CallGuestWithNativeTouch(c,recomp::hle::Arg(c,0),{},41);
 if(recomp::hle::CurrentNativeTouchToken()) std::abort();
 return result;
}'''
    assert old in text
    harness.write_text(text.replace(old,new))


if a.wrapped_functions:
    harness=out/'harness.cpp'
    text=harness.read_text().replace('#include <cstdlib>', '#include <cstdlib>\n#include <exception>\n#include "runtime/hle/native_touch_dispatch.h"')
    observer=r"""
static unsigned wrapped_leaf,wrapped_nonleaf,wrapped_depth,wrapped_unwind;
struct WrappedScope {
 uint64_t token=recomp::hle::CurrentNativeTouchToken();
 int uncaught=std::uncaught_exceptions();
 explicit WrappedScope(unsigned& entries) { ++entries;++wrapped_depth; }
 ~WrappedScope() {
  if(recomp::hle::CurrentNativeTouchToken()!=token || !wrapped_depth) std::abort();
  --wrapped_depth;
  if(std::uncaught_exceptions()>uncaught) ++wrapped_unwind;
 }
};
namespace recomp::gen {
void f_00401100_lifted(Ctx&);void f_00401200_lifted(Ctx&);
void f_00401100(Ctx& c) { WrappedScope observer(wrapped_leaf);f_00401100_lifted(c); }
void f_00401200(Ctx& c) { WrappedScope observer(wrapped_nonleaf);f_00401200_lifted(c); }
}
"""
    text=text.replace('static int mode, finished, touched;',observer+'\nstatic int mode, finished, touched;')
    text=text.replace(' ++finished;',r""" ++finished;
 unsigned nonleaf=unsigned((mode&2)!=0 && !(mode&16));
 // Bit64 deliberately re-enters leaf after the first GuestResume continuation.
 unsigned leaf=1+unsigned(bool(mode&64));
 unsigned unwind=(mode&1)?leaf+nonleaf:0;
 std::fprintf(stderr,"WRAPPED leaf=%u nonleaf=%u depth=%u unwind=%u expected_unwind=%u\n",wrapped_leaf,wrapped_nonleaf,wrapped_depth,wrapped_unwind,unwind);
 if(wrapped_leaf!=leaf || wrapped_nonleaf!=nonleaf || wrapped_depth || wrapped_unwind!=unwind) std::abort();""")
    harness.write_text(text)


if a.thread_exit:
    harness=out/'harness.cpp'
    text=harness.read_text().replace('#include <cstdlib>', '#include <cstdlib>\n#include <signal.h>\n#include <mach/mach.h>\n#include <mach/mach_vm.h>')
    text=text.replace('static int mode, finished, touched;', 'static int mode, finished, touched;\nstatic stack_t signal_stack;')
    text=text.replace(' ++finished;', ' sigaltstack(nullptr,&signal_stack);\n ++finished;')
    text=text.replace('int r=recomp::RunProcess', 'stack_t before{};sigaltstack(nullptr,&before);int r=recomp::RunProcess')
    text=text.replace('return r?r:finished!=1;', r"""stack_t after{};sigaltstack(nullptr,&after);
 bool same=(before.ss_flags&SS_DISABLE)==(after.ss_flags&SS_DISABLE) && ((before.ss_flags&SS_DISABLE)||(before.ss_sp==after.ss_sp && before.ss_size==after.ss_size));
 mach_vm_address_t address=reinterpret_cast<uintptr_t>(signal_stack.ss_sp);mach_vm_size_t size=0;
 vm_region_basic_info_data_64_t info{};mach_msg_type_number_t count=VM_REGION_BASIC_INFO_COUNT_64;mach_port_t object=MACH_PORT_NULL;
 auto rc=mach_vm_region(mach_task_self(),&address,&size,VM_REGION_BASIC_INFO_64,reinterpret_cast<vm_region_info_t>(&info),&count,&object);
 if(MACH_PORT_VALID(object))mach_port_deallocate(mach_task_self(),object);
 bool mapped=rc==KERN_SUCCESS && address<=reinterpret_cast<uintptr_t>(signal_stack.ss_sp) && reinterpret_cast<uintptr_t>(signal_stack.ss_sp)-address<size;
 if(!same || mapped) {std::fprintf(stderr,"FAIL signal-stack restoration same=%d mapped=%d\n",same,mapped);std::abort();}
 std::fprintf(stderr,"PASS real ExitThread signal-stack restored and mapping released\n");return r?r:finished!=1;""")
    harness.write_text(text)

if a.emit_only:
    print('PASS portable guest SEH fixture generated:',out)
    raise SystemExit(0)

include=x86/'src'
runtime=a.runtime_dir or pathlib.Path(os.environ.get('REFROZEN_X86RECOMP_BUILD',root/'build/macos-baseline/x86recomp'))
extra=[]
if a.prototype:
    extra=[str(x86/'src/runtime/faultable_copy_arm64.S')]
binary=out/('prototype' if a.prototype else 'original')
if a.lto: binary=binary.with_name(binary.name+'-lto')
if a.native_touch: binary=binary.with_name(binary.name+'-native-touch')
if a.wrapped_functions: binary=binary.with_name(binary.name+'-wrapped')
if a.thread_exit: binary=binary.with_name(binary.name+'-thread-exit')
command=['xcrun','clang++','-std=c++20','-O2','-fnon-call-exceptions','-fno-strict-aliasing','-fno-omit-frame-pointer','-mno-omit-leaf-frame-pointer']
if a.lto: command+=['-flto']
if a.prototype: command+=['-DRECOMP_FAULTABLE_MEMORY=1']
command+=['-I',str(include),'-I',str(x86/'src'),str(out/'harness.cpp'),*[str(v) for v in sorted((out/'lifted').glob('*.cpp'))],str(x86/'src/runtime/lifted_table.cpp'),*extra,'-L',str(runtime),'-lrecomp_runtime','-lrecomp_x87','-lrecomp_image','-Wl,-rpath,'+str(runtime),'-o',str(binary)]
(out/(binary.name+'-command.txt')).write_text(shlex.join(command)+'\n')
subprocess.run(command,check=True,timeout=120)
failed=[]
# bit0 unwind/continue; bit1 nonleaf/leaf; bit2 indirect/direct;
# bit3 read/write; bit4 real HLE CallGuest callback.
for mode in [*range(16),16,17,32,33,40,41,65,73,97]:
    command=['/opt/homebrew/bin/python3','-I',str(root/'scripts/ios/run_bounded.py'),'--seconds','15','--threads','32',str(binary),str(out/'t.exe'),str(mode)]
    result=subprocess.run(command,capture_output=True,text=True,timeout=20)
    (out/f'{binary.name}-{mode}.log').write_text(result.stdout+result.stderr)
    print(f'{binary.name} mode={mode} exit={result.returncode}',flush=True)
    if result.returncode: failed.append(mode)
print('FAIL modes='+str(failed) if failed else 'PASS all 25 full-runtime guest fault cases')
raise SystemExit(bool(failed))
