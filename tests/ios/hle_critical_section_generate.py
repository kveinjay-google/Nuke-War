#!/usr/bin/env python3
"""Owner-authored PE exercises real CriticalSection imports and guest SEH."""
import argparse
import pathlib
import struct
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tests'))
import test_loader as t

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--out', type=pathlib.Path, required=True)
p.add_argument('--threaded', action='store_true')
a = p.parse_args()
out = a.out.resolve()
out.mkdir(parents=True, exist_ok=True)
sym = out / 'sym'
sym.mkdir(exist_ok=True)
d = t.Data(t.EXE)
iat, imp = d.imports([
    ('kernel32.dll', ['VirtualAlloc', 'VirtualProtect', 'VirtualFree', 'ExitProcess',
                     'InitializeCriticalSection', 'InitializeCriticalSectionAndSpinCount',
                     'EnterCriticalSection', 'TryEnterCriticalSection', 'LeaveCriticalSection',
                     'InterlockedIncrement', 'CreateThread', 'WaitForSingleObject',
                     'CloseHandle', 'DeleteCriticalSection', 'Sleep']),
    ('cstest.dll', ['Mode', 'Operation', 'Address', 'BadPage', 'Snapshot',
                    'Inspect', 'RestoreFixturePage', 'Finish', 'ThreadCheck',
                    'AwaitWorkers', 'WorkerReady'])])
K = lambda n: hex(iat[('kernel32.dll', n)])
H = lambda n: hex(iat[('cstest.dll', n)])
src = f'''
main:
 push ebp
 mov ebp,esp
 push 4
 push 0x3000
 push 0x10000
 push 0x20000000
 call dword ptr [{K('VirtualAlloc')}]
 push 4
 push 0x2000
 push 0x4000
 push 0x21000000
 call dword ptr [{K('VirtualAlloc')}]
 call dword ptr [{H('Mode')}]
 mov dword ptr [0x402F00],eax
 call dword ptr [{H('Operation')}]
 mov dword ptr [0x402F04],eax
 call dword ptr [{H('Address')}]
 mov dword ptr [0x402F40],eax
 call dword ptr [{H('BadPage')}]
 mov dword ptr [0x402F44],eax
 push dword ptr [0x402F40]
 call dword ptr [{K('InitializeCriticalSection')}]
 cmp dword ptr [0x402F04],4
 jl snapshot
 push dword ptr [0x402F40]
 call dword ptr [{K('EnterCriticalSection')}]
 cmp dword ptr [0x402F04],7
 jne snapshot
 push dword ptr [0x402F40]
 call dword ptr [{K('EnterCriticalSection')}]
snapshot:
 call dword ptr [{H('Snapshot')}]
 mov dword ptr [0x402F20],0xDEADBEEF
 test dword ptr [0x402F00],256
 jnz setup_handler
 test dword ptr [0x402F00],1024
 jnz decommit
 mov edx,2
 test dword ptr [0x402F00],512
 jz protect
 mov edx,1
protect:
 push 0x402F48
 push edx
 push 0x1000
 push dword ptr [0x402F44]
 call dword ptr [{K('VirtualProtect')}]
 jmp setup_handler
decommit:
 push 0x4000
 push 0x1000
 push dword ptr [0x402F44]
 call dword ptr [{K('VirtualFree')}]
setup_handler:
 push 0x401800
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
 call dword ptr [{K('ExitProcess')}]
 .org 0x400
leaf:
 cmp dword ptr [0x402F04],0
 je init
 cmp dword ptr [0x402F04],1
 je spin
 cmp dword ptr [0x402F04],2
 je enter
 cmp dword ptr [0x402F04],5
 je enter
 cmp dword ptr [0x402F04],3
 je tryenter
 cmp dword ptr [0x402F04],6
 je tryenter
 push dword ptr [0x402F40]
 call dword ptr [{K('LeaveCriticalSection')}]
 jmp result
init:
 push dword ptr [0x402F40]
 call dword ptr [{K('InitializeCriticalSection')}]
 jmp result
spin:
 push 0x1234
 push dword ptr [0x402F40]
 call dword ptr [{K('InitializeCriticalSectionAndSpinCount')}]
 jmp result
enter:
 push dword ptr [0x402F40]
 call dword ptr [{K('EnterCriticalSection')}]
 jmp result
tryenter:
 push dword ptr [0x402F40]
 call dword ptr [{K('TryEnterCriticalSection')}]
result:
 mov dword ptr [0x402F20],eax
 ret
 .org 0x800
handler:
 pushad
 call dword ptr [{H('Inspect')}]
 popad
 inc dword ptr [0x402F08]
 mov eax,dword ptr [esp+4]
 cmp dword ptr [eax],0xC0000005
 jne invalid
 cmp dword ptr [eax+0x10],2
 jne invalid
 cmp dword ptr [eax+0x14],1
 jne invalid
 cmp dword ptr [eax+0x18],0x21000000
 je nested
 mov ecx,dword ptr [0x402F44]
 cmp ecx,dword ptr [0x402F40]
 jae compare_address
 mov ecx,dword ptr [0x402F40]
compare_address:
 cmp dword ptr [eax+0x18],ecx
 jne invalid
 test dword ptr [0x402F00],32
 jz dispatch
 push 0x21000000
 call dword ptr [{K('InterlockedIncrement')}]
 jmp dispatch
nested:
 test dword ptr [0x402F00],32
 jz invalid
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
 push dword ptr [0x402F44]
 call dword ptr [{K('VirtualAlloc')}]
 call dword ptr [{H('RestoreFixturePage')}]
 xor eax,eax
 ret 16
unwind:
 mov ebp,dword ptr [esp+8]
 add ebp,8
 mov eax,0x401C00
 jmp resume_site
 .org 0xBE0
resume_site:
 jmp eax
 .org 0xC00
continuation:
 mov eax,dword ptr [ebp-8]
 mov dword ptr fs:[0],eax
 mov esp,ebp
 pop ebp
 push 1
 call dword ptr [{H('Finish')}]
 push 0
 call dword ptr [{K('ExitProcess')}]
'''
if a.threaded:
    sys.path.insert(0, str(ROOT / 'tests/ios'))
    from packed_cs_asm import source
    src = source(K, H)
