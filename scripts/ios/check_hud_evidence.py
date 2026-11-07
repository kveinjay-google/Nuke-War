#!/usr/bin/env python3
"""Compare original HUD balances in landscape screenshots; no gameplay control.

OCR is supporting evidence only. A resource delta never certifies construction
completion, combat, victory or match acceptance. Unknown/ambiguous OCR fails.
"""
import argparse
import hashlib
import json
import math
import re
import subprocess
from pathlib import Path

FIELDS={'gold':(.59,.68),'lumber':(.70,.79),'food':(.84,.90)}

def resources(rows):
    if not isinstance(rows,list):raise ValueError('OCR observations must be a list')
    for row in rows:
        if not isinstance(row,dict) or not isinstance(row.get('text'),str):raise ValueError('invalid OCR observation')
        for key in ('x','y','width','height','confidence'):
            number=row.get(key)
            if type(number) not in (int,float) or not math.isfinite(number) or not 0<=number<=1:
                raise ValueError('invalid normalized OCR field: '+key)
    result={}
    for name,(left,right) in FIELDS.items():
        candidates=[]
        for row in rows:
            center=row['x']+row['width']/2
            if not (left<=center<=right and row['y']>=.955 and row['confidence']>=.5):continue
            value=row['text'].strip()
            pattern=r'[0-9]+\s*/\s*[0-9]+' if name=='food' else r'[0-9]+'
            if re.fullmatch(pattern,value):candidates.append(value)
        if len(candidates)!=1:raise ValueError(f'{name}: expected one unambiguous numeric HUD observation, got {candidates}')
        if name=='food':
            result['food_used'],result['food_cap']=map(int,candidates[0].split('/'))
        else:result[name]=int(candidates[0])
    return result

def matches_delta(before,after,expected):
    if not expected or not set(expected)<=set(before):raise ValueError('explicit known resource delta required')
    return all(after[k]-before[k]==v for k,v in expected.items())

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ocr',type=Path,required=True,help='compiled read_hud_text.swift executable')
    parser.add_argument('--before',type=Path,required=True)
    parser.add_argument('--after',type=Path,required=True)
    parser.add_argument('--delta',required=True,help='JSON object of exact expected deltas')
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    report={'scope':'HUD resource delta only; not gameplay or match acceptance','accepted':False}
    try:
        expected=json.loads(args.delta)
        if not isinstance(expected,dict) or any(type(v) is not int for v in expected.values()):raise ValueError('deltas must be an integer object')
        for name,path in [('before',args.before),('after',args.after)]:
            run=subprocess.run([str(args.ocr.resolve()),str(path.resolve())],capture_output=True,text=True,timeout=30,check=True)
            rows=json.loads(run.stdout)
            report[name]={'path':str(path.resolve()),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'observations':rows,'resources':resources(rows)}
        report['expected_delta']=expected
        report['accepted']=matches_delta(report['before']['resources'],report['after']['resources'],expected)
    except (ValueError,KeyError,OSError,subprocess.SubprocessError) as error:report['error']=str(error)
    args.out.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))
    return 0 if report['accepted'] else 1

if __name__=='__main__':raise SystemExit(main())
