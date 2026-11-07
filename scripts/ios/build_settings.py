#!/usr/bin/env python3
"""Resolve generated-code and fault-memory settings without changing the cache."""
from pathlib import Path
import argparse
import os

def resolve(root, cache, environ):
    root=Path(root).resolve(); cache=Path(cache)
    values={}
    if cache.exists():
        for line in cache.read_text().splitlines():
            if line.startswith(('REFROZEN_GENERATED:', 'RECOMP_FAULTABLE_MEMORY:')):
                key,value=line.split('=',1);values[key.split(':',1)[0]]=value
        if not all(values.get(k) for k in ('REFROZEN_GENERATED','RECOMP_FAULTABLE_MEMORY')):
            raise ValueError('Incomplete existing cache; refusing to replace its build settings')
    generated=environ.get('RF_GENERATED',values.get('REFROZEN_GENERATED',str(root/'game/generated/ios-126a-atomic')))
    generated=str((root/generated).resolve())
    mode=environ.get('RF_FAULTABLE_MEMORY',values.get('RECOMP_FAULTABLE_MEMORY','ON'))
    if mode not in ('ON','OFF'):
        raise ValueError('RF_FAULTABLE_MEMORY must be ON or OFF')
    if values and (generated!=str((root/values['REFROZEN_GENERATED']).resolve()) or mode!=values['RECOMP_FAULTABLE_MEMORY']):
        raise ValueError('Override conflicts with existing cache; use a separate build directory for experiments')
    return generated,mode

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--cache',type=Path,required=True)
    parser.add_argument('--field',choices=['generated','faultable'],required=True)
    args=parser.parse_args()
    try:settings=resolve(args.root,args.cache,os.environ)
    except (OSError,ValueError) as error:parser.error(str(error))
    print(settings[0 if args.field=='generated' else 1])
