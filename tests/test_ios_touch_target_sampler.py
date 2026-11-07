#!/usr/bin/env python3
"""Read-only diagnostic contract; synthetic LLDB objects, no game or device."""
import importlib.util
from pathlib import Path
import struct
import sys
import tempfile
import types
ROOT=Path(__file__).resolve().parents[1]
class Error:
 def Success(self):return getattr(self,'ok',True)
sys.modules['lldb']=types.SimpleNamespace(LLDB_INVALID_ADDRESS=(1<<64)-1,SBError=Error)
path=ROOT/'scripts/ios/touch_target_sample.py'
if not path.exists():
 print('FAIL sampler-module-present');raise SystemExit(1)
spec=importlib.util.spec_from_file_location('sampler',path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
fail=[]
def check(name,value):
 print(('ok ' if value else 'FAIL ')+name)
 if not value:fail.append(name)
class Address:
 def __init__(self,value,valid=True):self.value=value;self.valid=valid
 def IsValid(self):return self.valid
 def GetLoadAddress(self,target):return self.value
class Matches:
 def __init__(self,values):self.values=values
 def GetSize(self):return len(self.values)
 def GetContextAtIndex(self,i):return types.SimpleNamespace(GetSymbol=lambda:types.SimpleNamespace(GetStartAddress=lambda:self.values[i]))
class Target:
 def __init__(self,values):self.values=values
 def FindSymbols(self,name):return Matches(self.values)
loaded=Address(0x1234)
check('skip-undefined-symbol',m.symbol(Target([Address((1<<64)-1),loaded]),'symbol') is loaded)
try:m.symbol(Target([Address((1<<64)-1)]),'symbol');missing=False
except RuntimeError:missing=True
check('reject-unloaded-symbol',missing)
base=0x7000000000
memory={}
def word(host,value,n=4):memory[host]=value.to_bytes(n,'little')
class Process:
 def __init__(self):self.reads=[]
 def ReadMemory(self,address,size,error):
  self.reads.append((address,size));data=memory.get(address,b'');error.ok=len(data)==size;return data
 def GetTarget(self):return target
process=Process();target=Target([])
m.base_symbol=Address(0x1000);word(0x1000,base,8)
ctx=0x2000
for i,value in enumerate([0,0x5000,0,0,0x3000,0,0,0]):word(ctx+8*i,value)
for va,value in {0x6fab4f80:0x4000,0x41b4:0x5000,0x4214:0x5000,0x3014:0,0x3004:0x6000,0x5014:0x7000,0x6008:0x1a0066,0x6030:0x7000,0x6034:0,0x7000:0x6f931934,0x7030:0x68706561}.items():word(base+va,value)
frame=types.SimpleNamespace(GetThread=lambda:types.SimpleNamespace(GetProcess=lambda:process,GetThreadID=lambda:7),FindRegister=lambda name:types.SimpleNamespace(GetValueAsUnsigned=lambda:ctx))
class BP:
 disabled=False
 def SetEnabled(self,value):self.disabled=not value
bp=BP();location=types.SimpleNamespace(GetBreakpoint=lambda:bp)
import os,json
with tempfile.TemporaryDirectory() as tmp:
 os.environ['REFROZEN_SAMPLE_LOG']=str(Path(tmp)/'samples.jsonl')
 m.reset()
 stop=m.sample(frame,location,None)
 row=json.loads(Path(os.environ['REFROZEN_SAMPLE_LOG']).read_text())
 check('guest-context-and-target',not stop and row['retained']=='0x7000' and row['retained_30']=='0x68706561' and row['event_30']=='0x7000' and row['thread']==7)
 check('event-discriminator', row.get('event_kind') == '0x1a0066')
 check('actual-guest-base',all(address>=base for address,size in process.reads if address not in [0x1000]+[ctx+8*i for i in range(8)]))
 for i in range(11):stop=m.sample(frame,location,None)
 check('bounded-samples',stop and bp.disabled and len(Path(os.environ['REFROZEN_SAMPLE_LOG']).read_text().splitlines())==12)
 # Invalid guest arithmetic must stop before reaching ReadMemory for the range.
 process.reads=[]
 try:m.guest_word(process,base,0xfffffffe);invalid=False
 except RuntimeError:invalid=True
 check('guest-address-wrap',invalid and not process.reads)
 m.reset();bp.disabled=False;memory[base+0x5014]=b''
 check('read-error-stops',m.sample(frame,location,None) and bp.disabled)
 check('error-evidence', 'error' in json.loads(Path(os.environ['REFROZEN_SAMPLE_LOG']).read_text().splitlines()[-1]))
# World-event entry uses the same Ctx ECX and guest stack ABI as select entry.
with tempfile.TemporaryDirectory() as tmp:
 os.environ['REFROZEN_SAMPLE_LOG']=str(Path(tmp)/'world.jsonl')
 for va,value in {0x6008:0x1a0011,0x6024:0x3f000000,0x6028:0x3e800000,0x5240:0x6200,0x5244:0x7100,0x7100:0x12345678,0x7130:0x6e676f6c}.items():word(base+va,value)
 try:
  m.reset('world');bp.disabled=False
  stop=m.sample(frame,location,None)
  row=json.loads(Path(os.environ['REFROZEN_SAMPLE_LOG']).read_text())
  valid=(not stop and row.get('phase')=='world' and row.get('world_frame')=='0x5000' and row.get('coordinate_bits')==['0x3f000000','0x3e800000'] and row.get('field_240')=='0x6200' and row.get('target_ref')=='0x7100' and row.get('field_08')=='0x1a0011')
 except (TypeError,KeyError):valid=False
 check('world-event-abi',valid)
 check('world-target-identity',row.get('target_vtable')=='0x12345678' and row.get('target_30')=='0x6e676f6c')
 try:m.reset('unknown');invalid=False
 except ValueError:invalid=True
 except TypeError:invalid=False
 check('unknown-phase-rejected',invalid)
 names=[];original_symbol=m.symbol
 m.symbol=lambda target,name: names.append(name) or loaded
 target.BreakpointCreateBySBAddress=lambda address:types.SimpleNamespace(SetScriptCallbackFunction=lambda name:None,GetID=lambda:1,SetEnabled=lambda value:None)
 debugger=types.SimpleNamespace(GetSelectedTarget=lambda:target)
 try:
  m.install(debugger,'world')
  check('world-entry-symbol', names[0]=='_ZN6recomp3gen10f_6F39C010ERNS_3CtxE')
 finally:m.symbol=original_symbol

# Original 6F03FA30 uses two tables, eight-byte entries and generation tags.
# Values are hand-computed from independently decoded x86 instructions.
def resolve_case(index=2, generation=9, changes=None):
 values={0x6fab7788:0x10000,0x1001c:3,0x1000c:0x20000,
         0x1003c:4,0x1002c:0x30000,
         0x20010:0xfffffffe,0x20014:0x40000,0x40018:9,
         0x30018:0xfffffffe,0x3001c:0x50000,0x50018:10}
 if changes:values.update(changes)
 reads=[]
 def rd(address):
  reads.append(address)
  if not 0<address<=0xfffffffc:raise RuntimeError('wrapping read')
  return values[address]
 try:result=m.resolve_reference(rd,index,generation)
 except AttributeError:result=None
 return result,reads
check('reference-primary',resolve_case()[0]==0x40000)
check('reference-secondary-sign-mask',resolve_case(0x80000003,10)[0]==0x50000)
check('reference-generation',resolve_case(generation=8)[0]==0)
result,reads=resolve_case(index=3)
check('reference-count-bound',result==0 and 0x20018 not in reads)
result,reads=resolve_case(changes={0x20010:0xffffffff})
check('reference-free-slot',result==0 and 0x20014 not in reads)
result,reads=resolve_case(changes={0x20014:0})
check('reference-null-object',result==0 and 0x18 not in reads)
result,reads=resolve_case(changes={0x1000c:0xfffffff0})
check('reference-entry-overflow',result==0 and all(a<=0xfffffffc for a in reads))
result,reads=resolve_case(changes={0x6fab7788:0})
check('reference-uninitialized',result==0 and reads==[0x6fab7788])
result,reads=resolve_case(changes={0x20014:0xfffffff0})
check('reference-object-overflow',result==0 and all(a<=0xfffffffc for a in reads))

# Player+38 holds a pointer, not an embedded ref. IsUnitAlly then uses
# pointee+38 as the reference container, hence index+40/generation+44.
def relation_case(changes=None):
 values={0x6fab65f4:0x8000,0x8028:1,0x805c:0x9000,
         0x9038:0xa000,0x9078:4,0x907c:9,0xa040:2,0xa044:9,
         0x6fab7788:0x10000,0x1001c:3,0x1000c:0x20000,
         0x20010:0xfffffffe,0x20014:0x40000,0x40018:9,
         0x40078:0x5}
 if changes:values.update(changes)
 reads=[]
 def rd(address):reads.append(address);return values[address]
 try:result=m.local_ally_mask(rd)
 except AttributeError:result=None
 return result,reads
check('relation-pointer-indirection',relation_case()[0]==5)
check('relation-uninitialized-unknown',relation_case({0x9038:0})[0] is None)
check('relation-invalid-reference-unknown',relation_case({0xa044:8})[0] is None)
check('relation-zero-mask-valid',relation_case({0x40078:0})[0]==0)
check('relation-invalid-local-slot',relation_case({0x8028:16})[0] is None)

with tempfile.TemporaryDirectory() as tmp:
 m.base_symbol=Address(0x1000)
 os.environ['REFROZEN_SAMPLE_LOG']=str(Path(tmp)/'relations.jsonl')
 for va,value in {0x7100:0x6f931934,0x6f931a20:0x6f28b1d0,0x7158:2,
                  0x6fab65f4:0x8000,0x8028:1,0x805c:0x9000,
                  0x9038:0xa000,0x9078:4,0x907c:9,0xa040:2,0xa044:9,
                  0x6fab7788:0x10000,0x1001c:3,0x1000c:0x20000,
                  0x20010:0xfffffffe,0x20014:0x40000,0x40018:9,
                  0x40078:5}.items():word(base+va,value)
 try:
  m.reset('relations');bp.disabled=False;stop=m.sample(frame,location,None)
  row=json.loads(Path(os.environ['REFROZEN_SAMPLE_LOG']).read_text())
  valid=not stop and row.get('local_ally_mask')=='0x5' and row.get('target_owner')==2 and row.get('target_allied') is True
 except ValueError:valid=False
 check('relation-sampler-wiring',valid)
 # Reject unsupported virtual owners; raw owner offset is only proved here.
 word(base+0x6f931a20,0x12345678)
 try:
  m.reset('relations');stop=m.sample(frame,location,None)
  row=json.loads(Path(os.environ['REFROZEN_SAMPLE_LOG']).read_text().splitlines()[-1])
  valid=not stop and 'target_owner' not in row and 'target_allied' not in row
 except ValueError:valid=False
 check('relation-unknown-owner-virtual',valid)

# Actual normal-rightclick observation is 1A0064, not 1A0065. Only
# those typed events own the coordinate/button/object fields below.
with tempfile.TemporaryDirectory() as tmp:
 os.environ['REFROZEN_SAMPLE_LOG']=str(Path(tmp)/'dispatch.jsonl')
 for va,value in {0x6008:0x1a0064,0x601c:0xc5f86c8f,0x6020:0x45176ac2,0x6028:4,0x6030:0x7100,0x7100:0x6f931934,0x7130:0x6e676f6c}.items():word(base+va,value)
 try:
  m.reset('dispatch');stop=m.sample(frame,location,None)
  row=json.loads(Path(os.environ['REFROZEN_SAMPLE_LOG']).read_text().splitlines()[-1])
  valid=not stop and row.get('phase')=='dispatch' and row.get('coordinate_bits')==['0xc5f86c8f','0x45176ac2'] and row.get('button_mask')==4 and row.get('target_ref')=='0x7100' and row.get('target_30')=='0x6e676f6c'
 except ValueError:valid=False
 check('dispatch-rightclick-event-layout',valid)
 # Independent original 6F37C18D reads event+38 for class1A0065;
 # +30 is deliberately a different valid object to detect cross-layout reads.
 word(base+0x6008,0x1a0065);word(base+0x6038,0x7200)
 word(base+0x7200,0x6f92eaf4);word(base+0x7230,0x4c546c74)
 process.reads=[];m.reset('dispatch');stop=m.sample(frame,location,None)
 row=json.loads(Path(os.environ['REFROZEN_SAMPLE_LOG']).read_text().splitlines()[-1])
 check('dispatch-event65-distinct-target',not stop and row.get('target_ref')=='0x7200' and row.get('target_30')=='0x4c546c74' and (base+0x6030,4) not in process.reads)
 # An unrelated shorter event supplies just its discriminator. Never read
 # fields with the same offsets from a different event class.
 word(base+0x6008,0x50065);process.reads=[]
 try:
  m.reset('dispatch');m.sample(frame,location,None)
  row=json.loads(Path(os.environ['REFROZEN_SAMPLE_LOG']).read_text().splitlines()[-1])
  valid='error' not in row and 'target_ref' not in row and 'coordinate_bits' not in row and (base+0x6030,4) not in process.reads
 except ValueError:valid=False
 check('dispatch-other-event-not-object',valid)
 names=[];original_symbol=m.symbol
 m.symbol=lambda target,name: names.append(name) or loaded
 try:
  m.install(debugger,'dispatch')
  valid=names[0]=='_ZN6recomp3gen10f_6F383360ERNS_3CtxE'
 except ValueError:valid=False
 finally:m.symbol=original_symbol
 check('dispatch-entry-symbol',valid)

# Original 6F381F30 receives the normal-mode mouse event at [ESP+4].
# Left selection and right command share this layout, while active-mode
# identity is read separately from CGameUI (not inferred from the target).
with tempfile.TemporaryDirectory() as tmp:
 os.environ['REFROZEN_SAMPLE_LOG']=str(Path(tmp)/'click.jsonl')
 m.base_symbol=Address(0x1000)
 for va,value in {0x6008:0x1a0064,0x601c:0xc5f86c8f,0x6020:0x45176ac2,
                  0x6028:1,0x6030:0x7100,0x7100:0x6f931934,0x7130:0x6e676f6c,
                  0x6fab4f80:0x4000,0x41b4:0x5000,0x4214:0x5000}.items():word(base+va,value)
 try:
  m.reset('click');bp.disabled=False;stop=m.sample(frame,location,None)
  row=json.loads(Path(os.environ['REFROZEN_SAMPLE_LOG']).read_text().splitlines()[-1])
  valid=not stop and row.get('phase')=='click' and row.get('button_mask')==1 and row.get('target_30')=='0x6e676f6c'
 except ValueError:valid=False
 check('click-left-current-object',valid)
 check('click-normal-mode-identity',valid and row.get('active_mode')=='0x5000' and row.get('normal_mode')=='0x5000' and row.get('mode')=='0x5000')
 word(base+0x6028,4);word(base+0x41b4,0x9000)
 try:
  m.reset('click');stop=m.sample(frame,location,None)
  row=json.loads(Path(os.environ['REFROZEN_SAMPLE_LOG']).read_text().splitlines()[-1])
  valid=not stop and row.get('button_mask')==4 and row.get('active_mode')=='0x9000' and row.get('normal_mode')=='0x5000'
 except ValueError:valid=False
 check('click-right-and-modal-distinct',valid)
 word(base+0x6008,0x50065);process.reads=[]
 try:
  m.reset('click');stop=m.sample(frame,location,None)
  row=json.loads(Path(os.environ['REFROZEN_SAMPLE_LOG']).read_text().splitlines()[-1])
  valid=not stop and 'target_ref' not in row and (base+0x6030,4) not in process.reads
 except ValueError:valid=False
 check('click-untyped-no-target-read',valid)
 names=[];original_symbol=m.symbol
 m.symbol=lambda target,name:names.append(name) or loaded
 try:
  m.install(debugger,'click');valid=names[0]=='_ZN6recomp3gen10f_6F381F30ERNS_3CtxE'
 except ValueError:valid=False
 finally:m.symbol=original_symbol
 check('click-entry-symbol',valid)

# Observed raw button event400500C8 at original6F3983E0: +14 button,
# +24/+28 normalized coordinates, NOT a retained hover target.
with tempfile.TemporaryDirectory() as tmp:
 os.environ['REFROZEN_SAMPLE_LOG']=str(Path(tmp)/'button.jsonl')
 m.base_symbol=Address(0x1000)
 for va,value in {0x6008:0x400500c8,0x6014:1,0x6024:0x3f000000,0x6028:0x3e800000}.items():word(base+va,value)
 process.reads=[]
 try:
  m.reset('button');stop=m.sample(frame,location,None)
  row=json.loads(Path(os.environ['REFROZEN_SAMPLE_LOG']).read_text())
  valid=not stop and row.get('phase')=='button' and row.get('button_mask')==1 and row.get('coordinate_bits')==['0x3f000000','0x3e800000']
 except ValueError:valid=False
 check('raw-button-abi',valid)
 check('raw-button-no-hover-target',valid and 'target_ref' not in row and (base+0x5244,4) not in process.reads)
 word(base+0x6008,0x50065);process.reads=[]
 try:
  m.reset('button');m.sample(frame,location,None)
  row=json.loads(Path(os.environ['REFROZEN_SAMPLE_LOG']).read_text().splitlines()[-1])
  valid='error' not in row and 'button_mask' not in row and (base+0x6014,4) not in process.reads
 except ValueError:valid=False
 check('raw-button-discriminator',valid)
 names=[];original_symbol=m.symbol;m.symbol=lambda target,name:names.append(name) or loaded
 try:
  m.install(debugger,'button');valid=names[0]=='_ZN6recomp3gen10f_6F3983E0ERNS_3CtxE'
 except ValueError:valid=False
 finally:m.symbol=original_symbol
 check('raw-button-entry',valid)

# Reinstalling a diagnostic must retire the prior callback before its state
# counters are reset; otherwise one event is counted by multiple breakpoints.
old_bp=types.SimpleNamespace(enabled=True)
old_bp.SetEnabled=lambda value:setattr(old_bp,'enabled',value)
m.state['breakpoints']=[old_bp]
new_bp=types.SimpleNamespace(SetScriptCallbackFunction=lambda value:None,GetID=lambda:2,
                             SetEnabled=lambda value:None)
target.BreakpointCreateBySBAddress=lambda address:new_bp
original_symbol=m.symbol
m.symbol=lambda target,name:loaded
try:
 m.install(debugger,'dispatch')
 check('target-reinstall-retires-breakpoints',not old_bp.enabled and m.state.get('breakpoints')==[new_bp])
finally:m.symbol=original_symbol

if fail:raise SystemExit(1)
