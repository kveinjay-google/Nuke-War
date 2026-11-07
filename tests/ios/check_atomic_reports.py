#!/usr/bin/env python3
"""Strict read-only collector for 112 physical atomic fixture reports."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import uuid
OPERATIONS=['inc32','dec32','xadd32','xchg32','cmp32','cmp32fail','cmp64','cmp64fail']
MODES=[0,1,2,3,4,5,16,17,32,33,65,97,128,129]
EXPECTED=[(1,7,0,1),(0xffffffff,7,0,0x95),(1,0,0,0),(9,0,0,1),
          (9,0,9,0x44),(0,0,9,0),(0x100000009,0,0,0x41),(0,0,0,1)]
EXCLUSIONS=['unaligned atomics','8/16-bit opaque atomics','cross-page atomic semantics',
            'arbitrary HLE raw memory','guest VirtualProtect enforcement','performance']
GATE='full-runtime/combined-atomic-PE/generated-five-functions/one-process-per-case'

def require(ok, message):
    if not ok: raise ValueError(message)

def validate_manifest(manifest):
    data=dict(manifest); build_id=data.pop('build_id',None)
    require(build_id==hashlib.sha256(json.dumps(data,sort_keys=True,separators=(',',':')).encode()).hexdigest(),'manifest build ID hash mismatch')
    require(manifest.get('schema')=='refrozen.atomic-runtime-build-manifest.v1','manifest schema')
    require(manifest.get('operations')==OPERATIONS and manifest.get('modes')==MODES and manifest.get('linked_functions')==5,'manifest matrix')
    require(len(manifest.get('fixture_sha256',''))==64 and bool(manifest.get('compiler')),'manifest fixture/compiler')
    require(manifest.get('record_gate')=='exact-primary-20000000/write-and-nested-21000000/write.v1','manifest strict write record gate')
    require(bool(manifest.get('sources')) and all(len(v)==64 for v in manifest['sources'].values()),'manifest source hashes')
    for key,level in [('runtime_flags','-O3'),('dispatch_flags','-O2'),('hle_flags','-O2'),('process_flags','-O2'),('generated_flags','-O2')]:
        flags=manifest.get(key,'').split(); levels=[f for f in flags if f.startswith('-O')]
        require('-flto=thin' in flags and '-DNDEBUG' in flags and bool(levels) and levels[-1]==level,'manifest '+key)
    for flag in ['-fnon-call-exceptions','-fno-omit-frame-pointer','-mno-omit-leaf-frame-pointer']:
        require(flag in manifest['generated_flags'].split(),'manifest generated flag '+flag)

def check(root, manifest):
    validate_manifest(manifest)
    metadata={k:v for k,v in manifest.items() if k!='sources'}
    ids=set(); common=None
    for index,op in enumerate(OPERATIONS):
        for mode in MODES:
            label=f'{op}/{mode}'
            paths=list(root.rglob(f'atomic-{op}-mode-{mode}.json'))
            require(len(paths)==1,label+': missing/duplicate report')
            r=json.loads(paths[0].read_text())
            require(r.get('build')==metadata and r.get('build_id')==manifest['build_id'],label+': build identity')
            expected={'schema':'refrozen.optimized-atomic-runtime.v1','phase':'finished','operation':op,
                      'operation_index':index,'mode':mode,'main_thread':True,'passed':True,'finished':1,
                      'linked_functions':5,'faults':1+bool(mode&32)+bool(mode&64),'invalid_record':0,
                      'resumed':mode&1,'touched':int(bool(mode&2) and not bool(mode&16)),
                      'hle_depth':1,'boundary_enabled':True,'result_checked':not bool(mode&1),
                      'platform':'iPhoneOS arm64','runtime_gate':GATE,'whole_game_seh_accepted':False,
                      'exclusions':EXCLUSIONS}
            for key,value in zip(['expected_memory','expected_eax','expected_edx','expected_flags'],EXPECTED[index]): expected[key]=value
            values=EXPECTED[index] if not mode&1 else (0,0,0,0)
            for key,value in zip(['memory','eax','edx','flags'],values): expected[key]=value
            for key,value in expected.items():
                require(type(r.get(key)) is type(value) and r.get(key)==value,label+': invalid '+key)
            run_id=r.get('run_id')
            try: uuid.UUID(run_id)
            except (ValueError,TypeError,AttributeError): raise ValueError(label+': invalid run ID')
            require(run_id not in ids,label+': duplicate run ID'); ids.add(run_id)
            start,end=r.get('started_unix'),r.get('finished_unix')
            require(all(type(v) in [int,float] and math.isfinite(v) and v>0 for v in [start,end]) and end>=start,label+': timestamps')
            fields={key:r.get(key) for key in ['compiler','os_version','device_model','hardware_machine','runtime_gate','exclusions']}
            require(all(fields.get(k) for k in ['compiler','os_version','device_model','hardware_machine']),label+': missing device metadata')
            if common is None: common=fields
            require(fields==common,label+': mixed device/compiler metadata')
    return {'schema':'refrozen.atomic-runtime-aggregate.v1','passed':True,'build_id':manifest['build_id'],
            'reports':112,'operations':OPERATIONS,'modes':MODES,'whole_game_seh_accepted':False,
            'scope':'physical-device aligned32/64 controlled fixture only'}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('reports',type=Path);p.add_argument('--manifest',type=Path,required=True)
    a=p.parse_args()
    try: print(json.dumps(check(a.reports.resolve(),json.loads(a.manifest.read_text())),indent=2))
    except (ValueError,KeyError,OSError) as e: p.exit(1,str(e)+'\n')
