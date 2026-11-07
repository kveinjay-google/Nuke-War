#!/usr/bin/env python3
"""Real lifted atomic guest SEH regression; offset cases are diagnostic until accepted."""
import sys, pathlib, subprocess, os, struct, argparse, shlex
p=argparse.ArgumentParser()
p.add_argument("--prototype",action="store_true")
p.add_argument("--lto",action="store_true")
p.add_argument("--runtime-dir",type=pathlib.Path)
p.add_argument('--operation', choices=['inc32','dec32','xadd32','xchg32','cmp32','cmp32fail','cmp64','cmp64fail'], required=True)
p.add_argument("--out-root", type=pathlib.Path, help="Isolate red/green evidence and concurrent matrices")
def operand_offset(value):
    offset = int(value, 0)
    # Keep even the widest result read inside the existing 16 KiB reservation.
    if not 0 <= offset <= 0x3ff8:
        raise argparse.ArgumentTypeError("offset must be between 0 and 0x3ff8")
    return offset
p.add_argument("--offset", type=operand_offset, default=0)
p.add_argument("--mode", type=int, action="append", choices=[0,1,2,3,4,5,16,17,32,33,65,97,128,129,256,512,513,1024,1025])
a=p.parse_args()
operations = {
 'inc32': ('mov eax,7\n lock inc dword ptr [0x20000000]', 1, 7, 0, 1),
 'dec32': ('mov eax,7\n lock dec dword ptr [0x20000000]', 0xffffffff, 7, 0, 0x95),
 'xadd32': ('mov eax,1\n lock xadd dword ptr [0x20000000],eax', 1, 0, 0, 0),
 'xchg32': ('mov eax,9\n xchg dword ptr [0x20000000],eax', 9, 0, 0, 1),
 'cmp32': ('xor eax,eax\n mov edx,9\n push 0x203\n popfd\n lock cmpxchg dword ptr [0x20000000],edx', 9, 0, 9, 0x44),
 'cmp32fail': ('mov eax,2\n mov edx,9\n lock cmpxchg dword ptr [0x20000000],edx', 0, 0, 9, 0),
 'cmp64': ('mov eax,0\n mov edx,0\n mov ebx,9\n mov ecx,1\n lock cmpxchg8b qword ptr [0x20000000]', 0x100000009, 0, 0, 0x41),
 'cmp64fail': ('mov eax,2\n mov edx,1\n mov ebx,9\n mov ecx,1\n lock cmpxchg8b qword ptr [0x20000000]', 0, 0, 0, 1),
}
operation, expected_memory, expected_eax, expected_edx, expected_flags = operations[a.operation]
operand = 0x20000000 + a.offset
operation = operation.replace("0x20000000", hex(operand))
root=pathlib.Path(os.environ.get('REFROZEN_ROOT',pathlib.Path(__file__).resolve().parents[1]));
x86=pathlib.Path(os.environ.get('REFROZEN_X86RECOMP',root/'tools/x86recomp'));
lifter=pathlib.Path(os.environ['REFROZEN_X86RECOMP_BUILD'])/'tools/lifter/recomp_lift' if 'REFROZEN_X86RECOMP_BUILD' in os.environ else root/'build/host-tools/lifter/recomp_lift'; sys.path.insert(0,str(root/'tests')); import test_loader as t
out=(a.out_root or root/'build/ios-atomic-boundary')/(a.operation + (f'-offset{a.offset}' if a.offset else '')); out.mkdir(parents=True,exist_ok=True); sym=out/'sym';sym.mkdir(exist_ok=True)
d=t.Data(t.EXE); iat,imp=d.imports([('kernel32.dll',['VirtualAlloc','VirtualFree','ExitProcess']),('faulttest.dll',['Mode','Finish','Touch','Callback','Repair'])]); K=lambda n:hex(iat[('kernel32.dll',n)]); H=lambda n:hex(iat[('faulttest.dll',n)])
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
 call dword ptr [{K('ExitProcess')}]
 .org 0x100
leaf:
 push 0x203
 popfd
 mov edx,0
 {operation}
 mov dword ptr [0x402F20],eax
 mov dword ptr [0x402F28],edx
 pushfd
 pop dword ptr [0x402F24]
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
 cmp dword ptr [eax+0x18],{hex(operand)}
 jne invalid
 cmp dword ptr [eax+0x14],1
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
 test dword ptr [0x402F00],1664
 jz commit_primary
 call dword ptr [{H('Repair')}]
 xor eax,eax
 ret 16
