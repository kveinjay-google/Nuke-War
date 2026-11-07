#!/usr/bin/env python3
"""Real production socket/file/IOCP handlers with real loopback transport.

Guest memory/registration are the only external runtime boundaries. Exact
production definitions are extracted rather than copied into the fixture.
Expected ABI/status/packet values follow Microsoft ReadFile, WriteFile,
CreateIoCompletionPort and GetQueuedCompletionStatus documentation.
"""
import ast
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(os.environ.get('REFROZEN_ROOT', Path(__file__).resolve().parents[1]))
X86 = Path(os.environ.get('REFROZEN_X86RECOMP', ROOT/'tools/x86recomp'))
CASE = globals().get('WINSOCK_CASE', 'iocp')
if CASE not in ('lan', 'iocp', 'acceptex'): raise ValueError('unknown Winsock fixture')
OUT = ROOT/('build/winsock-'+CASE+'-tests')
OUT.mkdir(parents=True, exist_ok=True)

def between(text, start, end):
    a = text.index(start)
    return text[a:text.index(end, a)]

# Reuse the small guest-memory/registrar boundary from the transport fixture.
tree = ast.parse((ROOT/'tests/test_winsock_lan.py').read_text())
header = next(ast.literal_eval(n.value) for n in tree.body
              if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id=='header' for t in n.targets))
state = (X86/'src/runtime/hle/kernel32_state.h').read_text()
file = (X86/'src/runtime/hle/kernel32_file.cpp').read_text()
sync = (X86/'src/runtime/hle/kernel32_sync.cpp').read_text()
extra = '''
#include <atomic>
#include <mutex>
#include <memory>
#include <stdexcept>
namespace recomp {
template<class... T> [[noreturn]] void FatalF(const char*,T...){throw std::runtime_error("unexpected production fatal");}
namespace stall { inline void FileBytes(uint64_t){} }
'''
extra += between(state, 'struct KObject {', '// Guest path (absolute')
extra += between(state, 'inline void GuestSyncFence()', 'namespace hle {')
extra += '''
namespace hle::win32 {
inline constexpr uint32_t kErrorInvalidHandle=6, kErrorInvalidParameter=87,
 kErrorFileNotFound=2, kErrorPathNotFound=3, kErrorAccessDenied=5,
 kErrorHandleEof=38, kErrorIoPending=997;
}
namespace win32 = hle::win32;
}
'''
shim = OUT/'shim/runtime/hle'
shim.mkdir(parents=True, exist_ok=True)
(shim/'hle.h').write_text(header+extra)
for name in ['kernel32_state.h', 'win32.h']:
    (shim/name).write_text('#pragma once\n#include "hle.h"\n')
for name in ['log.h', 'lazy_mem.h']:
    (shim.parent/name).write_text('#pragma once\n#include "hle/hle.h"\n')

source = '''#include <condition_variable>
#include <deque>
#include <chrono>
#include <set>
#include <unistd.h>
#include <fcntl.h>
#include "runtime/hle/hle.h"
namespace recomp {
using hle::CurrentThread;
'''
if CASE == 'acceptex':
    hle = (X86/'src/runtime/hle/hle.cpp').read_text()
    source += 'namespace hle { namespace {\n'
    source += between(hle, 'const std::vector<std::string>& KnownDlls()', 'uint32_t AddSlot(')
    source += '}}\n'
source += between(file, 'std::mutex g_handles_mu;', 'std::mutex g_cwd_mu;')
source += between(file, 'struct StdIoObject', 'struct FindObject')
source += between(file, 'uint32_t NewHandle(', 'namespace hle {')
source += between(sync, 'std::mutex g_wait_mu;', 'struct MutexObject')
if CASE == 'iocp':
    source += between(sync, 'constexpr uint32_t kWaitObject0 =', 'std::shared_ptr<Waitable> AsWaitable')
    source += 'static_assert(kWaitFailed == UINT32_MAX);\n'
    source += between(sync, 'uint32_t WaitObjects(', '\nvoid SignalChanged()')
source += between(sync, 'void SignalChanged()', '}  // namespace\n\nvoid PostCompletion')
source += between(sync, 'void PostCompletion(', '\nnamespace {\n\nstd::string NameOf')
source += '''namespace hle { namespace {
using namespace win32;
constexpr uint32_t kWaitTimeout=0x102, kInfinite=0xffffffff, kInvalidHandleValue=0xffffffff;
'''
source += between(sync, 'HLE("kernel32.dll", CreateIoCompletionPort', '// ---- threads')
source += between(file, 'uint32_t ErrnoToWin(', 'HLE("kernel32.dll", GetStdHandle')
source += between(file, 'int FdOf(', 'HLE("kernel32.dll", SetFilePointer,')
source += '}}}\n#include "'+str(X86/'src/runtime/hle/shell_net.cpp')+'"\n'
source += (ROOT/('tests/ios/winsock_'+CASE+'.cpp')).read_text()
(OUT/'test.cpp').write_text(source)
cmd = ['xcrun', 'clang++', '-std=c++20', '-O2', '-Wall', '-Wextra', '-Werror',
       '-fsanitize=address,undefined', '-fno-sanitize-recover=all',
       '-I'+str(shim.parents[1]), '-I'+str(X86/'src'), str(OUT/'test.cpp'), '-o', str(OUT/'test')]
subprocess.run(cmd, check=True, timeout=60)
sys.exit(subprocess.run([sys.executable, '-I', str(ROOT/'scripts/ios/run_bounded.py'),
                        '--seconds', '20', '--threads', '8', str(OUT/'test')], timeout=25).returncode)
