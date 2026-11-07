#!/usr/bin/env python3
"""Stopped-thread picker ABI tests; values from original 126a stack setup."""
import importlib.util
from pathlib import Path
import sys, types
ROOT=Path(__file__).resolve().parents[1]
sys.modules['lldb']=types.SimpleNamespace(LLDB_INVALID_ADDRESS=(1<<64)-1)
sys.modules['touch_target_sample']=types.SimpleNamespace()
path=ROOT/'scripts/ios/touch_picker_sample.py'
if not path.exists():print('FAIL picker-module-present');raise SystemExit(1)
spec=importlib.util.spec_from_file_location('picker',path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
failed=[]
def check(name,ok):
 print(('ok ' if ok else 'FAIL ')+name)
 if not ok:failed.append(name)
values={0x3004:0x3ef0a3d7,0x3008:0x3ed47ae1,0x300c:0x6000,0x3010:1,0x3014:0,
        0x6000:3,0x6004:0x31,0x6008:0x1234,0x600c:0x7000,
        0x6010:0x42000000,0x6014:0x42800000,0x6018:0,
        0x7000:0x6f931934,0x7030:0x6e676f6c,
        0x3ed47ae5:0,0x1234:0,0x1264:0}
regs=[0,0x5000,0,0,0x3000,0,0,0]
rd=lambda address:values[address]
r=m.query_entry(rd,regs)
check('picker-stack-abi',r==dict(world_frame='0x5000',coordinate_bits=['0x3ef0a3d7','0x3ed47ae1'],query='0x6000',flags='0x31',mode=1,final=0))
r=m.query_result(rd,0x6000,1)
check('picker-return-reference',r['result']==1 and r['target_ref']=='0x7000' and r['target_30']=='0x6e676f6c' and r['query_coordinates']==['0x42000000','0x42800000','0x0'])
# Return2 is terrain, so stale reference-shaped output must never be an object.
r=m.query_result(rd,0x6000,2)
check('picker-terrain-not-object',r['result']==2 and 'target_ref' not in r)
r=m.query_result(rd,0x6000,0)
check('picker-no-hit-not-object',r['result']==0 and 'target_ref' not in r)
reads=[]
def guarded(address):
 reads.append(address)
 if not 0<address<=0xfffffffc:raise RuntimeError('wrapping range')
 return values[address]
for label,query in [('null',0),('overflow',0xfffffff0)]:
 try:m.query_result(guarded,query,1);bad=False
 except RuntimeError:bad=True
 check('picker-'+label+'-rejected',bad and not reads)
try:m.query_result(lambda address:(_ for _ in ()).throw(RuntimeError('unreadable')),0x6000,1);bad=False
except RuntimeError:bad=True
check('picker-read-error-propagated',bad)
# One pending call only, even across threads: all target threads stop together.
m.reset();m.reserve(7,{'query':'0x6000'})
try:m.reserve(8,{'query':'0x7000'});bad=False
except RuntimeError:bad=True
check('picker-nested-rejected',bad and m.state['pending'][0]==7)
check('picker-return-thread',m.take(8) is None and m.take(7)=={'query':'0x6000'} and m.state['pending'] is None)
# LLDB one-shot is consumed on a stop, not necessarily a callback auto-continue.
# Every completed return callback must explicitly disable its own breakpoint.
bp=types.SimpleNamespace(enabled=True)
bp.SetEnabled=lambda value:setattr(bp,'enabled',value)
location=types.SimpleNamespace(GetBreakpoint=lambda:bp)
process=object();thread=types.SimpleNamespace(GetThreadID=lambda:7,GetProcess=lambda:process)
frame=types.SimpleNamespace(GetThread=lambda:thread)
m.reset();m.reserve(7,dict(query='0x6000',ctx=0x2000,base=0x7000000000,hit=1))
m.context=lambda process,ctx:[1,0,0,0,0,0,0,0]
m.shared.guest_word=lambda process,base,address:values[address]
rows=[];m.record=lambda row,stop=False:rows.append(row) or stop
m.returned(frame,location,None)
check('picker-return-breakpoint-disabled',not bp.enabled and rows[0]['target_ref']=='0x7000')

# Re-import/install must retire old callbacks before resetting pending state.
old_bp=types.SimpleNamespace(enabled=True)
old_bp.SetEnabled=lambda value:setattr(old_bp,'enabled',value)
m.state['breakpoints']=[old_bp]
new_bp=types.SimpleNamespace(SetScriptCallbackFunction=lambda value:None,GetID=lambda:2)
target=types.SimpleNamespace(BreakpointCreateBySBAddress=lambda address:new_bp)
debugger=types.SimpleNamespace(GetSelectedTarget=lambda:target)
m.shared.symbol=lambda target,name:0x1000
import os
os.environ['REFROZEN_SAMPLE_LOG']='unused-test-output'
m.install(debugger)
check('picker-reinstall-retires-breakpoints',not old_bp.enabled and m.state['breakpoints']==[new_bp])

# Original 6F37C7D5 call setup: ECX=selection, four stack arguments, ret 0x10.
qualification_values={0x3004:0xd0003,0x3008:0,0x300c:0,0x3010:0x7000,
                      0x7000:0x6f931934,0x7030:0x6e676f6c}
try:
 r=m.qualification_entry(lambda va:qualification_values[va],regs)
 valid=r==dict(selection='0x5000',command='0xd0003',player_slot=0,
               flags='0x0',target_ref='0x7000',target_vtable='0x6f931934',target_30='0x6e676f6c')
except (AttributeError,KeyError):valid=False
check('qualification-stack-abi',valid)
try:
 reads=[]
 badregs=list(regs);badregs[4]=0xfffffff0
 m.qualification_entry(lambda va:reads.append(va) or 0,badregs);bad=False
except RuntimeError:bad=True
except AttributeError:bad=False
check('qualification-stack-wrap',bad and not reads)
# Capture actual return unchanged; assigning semantic meaning is a later task.
try:
 m.reset('qualification');m.reserve(7,dict(selection='0x5000',target_ref='0x7000',ctx=0x2000,base=0x7000000000,hit=1))
 rows.clear();m.context=lambda process,ctx:[0xdd,0,0,0,0,0,0,0]
 m.returned(frame,location,None)
 valid=rows[0].get('qualification_status')==0xdd and rows[0].get('target_ref')=='0x7000' and 'query_coordinates' not in rows[0]
except (AttributeError,TypeError):valid=False
check('qualification-return-status',valid)
# Public install phase chooses the actual object-qualification entry.
names=[]
m.shared.symbol=lambda target,name:names.append(name) or 0x1000
new_bp.SetEnabled=lambda value:None
m.install(debugger,'qualification')
check('qualification-entry-symbol',names[-1]=='_ZN6recomp3gen10f_6F420DC0ERNS_3CtxE')
try:m.reset('unknown');bad=False
except ValueError:bad=True
check('qualification-invalid-phase',bad)


if failed:raise SystemExit(1)
