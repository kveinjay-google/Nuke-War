#!/usr/bin/env python3
"""Build-only iPhoneOS fixture using the already-built full game runtime."""
import hashlib,json,re,shlex,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; BUILD=ROOT/'build/ios-hle-interlocked-runtime'; GENERATED=ROOT/'build/ios-hle-interlocked-fixture'; GAME=ROOT/'build/ios-game'
OPS=['inc32','dec32','exchange32','compare32','compare32fail']; MODES=[256,0,1,128,129,512,513,32,33,160,161,64,65]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(args,log):
 with (BUILD/log).open('w') as f:subprocess.run(args,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,check=True)
def flags(text,token):
 for b in text.split('\n\n'):
  if b.startswith('build ') and token in b and ' FLAGS = ' in b:return re.search(r'^  FLAGS = (.+)$',b,re.M)[1]
 raise ValueError(token)
def sources():
 paths=list((ROOT/'tools/x86recomp/src').rglob('*'))+list((ROOT/'platform/ios/hle-interlocked-runtime').rglob('*'))+list(GENERATED.rglob('*'))+list((ROOT/'tests/ios').glob('hle_interlocked_*'))
 paths += [ROOT/'tests/test_loader.py']
 return {str(p.relative_to(ROOT)):digest(p) for p in sorted(paths) if p.is_file() and '__pycache__' not in p.parts}
def main():
 BUILD.mkdir(exist_ok=True)
 run([sys.executable,'-I','tests/ios/hle_interlocked_generate.py','--out',str(GENERATED)],'generate.log')
 lift=(GENERATED/'lifted/lift_report.txt').read_text();assert re.search(r'^functions 5$',lift,re.M) and not lift.split('unimplemented:',1)[1].split('warnings:',1)[0].strip(), 'incomplete lift'
 game=(GAME/'build.ninja').read_text();block=next(b for b in game.split('\n\n') if b.startswith('build ReFrozenIOS.app/ReFrozenIOS:'))
 raw=shlex.split(re.search(r'^  LINK_LIBRARIES = (.+)$',block,re.M)[1]); libs=[];archives={};i=0
 while i<len(raw):
  x=raw[i]
  if x=='-Xlinker' and raw[i+1]=='-force_load':
   p=(GAME/raw[i+3]).resolve();libs.append('-Wl,-force_load,"'+str(p)+'"');archives[str(p)]=digest(p);i+=4;continue
  if x=='-Xlinker' and raw[i+1]=='-weak_framework':libs.append('-Wl,-weak_framework,'+raw[i+3]);i+=4;continue
  if x=='-framework':libs.append('-framework '+raw[i+1]);i+=2;continue
  if x.endswith(('.a','.tbd')):
   p=(GAME/x).resolve();libs.append(str(p));archives[str(p)]=digest(p)
  else:libs.append(x)
  i+=1
 (BUILD/'runtime-import.cmake').write_text('set(REUSED_LINK_LIBRARIES\n'+''.join('  [==['+x+']==]\n' for x in libs)+')\n')
 # A generated resource must exist before CMake configure; stamp it immediately afterward.
 (BUILD/'hle-interlocked-build-manifest.json').write_text('{}\n')
 sdk=subprocess.check_output(['xcrun','--sdk','iphoneos','--show-sdk-path'],text=True).strip()
 run(['cmake','-S','platform/ios/hle-interlocked-runtime','-B',str(BUILD),'-G','Ninja','-DCMAKE_SYSTEM_NAME=iOS','-DCMAKE_OSX_SYSROOT='+sdk,'-DCMAKE_OSX_ARCHITECTURES=arm64','-DCMAKE_OSX_DEPLOYMENT_TARGET=16.0','-DCMAKE_BUILD_TYPE=Release','-DCMAKE_TRY_COMPILE_TARGET_TYPE=STATIC_LIBRARY'],'configure.log')
 manifest={'schema':'refrozen.hle-interlocked-build-manifest.v1','fixture_sha256':digest(GENERATED/'t.exe'),'sources':sources(),'operations':OPS,'modes':MODES,'cases':[[o,m] for o in range(5) for m in MODES]+[[0,2],[0,3]],'linked_functions':5,'reused_archives':archives,'runtime_build_ninja_sha256':digest(GAME/'build.ninja'),'compiler':subprocess.check_output(['xcrun','clang','--version'],text=True).splitlines()[0]}
 for key,token in [('runtime','platform.cpp.o'),('dispatch','dispatch.cpp.o'),('hle','hle/hle.cpp.o'),('kernel32','hle/kernel32.cpp.o'),('process','process.cpp.o')]:manifest[key+'_flags']=flags(game,'recomp_runtime.dir/src/runtime/'+token)
 manifest['link_flags']=re.search(r'^  FLAGS = (.+)$',next(b for b in (BUILD/'build.ninja').read_text().split('\n\n') if b.startswith('build ReFrozenHLEInterlockedRuntime.app/ReFrozenHLEInterlockedRuntime:')),re.M)[1]
 manifest['generated_flags']=flags((BUILD/'build.ninja').read_text(),'gen_000.cpp.o')
 manifest['build_id']=hashlib.sha256(json.dumps(manifest,sort_keys=True,separators=(',',':')).encode()).hexdigest()
 (BUILD/'hle-interlocked-build-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 metadata={k:v for k,v in manifest.items() if k!='sources'}
 (BUILD/'hle-interlocked-build-id.h').write_text('#pragma once\nstatic constexpr const char kHLEBuildMetadata[]=R"HLEMETA('+json.dumps(metadata,sort_keys=True)+')HLEMETA";\n')
 run([sys.executable,'-I','scripts/ios/run_bounded.py','--seconds','1800','--threads','64','cmake','--build',str(BUILD),'--parallel','2'],'build.log')
 assert sources()==manifest['sources'],'sources changed'
 assert all(digest(Path(p))==h for p,h in archives.items()),'reused archive changed'
 app=BUILD/'ReFrozenHLEInterlockedRuntime.app';exe=app/'ReFrozenHLEInterlockedRuntime'
 assert digest(app/'t.exe')==manifest['fixture_sha256']
 assert json.loads((app/'hle-interlocked-build-manifest.json').read_text())==manifest
 assert manifest['build_id'].encode() in exe.read_bytes()
 linkmap=(BUILD/'ReFrozenHLEInterlockedRuntime.linkmap').read_text(errors='replace')
 for s in ['f_00401000','f_00401100','f_00401200','f_00401300','f_00401500','EnsureInterlockedAccess','RaiseAccessViolation','RunProcess','InterlockedIncrement','InterlockedDecrement','InterlockedExchange','InterlockedCompareExchange']:assert s in linkmap,s
 platform=subprocess.check_output(['xcrun','vtool','-show-build',str(exe)],text=True);assert 'IOS' in platform and 'IOSSIMULATOR' not in platform
 report={'passed':True,'build_id':manifest['build_id'],'app':str(app),'executable_sha256':digest(exe),'cases':67,'device_run':False,'signed':False,'whole_game_seh_accepted':False}
 (BUILD/'build-report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
