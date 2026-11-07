#!/usr/bin/env python3
"""Generate a single self-authored PE containing all eight real atomic operations."""
import argparse
import pathlib
import struct
import subprocess
import sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tests'))
import test_loader as t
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

MODES = [0,1,2,3,4,5,16,17,32,33,65,97,128,129]
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--out', type=pathlib.Path, default=ROOT/'build/ios-atomic-fixture/generated')
p.add_argument('--lifter', type=pathlib.Path, default=ROOT/'build/host-tools/lifter/recomp_lift')
a = p.parse_args()
out = a.out.resolve(); out.mkdir(parents=True, exist_ok=True)
sym = out/'sym'; sym.mkdir(exist_ok=True)
lifter = a.lifter.resolve()
dispatch = '\n'.join(f'cmp dword ptr [0x402F30],{i}\n je op_{name}' for i,name in enumerate(operations))
dispatch += '\n ud2\n'
for name, (instruction, *_expected) in operations.items():
    dispatch += f'op_{name}:\n push 0x203\n popfd\n mov edx,0\n {instruction}\n jmp store_result\n'
dispatch += 'store_result:'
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
 push 0x401600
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
 mov ecx,0x401500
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
 {dispatch}
 mov dword ptr [0x402F20],eax
 mov dword ptr [0x402F28],edx
 pushfd
 pop dword ptr [0x402F24]
 ret
 .org 0x500
nonleaf:
 call dword ptr [{H('Touch')}]
 call leaf
 ret
 .org 0x600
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
 test dword ptr [0x402F00],128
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
 mov dword ptr [0x402F0C],1
 jmp dispatch
unwind:
 mov ebp,dword ptr [esp+8]
 add ebp,8
 mov eax,0x401800
 jmp resume_site
 .org 0x6F0
resume_site:
 jmp eax
 .org 0x800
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
'''
(out/'m.s').write_text('.intel_syntax noprefix\n.text\n'+src)
subprocess.run(['xcrun','clang','-target','i386-unknown-linux-gnu','-c',str(out/'m.s'),'-o',str(out/'m.o')],check=True)
elf=(out/'m.o').read_bytes(); shoff=struct.unpack_from('<I',elf,32)[0]; shsize,nsh,idx=struct.unpack_from('<HHH',elf,46)
headers=[struct.unpack_from('<10I',elf,shoff+j*shsize) for j in range(nsh)]; st=headers[idx]; names=elf[st[4]:st[4]+st[5]]
text=next(elf[h[4]:h[4]+h[5]] for h in headers if names[h[0]:].split(b'\0')[0]==b'.text'); (out/'t.exe').write_bytes(t.image(t.EXE,text,d,False,imp))
(sym/'functions.tsv').write_text('entry\tmin\tmax\tchunks\tthunk\tnoreturn\tcallconv\tname\n'+''.join(f'{a:08X}\t{a:08X}\t{a:08X}\t1\t0\t0\t__stdcall\tFUN_{a:08X}\n' for a in [0x401000,0x401100,0x401500,0x401600,0x401800]))
(sym/'jumptables.tsv').write_text('jmp\ttargets\n');(sym/'exports.tsv').write_text('va\tkind\tmangled\tdemangled\n');(sym/'m.manifest').write_text('resume 004016F0\n')
subprocess.run([str(lifter),'--exe',str(out/'t.exe'),'--symbols',str(sym),'--manifest',str(sym/'m.manifest'),'--out',str(out/'lifted')],check=True)

header = '#pragma once\n#include <cstdint>\nnamespace atomic_fixture {\nstruct Expected { uint64_t memory; uint32_t eax, edx, flags; };\n'
header += 'inline constexpr const char* operations[] = {' + ','.join('"'+name+'"' for name in operations) + '};\n'
header += 'inline constexpr Expected expected[] = {' + ','.join('{'+','.join(hex(v)+'ULL' for v in values[1:])+'}' for values in operations.values()) + '};\n'
header += 'inline constexpr int modes[] = {' + ','.join(map(str,MODES)) + '};\n}\n'
(out/'AtomicFixture.h').write_text(header)
print('Generated five-function combined atomic PE, eight operations, fourteen modes')
