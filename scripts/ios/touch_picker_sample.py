"""Read-only stopped-thread entry/return sampler for original TFT126a picker.

Import after touch_target_sample.py in LLDB. No guest calls, writes or expression
execution. One outstanding picker at a time; errors/nesting stop immediately.
The query result is captured before the caller can release its local reference.
This diagnostic does not implement contextual input or certify thread safety.
"""
import json
import os
import struct
import time
import lldb
import touch_target_sample as shared

state = {}


def reset(phase="picker"):
    if phase not in ("picker", "qualification"):
        raise ValueError("unknown picker phase " + phase)
    state.clear()
    state.update(pending=None, hits=0, samples=0, start=time.monotonic(), breakpoints=[], phase=phase)


def reserve(thread, snapshot):
    if state['pending'] is not None:
        raise RuntimeError('nested or concurrent picker call')
    state['pending'] = (thread, snapshot)


def take(thread):
    pending = state['pending']
    if pending is None or pending[0] != thread:
        return None
    state['pending'] = None
    return pending[1]


def query_range(query):
    if not 0 < query <= 0xffffffe4:
        raise RuntimeError('invalid query range')


def query_entry(rd, registers):
    stack = registers[4]
    if not 0 < stack <= 0xffffffe8:
        raise RuntimeError('invalid picker stack')
    query = rd(stack + 12)
    query_range(query)
    return dict(world_frame=hex(registers[1]),
                coordinate_bits=[hex(rd(stack+4)), hex(rd(stack+8))],
                query=hex(query), flags=hex(rd(query+4)),
                mode=rd(stack+16), final=rd(stack+20))


def qualification_entry(rd, registers):
    # Independent original caller setup, not the incomplete Ghidra prototype.
    stack = registers[4]
    if not 0 < stack <= 0xffffffec:
        raise RuntimeError('invalid qualification stack')
    target = rd(stack + 16)
    row = dict(selection=hex(registers[1]), command=hex(rd(stack+4)),
               player_slot=rd(stack+8), flags=hex(rd(stack+12)), target_ref=hex(target))
    if target:
        if target > 0xffffffcc:
            raise RuntimeError('invalid qualification target')
        row.update(target_vtable=hex(rd(target)), target_30=hex(rd(target+0x30)))
    return row


def query_result(rd, query, result):
    query_range(query)
    row = dict(result=result, query_coordinates=[hex(rd(query+16)),
               hex(rd(query+20)), hex(rd(query+24))])
    if result == 1:
        target = rd(query+12)
        row['target_ref'] = hex(target)
        row['field_08'] = hex(rd(query+8))
        if target:
            if target > 0xffffffcc:
                raise RuntimeError('invalid target range')
            row.update(target_vtable=hex(rd(target)), target_30=hex(rd(target+0x30)))
    return row


def context(process, address):
    return [struct.unpack('<I', shared.read(process, address+8*n, 4))[0] for n in range(8)]


def stop_all():
    for bp in state['breakpoints']:
        bp.SetEnabled(False)


def record(row, stop=False):
    try:
        with open(os.environ['REFROZEN_SAMPLE_LOG'], 'a') as output:
            output.write(json.dumps(row)+'\n')
    except Exception as error:
        print('PICKER_LOG_ERROR', error)
        stop = True
    stop = stop or state['samples'] >= (4 if state['phase'] == 'qualification' else 12) or state['hits'] >= 32
    if stop:
        stop_all()
    return stop


def install(debugger, phase="picker"):
    if not os.environ.get('REFROZEN_SAMPLE_LOG'):
        raise RuntimeError('REFROZEN_SAMPLE_LOG required')
    stop_all()  # Retire previous callbacks before discarding their handles.
    reset(phase)
    target = debugger.GetSelectedTarget()
    state['base_symbol'] = shared.symbol(target, '_ZN6recomp12g_guest_baseE')
    entry_name = '6F420DC0' if phase == 'qualification' else '6F397900'
    address = shared.symbol(target, '_ZN6recomp3gen10f_' + entry_name + 'ERNS_3CtxE')
    bp = target.BreakpointCreateBySBAddress(address)
    bp.SetScriptCallbackFunction(__name__+'.entry')
    state['breakpoints'].append(bp)
    print('PICKER_INSTALLED', bp.GetID(), address)


def entry(frame, location, _):
    state['hits'] += 1
    try:
        thread = frame.GetThread()
        process = thread.GetProcess()
        target = process.GetTarget()
        base = struct.unpack('<Q', shared.read(process, state['base_symbol'].GetLoadAddress(target), 8))[0]
        if not base:
            raise RuntimeError('guest memory not reserved')
        ctx = frame.FindRegister('x0').GetValueAsUnsigned()
        capture = qualification_entry if state['phase'] == 'qualification' else query_entry
        snapshot = capture(lambda va: shared.guest_word(process, base, va), context(process, ctx))
        caller = thread.GetFrameAtIndex(1)
        pc = caller.GetPC()
        if not caller.IsValid() or pc in (0, lldb.LLDB_INVALID_ADDRESS):
            raise RuntimeError('missing native caller return address')
        snapshot.update(ctx=ctx, base=base, hit=state['hits'])
        reserve(thread.GetThreadID(), snapshot)
        bp = target.BreakpointCreateByAddress(pc)
        bp.SetThreadID(thread.GetThreadID())
        bp.SetOneShot(True)
        bp.SetScriptCallbackFunction(__name__+'.returned')
        state['breakpoints'].append(bp)
        return False
    except Exception as error:
        return record(dict(error=str(error), hit=state['hits']), True)


def returned(frame, location, _):
    # Callback auto-continue does not reliably consume LLDB one-shot bps.
    location.GetBreakpoint().SetEnabled(False)
    try:
        thread = frame.GetThread()
        snapshot = take(thread.GetThreadID())
        if snapshot is None:
            raise RuntimeError('return without matching picker entry')
        process = thread.GetProcess()
        registers = context(process, snapshot['ctx'])
        base = snapshot.pop('base')
        snapshot.pop('ctx')
        if state['phase'] == 'qualification':
            result = dict(qualification_status=registers[0])
        else:
            result = query_result(lambda va: shared.guest_word(process, base, va),
                                  int(snapshot['query'], 16), registers[0])
        state['samples'] += 1
        snapshot.update(result, thread=thread.GetThreadID(),
                        seconds=round(time.monotonic()-state['start'], 3))
        return record(snapshot)
    except Exception as error:
        return record(dict(error=str(error), hit=state['hits']), True)


reset()
