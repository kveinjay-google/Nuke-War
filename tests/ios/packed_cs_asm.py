"""Self-authored guest program: real Win32 threads compete for a packed CS.

Oracles: Windows XP RTL_CRITICAL_SECTION fields; MSDN recursion, TryEnter,
mutual exclusion and Delete/reinitialize contracts. Three guest workers, 1000
increments each; no game code, native fake locks or production test switches.
"""

def source(K, H):
    def call(name, *args):
        return ''.join(f' push {v}\n' for v in reversed(args)) + f' call dword ptr [{K(name)}]\n'
    cs = 'dword ptr [0x402F40]'
    result = '''main:
 push ebp
 mov ebp,esp
'''
    result += call('VirtualAlloc', '0x20000000', '0x10000', '0x3000', '4')
    result += f' call dword ptr [{H("Address")}]\n mov dword ptr [0x402F40],eax\n'
    result += call('InitializeCriticalSectionAndSpinCount', cs, '0x1234')
    result += f' call dword ptr [{H("Snapshot")}]\n'
    result += call('EnterCriticalSection', cs)*2
    result += f' push 1\n call dword ptr [{H("ThreadCheck")}]\n'
    # Another thread must fail TryEnter and must not change a lock it does not own.
    result += call('CreateThread','0','0','0x401C00',cs,'0','0')
    result += ' mov esi,eax\n'
    result += call('WaitForSingleObject','esi','5000')
    result += ' mov dword ptr [0x402F64],eax\n'
    result += call('CloseHandle','esi')
    result += f' push 2\n call dword ptr [{H("ThreadCheck")}]\n'
    for i in range(3):
        result += call('CreateThread','0','0','0x401800',cs,'0','0')
        result += f' mov dword ptr [{0x402F80+4*i:#x}],eax\n'
    # Ready is only a scheduling barrier; it does not implement CS synchronization.
    result += f' call dword ptr [{H("AwaitWorkers")}]\n'
    result += call('Sleep','20')
    result += call('LeaveCriticalSection',cs)*2
    for i in range(3):
        result += f' mov esi,dword ptr [{0x402F80+4*i:#x}]\n'
        result += call('WaitForSingleObject','esi','5000')
        result += f' mov dword ptr [{0x402F90+4*i:#x}],eax\n'
        result += call('CloseHandle','esi')
    result += f' push 3\n call dword ptr [{H("ThreadCheck")}]\n'
    result += call('DeleteCriticalSection',cs)
    result += call('InitializeCriticalSection',cs)
    result += call('TryEnterCriticalSection',cs)
    result += ' mov dword ptr [0x402F68],eax\n'
    result += call('LeaveCriticalSection',cs)
    result += call('DeleteCriticalSection',cs)
    result += f' push 4\n call dword ptr [{H("ThreadCheck")}]\n'
    result += call('ExitProcess','0')
    result += ''' .org 0x800
worker:
 push ebx
 push esi
 push edi
 mov esi,dword ptr [esp+16]
 mov edi,1000
'''
    result += f' call dword ptr [{H("WorkerReady")}]\nloop:\n'
    result += call('EnterCriticalSection','esi')
    result += call('TryEnterCriticalSection','esi')
    result += ''' cmp eax,1
 je try_ok
 mov dword ptr [0x402F6C],1
try_ok:
 mov ebx,dword ptr [0x402F70]
 inc ebx
'''
    # Yield while holding the CS, making a missing exclusion visible.
    result += call('Sleep','0')
    result += ' mov dword ptr [0x402F70],ebx\n'
    result += call('LeaveCriticalSection','esi')*2
    result += ''' dec edi
 jnz loop
 pop edi
 pop esi
 pop ebx
 xor eax,eax
 ret 4
 .org 0xC00
probe:
 push esi
 mov esi,dword ptr [esp+8]
'''
    result += call('TryEnterCriticalSection','esi')
    result += ' mov dword ptr [0x402F60],eax\n'
    result += call('LeaveCriticalSection','esi')
    result += ' pop esi\n xor eax,eax\n ret 4\n'
    return result
