"""Real AcceptEx ABI, peer transport and overlapped completion fault injections."""
ACCEPTEX_TESTS = {'winsock-acceptex': 'test_winsock_acceptex.py'}
R = 'tools/x86recomp/src/runtime/hle/'

def m(n, old, new, expected, file='shell_net.cpp'):
    return dict(id=f'IOS-ACCEPT{n}', milestone='IOS', area='Winsock AcceptEx',
                file=R+file, test='winsock-acceptex', old=old, new=new,
                fault=expected, expect='FAIL '+expected)

ACCEPTEX_MUTANTS = [
    m(1, '      "mswsock.dll"};', '      "unsupported-mswsock.dll"};',
      'mswsock provided DLL is loadable', 'hle.cpp'),
    m(2, 'target->accept_pending || target->accepted_listener ||',
      'false || target->accepted_listener ||', 'pending target cannot be reused'),
    m(3, 'if (!io.size) return true;', 'if (true) return true;',
      'receive length waits for actual data'),
    m(4, 'LanRawAddress(io.buffer + io.size + io.local_size + 16, remote);',
      'LanRawAddress(io.buffer + io.size + io.local_size + 16, local);',
      'remote address uses actual peer port'),
    m(5, 'overlapped, event, listener->completion_key,',
      'overlapped, event, 0,', 'accept uses listener completion key'),
    m(6, 'Wr32(overlapped, 0x103); Wr32(overlapped + 4, 0);',
      'Wr32(overlapped, 0); Wr32(overlapped + 4, 0);', 'accept pending status'),
    m(7, 'target->accept_pending = true;\n  Wr32(overlapped,',
      'target->accept_pending = true;\n  if (out) Wr32(out, 0);\n  Wr32(overlapped,',
      'pending accept preserves synchronous byte output'),
    m(8, 'if (listener == target || local < 32 || remote < 32)',
      'if (listener == target || local < 31 || remote < 32)', 'short address block rejected'),
    m(9, 'if (!listener->listening.load() || target->listening.load() ||',
      'if (false || target->listening.load() ||', 'accept requires real listening socket'),
    m(10, 'Wr32(Arg(c, 6), buffer + receive + local + 16);',
      'Wr32(Arg(c, 6), buffer + receive + 16);', 'accept address pointers and lengths'),
    m(11, '!LanCopyOptions(target->fd, fd)', '!true',
      'accept preserves target options before context update'),
    m(12, 'return LanCopyOptions(listener->fd, s->fd) ? 0 : WsaFail(WsaErrno(errno));',
      'return 0;', 'accept context inherits real listener options'),
    m(13, 'io.accept_target->accept_pending = false;',
      'io.accept_target->accept_pending = true;', 'update accept context'),
    m(14, '!LanRange(io.buffer, uint32_t(total), true)',
      'false', 'unmapped accept address output fails completion'),
    m(15, 'if (listener->pending.size() >= kMaxSocketPending)',
      'if (listener->pending.size() > kMaxSocketPending)', 'accept pending queue capped at sixty-four'),
    m(16, 'const int mode = ::fcntl(target->fd, F_GETFL, 0);\n    if (mode < 0 || ::fcntl(fd, F_SETFL, mode & O_NONBLOCK)',
      'const int mode = ::fcntl(target->fd, F_GETFL, 0);\n    if (mode < 0 || ::fcntl(fd, F_SETFL, 0)', 'accept preserves target nonblocking mode'),
]
