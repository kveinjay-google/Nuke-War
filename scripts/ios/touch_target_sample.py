"""LLDB read-only sampler for the pinned TFT 1.26a select-mode dispatcher.

Import inside LLDB, set REFROZEN_SAMPLE_LOG in the debugger environment, call
install(lldb.debugger), then synchronous `continue`. Optional install(debugger, "world") samples the world-event entry instead. Phase "click" observes original6F381F30, records left/right masks and active/normal modes. Phase "button" samples raw6F3983E0 without a hover target.
The relations phase records the already-initialized local ally mask and supported target owner.
Stops after 12 samples or
on a read failure. No expression evaluation, target writes, or guest calls.
Bind the binary, runtime and fixed game input hashes in the launch receipt;
this tool does not independently certify their provenance. Logs stay local.
"""
import json
import os
import struct
import time
import lldb

state = {}
base_symbol = None


def reset(phase='selection'):
    if phase not in ('selection', 'world', 'relations', 'dispatch', 'click', 'button'):
        raise ValueError('unknown sample phase ' + phase)
    state.clear()
    state.update(hits=0, samples=0, start=time.monotonic(), phase=phase, breakpoints=[])


def symbol(target, name):
    for spelling in (name, '_' + name):
        matches = target.FindSymbols(spelling)
        for i in range(matches.GetSize()):
            address = matches.GetContextAtIndex(i).GetSymbol().GetStartAddress()
            if address.IsValid() and address.GetLoadAddress(target) != lldb.LLDB_INVALID_ADDRESS:
                return address
    raise RuntimeError('missing loaded exact symbol ' + name)


def read(process, address, size):
    error = lldb.SBError()
    data = process.ReadMemory(address, size, error)
    if not error.Success() or len(data) != size:
        raise RuntimeError('read failed ' + hex(address))
    return data


def guest_word(process, base, va):
    if not 0 < va <= 0xfffffffc:
        raise RuntimeError('invalid guest word ' + hex(va))
    return struct.unpack('<I', read(process, base + va, 4))[0]


def resolve_reference(rd, index, generation):
    """Read-only 126a reference resolver; invalid/uninitialized returns zero.

    Matches independently decoded 6F03FA30. No guest calls or lazy allocation.
    Caller must stop guest threads; this is not a concurrent lifetime guard.
    """
    if not 0 <= index <= 0xffffffff or not 0 <= generation <= 0xffffffff:
        return 0
    table = rd(0x6fab7788)
    if not 0 < table <= 0xffffffc0:
        return 0
    secondary = bool(index & 0x80000000)
    slot = index & 0x7fffffff
    if slot >= rd(table + (0x3c if secondary else 0x1c)):
        return 0
    array = rd(table + (0x2c if secondary else 0xc))
    entry = array + slot * 8
    if not array or not 0 < entry <= 0xfffffff8:
        return 0
    if rd(entry) != 0xfffffffe:
        return 0
    obj = rd(entry + 4)
    if not 0 < obj <= 0xffffffe4:
        return 0
    return obj if rd(obj + 0x18) == generation else 0


def local_ally_mask(rd):
    """Already-initialized local-player relation only; None means unknown.

    6F41B420 returns [player+38]; IsUnitAlly adds 38 to that pointee,
    then 6F473170 resolves container+8/+C and reads object+78.
    Never invoke the original lazy accessor from this diagnostic.
    """
    state_ptr = rd(0x6fab65f4)
    if not 0 < state_ptr <= 0xfffffd00:
        return None
    slot = rd(state_ptr + 0x28) & 0xffff
    if slot >= 16:
        return None
    player = rd(state_ptr + 0x58 + slot * 4)
    if not 0 < player <= 0xffffffc4:
        return None
    relation = rd(player + 0x38)
    if not 0 < relation <= 0xffffffb8:
        return None
    obj = resolve_reference(rd, rd(relation + 0x40), rd(relation + 0x44))
    if not 0 < obj <= 0xffffff84:
        return None
    return rd(obj + 0x78)


def install(debugger, phase='selection'):
    global base_symbol
    # Require the evidence sink before installing a breakpoint.
    if not os.environ.get('REFROZEN_SAMPLE_LOG'):
        raise RuntimeError('REFROZEN_SAMPLE_LOG required')
    for previous in state['breakpoints']:
        previous.SetEnabled(False)
    reset(phase)
    target = debugger.GetSelectedTarget()
    entry = '6F39C010' if phase in ('world', 'relations') else '6F37AEC0'
    if phase == 'dispatch':
        entry = '6F383360'
    if phase == 'click':
        entry = '6F381F30'
    if phase == 'button':
        entry = '6F3983E0'
    address = symbol(target, '_ZN6recomp3gen10f_' + entry + 'ERNS_3CtxE')
    base_symbol = symbol(target, '_ZN6recomp12g_guest_baseE')
    bp = target.BreakpointCreateBySBAddress(address)
    state['breakpoints'].append(bp)
    bp.SetScriptCallbackFunction(__name__ + '.sample')
    print('SAMPLE_INSTALLED exact function entry', bp.GetID(), address)


