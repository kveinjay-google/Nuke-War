#!/usr/bin/env python3
"""Generate owner-authored PE calling the actual kernel32 HLE import."""
import argparse, pathlib, struct, subprocess, sys
ROOT=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests'))
import test_loader as t
p=argparse.ArgumentParser();p.add_argument('--out',type=pathlib.Path,required=True)
a=p.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
sym=out/'sym';sym.mkdir(exist_ok=True)
lifter=ROOT/'build/host-tools/lifter/recomp_lift'
exit_import='ExitProcess'
d=t.Data(t.EXE); iat,imp=d.imports([('kernel32.dll',['VirtualAlloc','VirtualFree','VirtualProtect',exit_import,'InterlockedIncrement','InterlockedDecrement','InterlockedExchange','InterlockedCompareExchange']),('faulttest.dll',['Mode','Finish','Touch','Callback','HandlerSeen','Operation'])]); K=lambda n:hex(iat[('kernel32.dll',n)]); H=lambda n:hex(iat[('faulttest.dll',n)])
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
 call dword ptr [{H('Operation')}]
 mov dword ptr [0x402F30],eax
 call dword ptr [{H('Mode')}]
 mov dword ptr [0x402F00],eax
 test eax,896
 jz setup_handler
 push 4
 push 0x1000
 push 0x4000
 push 0x20000000
 call dword ptr [{K('VirtualAlloc')}]
 mov eax,dword ptr [0x402F00]
 test eax,640
 jz setup_handler
 mov edx,2
 test eax,512
 jz protect_page
 mov edx,1
protect_page:
 push 0x402F38
 push edx
 push 0x4000
 push 0x20000000
 call dword ptr [{K('VirtualProtect')}]
setup_handler:
 push 0x401300
 push dword ptr fs:[0]
 mov dword ptr fs:[0],esp
 call leaf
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
 test dword ptr [0x402F00],2
 jnz scalar_control
 cmp dword ptr [0x402F30],1
 je dec_op
 cmp dword ptr [0x402F30],2
 je xchg_op
 cmp dword ptr [0x402F30],3
 je cmp_op
 cmp dword ptr [0x402F30],4
 je cmp_fail_op
 push 0x20000000
 call dword ptr [{K('InterlockedIncrement')}]
 jmp store_result
dec_op:
 push 0x20000000
 call dword ptr [{K('InterlockedDecrement')}]
 jmp store_result
xchg_op:
 push 9
 push 0x20000000
 call dword ptr [{K('InterlockedExchange')}]
 jmp store_result
cmp_fail_op:
 push 2
 jmp compare
cmp_op:
 push 0
compare:
 push 9
 push 0x20000000
 call dword ptr [{K('InterlockedCompareExchange')}]
 jmp store_result
scalar_control:
 mov dword ptr [0x20000000],1
 mov eax,1
store_result:
 mov dword ptr [0x402F20],eax
 ret
 .org 0x200
unused:
 ret
 .org 0x300
handler:
 pushad
 call dword ptr [{H('HandlerSeen')}]
 popad
 inc dword ptr [0x402F08]
 mov eax,dword ptr [esp+4]
 cmp dword ptr [eax],0xC0000005
 jne invalid
 cmp dword ptr [eax+0x10],2
 jne invalid
 cmp dword ptr [eax+0x18],0x21000000
 je nested
 cmp dword ptr [eax+0x18],0x20000000
 jne invalid
 cmp dword ptr [eax+0x14],1
 jne invalid
 test dword ptr [0x402F00],96
 jz dispatch
 test dword ptr [0x402F00],64
 jnz scalar_nested
 push 0x21000000
 call dword ptr [{K('InterlockedIncrement')}]
 jmp dispatch
scalar_nested:
 mov dword ptr [0x21000000],1
 jmp dispatch
nested:
 test dword ptr [0x402F00],96
 jz invalid
 cmp dword ptr [eax+0x14],1
 jne invalid
 push 4
 push 0x1000
 push 0x4000
 push 0x21000000
 call dword ptr [{K('VirtualAlloc')}]
 xor eax,eax
 ret 16
invalid:
 mov dword ptr [0x402F0C],1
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
 mov eax,dword ptr [ebp-8]
 mov dword ptr fs:[0],eax
 mov esp,ebp
 pop ebp
 push 1
 call dword ptr [{H('Finish')}]
 push 0
 call dword ptr [{K(exit_import)}]
'''
(out/'m.s').write_text('.intel_syntax noprefix\n.text\n'+src)
subprocess.run(['xcrun','clang','-target','i386-unknown-linux-gnu','-c',str(out/'m.s'),'-o',str(out/'m.o')],check=True)
elf=(out/'m.o').read_bytes(); shoff=struct.unpack_from('<I',elf,32)[0]; shsize,nsh,idx=struct.unpack_from('<HHH',elf,46)
headers=[struct.unpack_from('<10I',elf,shoff+j*shsize) for j in range(nsh)]; st=headers[idx]; names=elf[st[4]:st[4]+st[5]]
text=next(elf[h[4]:h[4]+h[5]] for h in headers if names[h[0]:].split(b'\0')[0]==b'.text'); (out/'t.exe').write_bytes(t.image(t.EXE,text,d,False,imp))
(sym/'functions.tsv').write_text('entry\tmin\tmax\tchunks\tthunk\tnoreturn\tcallconv\tname\n'+''.join(f'{a:08X}\t{a:08X}\t{a:08X}\t1\t0\t0\t__stdcall\tFUN_{a:08X}\n' for a in [0x401000,0x401100,0x401200,0x401300,0x401500]))
(sym/'jumptables.tsv').write_text('jmp\ttargets\n');(sym/'exports.tsv').write_text('va\tkind\tmangled\tdemangled\n');(sym/'m.manifest').write_text('resume 004013E0\n')
subprocess.run([str(lifter),'--exe',str(out/'t.exe'),'--symbols',str(sym),'--manifest',str(sym/'m.manifest'),'--out',str(out/'lifted')],check=True)