commit_primary:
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
 jmp invalid_detail
unwind:
 mov ebp,dword ptr [esp+8]
 add ebp,8
 mov eax,0x401500
 jmp resume_site
 .org 0x3F0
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
 call dword ptr [{K('ExitProcess')}]
 .org 0x600
invalid_detail:
 mov dword ptr [0x402F0C],1
 mov edx,dword ptr [eax]
 mov dword ptr [0x402F30],edx
 mov edx,dword ptr [eax+0x14]
 mov dword ptr [0x402F34],edx
 mov edx,dword ptr [eax+0x18]
 mov dword ptr [0x402F38],edx
 jmp dispatch
'''
(out/'m.s').write_text('.intel_syntax noprefix\n.text\n'+src)
subprocess.run(['xcrun','clang','-target','i386-unknown-linux-gnu','-c',str(out/'m.s'),'-o',str(out/'m.o')],check=True)
elf=(out/'m.o').read_bytes(); shoff=struct.unpack_from('<I',elf,32)[0]; shsize,nsh,idx=struct.unpack_from('<HHH',elf,46)
headers=[struct.unpack_from('<10I',elf,shoff+j*shsize) for j in range(nsh)]; st=headers[idx]; names=elf[st[4]:st[4]+st[5]]
text=next(elf[h[4]:h[4]+h[5]] for h in headers if names[h[0]:].split(b'\0')[0]==b'.text'); (out/'t.exe').write_bytes(t.image(t.EXE,text,d,False,imp))
(sym/'functions.tsv').write_text('entry\tmin\tmax\tchunks\tthunk\tnoreturn\tcallconv\tname\n'+''.join(f'{a:08X}\t{a:08X}\t{a:08X}\t1\t0\t0\t__stdcall\tFUN_{a:08X}\n' for a in [0x401000,0x401100,0x401200,0x401300,0x401500]))
(sym/'jumptables.tsv').write_text('jmp\ttargets\n');(sym/'exports.tsv').write_text('va\tkind\tmangled\tdemangled\n');(sym/'m.manifest').write_text('resume 004013F0\n')
subprocess.run([str(lifter),'--exe',str(out/'t.exe'),'--symbols',str(sym),'--manifest',str(sym/'m.manifest'),'--out',str(out/'lifted')],check=True)
(out/'harness.cpp').write_text(r'''
#include "runtime/runtime.h"
#include "runtime/hle/hle.h"
#include <cstdio>
#include <cstdlib>
#include <sys/mman.h>
static int mode, finished, touched;
static uint32_t Mode(recomp::Ctx&) {
 if (mode & 256) {
   if (!recomp::g_proc->mem.Commit(0x20000000, 0x4000, recomp::Prot::RW)) std::abort();
 }
 if (mode & (512 | 1024)) {
   auto& mem = recomp::g_proc->mem;
   if (!mem.Commit(0x20000000, 0x4000, recomp::Prot::RW) ||
       !mem.Protect(0x20000000, 0x1000, (mode & 512) ? recomp::Prot::R : recomp::Prot::None)) std::abort();
 }
 if (mode & 128) {
   auto& mem = recomp::g_proc->mem;
   if (!mem.Commit(0x20000000, 0x4000, recomp::Prot::RW) ||
       mprotect(mem.ptr(0x20000000), mem.host_page_size(), PROT_READ)) std::abort();
 }
 return mode;
}
static uint32_t Finish(recomp::Ctx& c) {
 ++finished;
 unsigned resumed=recomp::hle::Arg(c,0);
 unsigned faults=recomp::Rd32(0x402F08), invalid=recomp::Rd32(0x402F0C);
 std::fprintf(stderr,"FINISH mode=%d touched=%d resumed=%u hle_depth=%d\n",mode,touched,resumed,recomp::hle::t_hle_depth);
 std::fprintf(stderr,"FAULT_RESULT count=%u invalid=%u code=%08x access=%u address=%08x\n", faults, invalid, recomp::Rd32(0x402F30), recomp::Rd32(0x402F34), recomp::Rd32(0x402F38));
 if (faults!=unsigned((mode&256) ? 0 : 1+bool(mode&32)+bool(mode&64)) || invalid || resumed!=unsigned(mode&1) || recomp::hle::t_hle_depth!=1 || touched!=int((mode&2)!=0 && !(mode&16))) std::abort();
 if (!(mode & 1)) {
   const auto flags = recomp::Rd32(0x402F24) & 0x8d5;
   if (recomp::Rd64(0x20000000) != EXPECT_MEMORY ||
       recomp::Rd32(0x402F20) != EXPECT_EAX || recomp::Rd32(0x402F28) != EXPECT_EDX ||
       flags != EXPECT_FLAGS) {
     std::fprintf(stderr,"BAD_RESULT memory=%llx eax=%x edx=%x flags=%x\n",
       (unsigned long long)recomp::Rd64(0x20000000),recomp::Rd32(0x402F20),recomp::Rd32(0x402F28),flags);
     std::abort();
   }
 }
 return 0;
}
static uint32_t Repair(recomp::Ctx&) {
 auto& mem = recomp::g_proc->mem;
 if (mode & (512 | 1024)) {
   if (!mem.Protect(0x20000000, 0x1000, recomp::Prot::RW)) std::abort();
 } else if (mprotect(mem.ptr(0x20000000), mem.host_page_size(), PROT_READ | PROT_WRITE)) std::abort();
 return 0;
}
static uint32_t Touch(recomp::Ctx&) { ++touched; return 0; }
static uint32_t Callback(recomp::Ctx& c) { return recomp::CallGuest(c,recomp::hle::Arg(c,0),{}); }
static recomp::hle::Registrar a("faulttest.dll","Mode",0,Mode),b("faulttest.dll","Finish",1,Finish),c("faulttest.dll","Touch",0,Touch),d("faulttest.dll","Callback",1,Callback),e("faulttest.dll","Repair",0,Repair);
int main(int argc,char** argv) { mode=std::atoi(argv[2]); recomp::GameConfig g;g.id="faulttest";g.guest_dir="C:\\T";g.exe_name="t.exe";int r=recomp::RunProcess(g,argv[1],std::string(argv[1]).substr(0,std::string(argv[1]).find_last_of('/'))," ");return r?r:finished!=1; }
''')

harness = (out/'harness.cpp').read_text().replace('recomp::Rd64(0x20000000)', f'recomp::Rd64({hex(operand)})')
for name, value in [('MEMORY',expected_memory),('EAX',expected_eax),('EDX',expected_edx),('FLAGS',expected_flags)]:
    harness = harness.replace('EXPECT_' + name, hex(value) + 'ULL')
(out/'harness.cpp').write_text(harness)
include=x86/'src' 
runtime=a.runtime_dir or pathlib.Path(os.environ.get('REFROZEN_X86RECOMP_BUILD',root/'build/macos-fault-release/x86recomp'))
extra=[]
if a.prototype:
    extra=[str(x86/'src/runtime/faultable_copy_arm64.S')]
binary=out/('prototype' if a.prototype else 'original')
if a.lto: binary=binary.with_name(binary.name+'-lto')
command=['xcrun','clang++','-std=c++20','-O2','-fnon-call-exceptions','-fno-strict-aliasing','-fno-omit-frame-pointer','-mno-omit-leaf-frame-pointer']
if a.lto: command+=['-flto']
if a.prototype: command+=['-DRECOMP_FAULTABLE_MEMORY=1']
command+=['-I',str(include),'-I',str(x86/'src'),str(out/'harness.cpp'),*[str(v) for v in sorted((out/'lifted').glob('*.cpp'))],str(x86/'src/runtime/lifted_table.cpp'),*extra,'-L',str(runtime),'-lrecomp_runtime','-lrecomp_x87','-lrecomp_image','-Wl,-rpath,'+str(runtime),'-o',str(binary)]
(out/(binary.name+'-command.txt')).write_text(shlex.join(command)+'\n')
subprocess.run(command,check=True,timeout=120)
failed=[]
# bit0 unwind/continue; bit1 nonleaf/leaf; bit2 indirect/direct;
# bit3 read/write; bit4 real HLE CallGuest callback.
modes = a.mode or [0,1,2,3,4,5,16,17,32,33,65,97,128,129]
for mode in modes:
    command=['/opt/homebrew/bin/python3','-I',str(root/'scripts/ios/run_bounded.py'),'--seconds','15','--threads','32',str(binary),str(out/'t.exe'),str(mode)]
    result=subprocess.run(command,capture_output=True,text=True,timeout=20)
    (out/f'{binary.name}-{mode}.log').write_text(result.stdout+result.stderr)
    print(f'{binary.name} mode={mode} exit={result.returncode}',flush=True)
    if result.returncode: failed.append(mode)
print('FAIL modes='+str(failed) if failed else f'PASS {len(modes)} full-runtime atomic cases: {a.operation} offset={a.offset}')
raise SystemExit(bool(failed))