def sample(frame, location, _):
    state['hits'] += 1
    stop = False
    try:
        process = frame.GetThread().GetProcess()
        target = process.GetTarget()
        base = struct.unpack('<Q', read(process, base_symbol.GetLoadAddress(target), 8))[0]
        if not base:
            raise RuntimeError('guest memory not reserved')
        def rd(va):
            return guest_word(process, base, va)
        ctx = frame.FindRegister('x0').GetValueAsUnsigned()
        # Ctx integer registers have eight-byte slots; x86 values are low32.
        registers = [struct.unpack('<I', read(process, ctx + 8*n, 4))[0] for n in range(8)]
        event = rd(registers[4] + 4)
        event_kind = hex(rd(event+0x8))
        if state['phase'] in ('dispatch', 'click'):
            result = dict(hit=state['hits'], seconds=round(time.monotonic()-state['start'], 3),
                          phase=state['phase'], thread=frame.GetThread().GetThreadID(),
                          event=hex(event), event_kind=event_kind, mode=hex(registers[1]))
            if state['phase'] == 'click':
                ui = rd(0x6fab4f80)
                result.update(active_mode=hex(rd(ui+0x1b4)),
                              normal_mode=hex(rd(ui+0x214)))
            # Original dispatcher distinguishes these event classes before
            # accessing the world-coordinate/button/target layout. Other
            # notifications may be smaller and own different fields. The
            # 1A0065 object is at +38 (original 6F37C18D), not +30.
            if int(event_kind, 16) in (0x1a0064, 0x1a0065):
                result.update(coordinate_bits=[hex(rd(event+0x1c)), hex(rd(event+0x20))],
                              button_mask=rd(event+0x28), target_ref=hex(rd(event+(0x30 if int(event_kind, 16) == 0x1a0064 else 0x38))))
                retained = int(result['target_ref'], 16)
                if retained:
                    result.update(target_vtable=hex(rd(retained)), target_30=hex(rd(retained+0x30)))
        elif state['phase'] == 'button':
            # Raw button event, before the original synchronous picker. Do
            # not attach the world's retained hover object to this sample.
            result = dict(hit=state['hits'], seconds=round(time.monotonic()-state['start'], 3),
                          phase='button', thread=frame.GetThread().GetThreadID(),
                          event=hex(event), event_kind=event_kind, world_frame=hex(registers[1]))
            if int(event_kind, 16) == 0x400500c8:
                result.update(button_mask=rd(event+0x14),
                              coordinate_bits=[hex(rd(event + 0x24)), hex(rd(event + 0x28))])
        elif state['phase'] in ('world', 'relations'):
            world = registers[1]
            result = dict(hit=state['hits'], seconds=round(time.monotonic()-state['start'], 3),
                          phase='world', thread=frame.GetThread().GetThreadID(), base=hex(base),
                          world_frame=hex(world), event=hex(event), field_08=event_kind,
                          coordinate_bits=[hex(rd(event+0x24)), hex(rd(event+0x28))],
                          field_240=hex(rd(world+0x240)), target_ref=hex(rd(world+0x244)))
            retained = int(result['target_ref'], 16)
            if retained:
                result.update(target_vtable=hex(rd(retained)), target_30=hex(rd(retained+0x30)))
            if state['phase'] == 'relations':
                mask = local_ally_mask(rd)
                result['local_ally_mask'] = None if mask is None else hex(mask)
                # Restrict to the actual observed unit vtable and independently
                # decoded owner accessor. No assumptions for destructibles/UI.
                if retained and rd(retained) == 0x6f931934 and rd(0x6f931a20) == 0x6f28b1d0:
                    owner = rd(retained + 0x58)
                    result['target_owner'] = owner
                    if mask is not None:
                        result['target_allied'] = bool(mask & (1 << (owner & 31)))

        else:
            ui = rd(0x6fab4f80)
            mode = registers[1]
            event = rd(registers[4] + 4)
            result = dict(hit=state['hits'], seconds=round(time.monotonic()-state['start'], 3),
                          thread=frame.GetThread().GetThreadID(), base=hex(base),
                          mode=hex(mode), active_mode=hex(rd(ui+0x1b4)),
                          normal_mode=hex(rd(ui+0x214)), retained=hex(rd(mode+0x14)),
                          event=hex(event), event_kind=event_kind, event_30=hex(rd(event+0x30)),
                          event_34=hex(rd(event+0x34)))
            retained = int(result['retained'], 16)
            if retained:
                result.update(retained_vtable=hex(rd(retained)), retained_30=hex(rd(retained+0x30)))
        state['samples'] += 1
    except Exception as error:
        result = dict(error=str(error), hit=state['hits'])
        stop = True
    # A log failure also stops the target instead of silently continuing.
    try:
        with open(os.environ['REFROZEN_SAMPLE_LOG'], 'a') as output:
            output.write(json.dumps(result) + '\n')
    except Exception as error:
        print('SAMPLE_LOG_ERROR', error)
        stop = True
    stop = stop or state['samples'] >= 12 or state['hits'] >= 32
    if stop:
        location.GetBreakpoint().SetEnabled(False)
    return stop


reset()
