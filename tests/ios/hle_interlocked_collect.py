#!/usr/bin/env python3
"""Strict read-only collector: all 67 real HLE cases, one launch per report."""
import argparse,hashlib,json,math,uuid
from pathlib import Path
OPS=['inc32','dec32','exchange32','compare32','compare32fail'];MODES=[256,0,1,128,129,512,513,32,33,160,161,64,65]
CASES=[[o,m] for o in range(5) for m in MODES]+[[0,2],[0,3]]
GATE='full-runtime/real-kernel32-interlocked/generated-five-functions/one-process-per-case'
EXCLUSIONS=['unaligned atomics','cross-page atomic semantics','arbitrary HLE raw memory','concurrent VM changes','host-only mprotect faults','performance']
def require(ok,msg):
 if not ok:raise ValueError(msg)
def validate_manifest(manifest):
 data=dict(manifest);bid=data.pop('build_id',None)
 require(bid==hashlib.sha256(json.dumps(data,sort_keys=True,separators=(',',':')).encode()).hexdigest(),'manifest hash')
 require(manifest.get('schema')=='refrozen.hle-interlocked-build-manifest.v1','manifest schema')
 require(manifest.get('operations')==OPS and manifest.get('modes')==MODES and manifest.get('cases')==CASES and manifest.get('linked_functions')==5,'manifest matrix')
 for key in ['fixture_sha256','runtime_build_ninja_sha256']:require(isinstance(manifest.get(key),str) and len(manifest[key])==64,'manifest '+key)
 for key in ['sources','reused_archives']:require(bool(manifest.get(key)) and all(type(v)is str and len(v)==64 for v in manifest[key].values()),'manifest '+key)
 for key in ['runtime','dispatch','hle','kernel32','process']:
  flags=manifest.get(key+'_flags','').split();levels=[f for f in flags if f.startswith('-O')]
  require(bool(levels) and levels[-1]=='-O2' and '-DNDEBUG' in flags and not any(f.startswith('-flto') for f in flags),'manifest '+key+' flags')
 require('-O3' in manifest.get('link_flags','').split() and '-flto=thin' in manifest['link_flags'].split(),'link flags')
 for lib in ['librecomp_runtime.a','librecomp_d3d9.a','librecomp_opengl.a','libSDL3.a']:require(any(Path(p).name==lib for p in manifest['reused_archives']),'missing full runtime '+lib)
 flags=manifest.get('generated_flags','').split();levels=[f for f in flags if f.startswith('-O')]
 require(bool(levels) and levels[-1]=='-O2' and '-flto=thin' in flags and '-DNDEBUG' in flags,'generated flags')
 for f in ['-fnon-call-exceptions','-fno-omit-frame-pointer','-mno-omit-leaf-frame-pointer']:require(f in flags,'generated '+f)
def check(root,manifest):
 validate_manifest(manifest);metadata={k:v for k,v in manifest.items() if k!='sources'};ids=set();common=None
 expected_paths={f'hle-interlocked-{OPS[o]}-mode-{m}.json' for o,m in CASES}
 actual=list(root.rglob('hle-interlocked-*.json'))
 require(len(actual)==67 and {p.name for p in actual}==expected_paths,'missing/duplicate/extra report')
 for o,m in CASES:
  op=OPS[o];label=f'{op}/{m}';path=next(p for p in actual if p.name==f'hle-interlocked-{op}-mode-{m}.json');r=json.loads(path.read_text())
  require(r.get('build')==metadata and r.get('build_id')==manifest['build_id'],label+' build identity')
  mem=1 if m&2 or o==0 else 0xffffffff if o==1 else 0 if o==4 else 9
  result=1 if m&2 or o==0 else 0xffffffff if o==1 else 0
  faults=0 if m==256 else 1+int(bool(m&96))
  expected={'schema':'refrozen.hle-interlocked-runtime.v1','phase':'finished','operation':op,'operation_index':o,'mode':m,'main_thread':True,'passed':True,'finished':1,'linked_functions':5,'faults':faults,'invalid_record':0,'resumed':m&1,'seen':faults,'hle_depth':1,'boundary_enabled':True,'result_checked':not bool(m&1),'memory':0 if m&1 else mem,'eax':0 if m&1 else result,'nested_memory':int(bool(m&96)),'expected_memory':mem,'expected_eax':result,'platform':'iPhoneOS arm64','runtime_gate':GATE,'whole_game_seh_accepted':False,'exclusions':EXCLUSIONS}
  for k,v in expected.items():require(type(r.get(k))is type(v) and r.get(k)==v,label+' invalid '+k)
  try:uuid.UUID(r.get('run_id'))
  except (ValueError,TypeError,AttributeError):raise ValueError(label+' run ID')
  require(r['run_id'] not in ids,label+' duplicate run ID');ids.add(r['run_id'])
  start,end=r.get('started_unix'),r.get('finished_unix');require(all(type(v)in[int,float] and math.isfinite(v) and v>0 for v in [start,end]) and end>=start,label+' timestamps')
  fields={k:r.get(k) for k in ['compiler','os_version','device_model','hardware_machine']};require(all(type(v)is str and v for v in fields.values()),label+' metadata')
  if common is None:common=fields
  require(fields==common,label+' mixed device/compiler')
 return {'schema':'refrozen.hle-interlocked-aggregate.v1','passed':True,'build_id':manifest['build_id'],'reports':67,'whole_game_seh_accepted':False,'scope':'physical-device naturally aligned32 serialized VM HLE Interlocked fixture only'}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('reports',type=Path);p.add_argument('--manifest',type=Path,required=True);a=p.parse_args()
 try:print(json.dumps(check(a.reports,json.loads(a.manifest.read_text())),indent=2))
 except (ValueError,KeyError,OSError)as e:p.exit(1,str(e)+'\n')