(out / 'm.s').write_text('.intel_syntax noprefix\n.text\n' + src)
subprocess.run(['xcrun', 'clang', '-target', 'i386-unknown-linux-gnu', '-c',
                str(out / 'm.s'), '-o', str(out / 'm.o')], check=True)
elf = (out / 'm.o').read_bytes()
shoff = struct.unpack_from('<I', elf, 32)[0]
shsize, nsh, idx = struct.unpack_from('<HHH', elf, 46)
headers = [struct.unpack_from('<10I', elf, shoff + j * shsize) for j in range(nsh)]
st = headers[idx]
names = elf[st[4]:st[4] + st[5]]
text = next(elf[h[4]:h[4] + h[5]] for h in headers
            if names[h[0]:].split(b'\0')[0] == b'.text')
(out / 't.exe').write_bytes(t.image(t.EXE, text, d, False, imp))
(sym / 'functions.tsv').write_text(
    'entry\tmin\tmax\tchunks\tthunk\tnoreturn\tcallconv\tname\n' +
    ''.join(f'{v:08X}\t{v:08X}\t{v:08X}\t1\t0\t0\t__stdcall\tFUN_{v:08X}\n'
            for v in ([0x401000, 0x401800, 0x401C00] if a.threaded else [0x401000, 0x401400, 0x401800, 0x401C00])))
(sym / 'jumptables.tsv').write_text('jmp\ttargets\n')
(sym / 'exports.tsv').write_text('va\tkind\tmangled\tdemangled\n')
(sym / 'm.manifest').write_text('' if a.threaded else 'resume 00401BE0\n')
subprocess.run([str(ROOT / 'build/host-tools/lifter/recomp_lift'), '--exe', str(out / 't.exe'),
                '--symbols', str(sym), '--manifest', str(sym / 'm.manifest'),
                '--out', str(out / 'lifted')], check=True)
