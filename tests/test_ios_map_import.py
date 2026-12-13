#!/usr/bin/env python3
"""Production standalone map import: direct/ZIP, filters, bounds and preservation."""
from pathlib import Path
import subprocess,tempfile,zipfile,struct,hashlib,argparse,ctypes,os
root=Path(__file__).resolve().parents[1];out=root/'build/map-import-tests';out.mkdir(parents=True,exist_ok=True)
parser=argparse.ArgumentParser()
parser.add_argument('--sample',type=Path,help='Optional local playable classic map with a 512-byte HM3W preamble')
sample=parser.parse_args().sample
storm=Path(os.environ.get('REFROZEN_ROOT',root))/'tools/macos-stormlib'
storm_source=storm/'source/StormLib-9.40/src'
storm_library=storm/'lib/libstorm.dylib'
lib=ctypes.CDLL(str(storm_library))
for name,args in {
 'SFileCreateArchive':[ctypes.c_char_p,ctypes.c_uint32,ctypes.c_uint32,ctypes.POINTER(ctypes.c_void_p)],
 'SFileAddFileEx':[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_char_p,ctypes.c_uint32,ctypes.c_uint32,ctypes.c_uint32],
 'SFileCloseArchive':[ctypes.c_void_p],
}.items():
 f=getattr(lib,name);f.argtypes=args;f.restype=ctypes.c_bool
fixture=out/'maps.cpp';fixture.write_text(r'''
#include "GameMapImport.h"
#include <cstdio>
int main(int argc,char** argv){
 if(argc!=6)return 2;
 auto cancelAfterPublish=[&](uint64_t){
   return std::string_view(argv[4])!="cancel-publish"||
     !std::filesystem::exists(std::filesystem::path(argv[3])/"Maps/Download/First.w3x");
 };
 auto r=refrozen::ios::ImportStandaloneMaps(argv[1],argv[2],argv[3],argv[4],std::stoull(argv[5]),cancelAfterPublish);
 printf("%s\n%zu\n%llu\n%zu\n%zu\n",r.error.c_str(),r.files.size(),(unsigned long long)r.bytes,r.normalized,r.duplicates);
 return r?0:1;
}
''')
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-Wall','-Wextra','-Wno-deprecated-declarations','-I'+str(root/'platform/ios/game'),'-I'+str(storm_source),str(fixture),str(storm_library),'-Wl,-rpath,'+str(storm_library.parent),'-lz','-o',str(out/'maps')],check=True,timeout=30)
with tempfile.TemporaryDirectory(prefix='rf-maps-') as td:
 base=Path(td);stage=base/'private';stage.mkdir();game=base/'Game';game.mkdir();(game/'Maps').mkdir();(game/'Maps/Existing.w3x').write_bytes(b'existing');(game/'save.w3z').write_bytes(b'save')
 # Minimal container fixture, not a playable map. Test only importer validation.
 payload=b'HM3W'+bytes(508)+b'MPQ\x1a'+struct.pack('<IIHHIIII',32,32,0,3,32,32,0,0)
 one=base/'one.W3X';one.write_bytes(payload)
 def check(condition,message):
  if not condition: print('FAIL '+message,flush=True)
  assert condition,message
 def run(source,tag,ok=True,limit=1048576):
  r=subprocess.run([str(out/'maps'),str(source),str(stage),str(game),tag,str(limit)],capture_output=True,text=True,timeout=10)
  check((r.returncode==0)==ok,f'{tag}: {r.stdout.strip()} {r.stderr.strip()}')
  assert (game/'Maps/Existing.w3x').read_bytes()==b'existing' and (game/'save.w3z').read_bytes()==b'save'
  return r.stdout
 download=game/'Maps/Download'
 run(one,'direct');assert (download/'one.W3X').read_bytes()==payload
 assert run(one,'repeat').splitlines()[-1]=='1';assert len(list(download.iterdir()))==1
 other=base/'other';other.mkdir();same_name=other/one.name
 same_name.write_bytes(payload+b'different')
 run(same_name,'collision');assert (download/'one-2.W3X').read_bytes()==same_name.read_bytes()
 assert run(same_name,'repeat-collision').splitlines()[-1]=='1';assert len(list(download.iterdir()))==2
 assert (download/'one.W3X').read_bytes()==payload
 # Published map paths must respect our conservative legacy byte budget.
 long_name='神界危机-神魔争霸最终战役正式版.w3x'
 long_map=base/long_name;long_map.write_bytes(payload)
 before=set(download.iterdir());run(long_map,'long-unicode')
 added=set(download.iterdir())-before
 assert len(added)==1
 published=added.pop()
 assert len(('Maps/Download/'+published.name).encode())<64
 assert published.read_bytes()==payload
 assert run(long_map,'long-repeat').splitlines()[-1]=='1'
 # ZIP publication uses the same name policy; repeated content is not copied.
 unicode_zip=base/'unicode.zip'
 with zipfile.ZipFile(unicode_zip,'w') as z:z.writestr(long_name,payload)
 assert run(unicode_zip,'long-zip-repeat').splitlines()[-1]=='1'
 # Different map bytes must never overwrite the first long-name import.
 long_map.write_bytes(payload+b'other-content')
 before=set(download.iterdir());run(long_map,'long-distinct')
 distinct=(set(download.iterdir())-before).pop()
 assert distinct!=published and distinct.read_bytes()==long_map.read_bytes()
 assert published.read_bytes()==payload

 # Fixed short ASCII publication names keep legacy path consumers independent
 # of source encoding/punctuation. These are policy vectors, not playable maps.
 for index,name in enumerate(('木叶.w3x','Naruto [京.武] 6.85.W3X','Naruto 6.85.w3x')):
  data=payload+f'unsafe-{index}'.encode()
  path=base/name;path.write_bytes(data)
  expected='map-'+hashlib.sha256(data).hexdigest()[:24]+'.w3x'
  before=set(download.iterdir());run(path,f'unsafe-{index}')
  check(set(download.iterdir())-before=={download/expected},'MAP-NAME-CHARACTERS: unsafe source name was retained')
  check((download/expected).read_bytes()==data,'MAP-NAME-BYTES: renamed content changed')
  assert run(path,f'unsafe-repeat-{index}').splitlines()[-1]=='1'
  with zipfile.ZipFile(unicode_zip,'w') as z:z.writestr('nested/'+name,data)
  assert run(unicode_zip,f'unsafe-zip-{index}').splitlines()[-1]=='1'
 # A same-byte-length ASCII control also failed loading on the Air. Bound the
 # basename itself to the 32-byte generated-name envelope, including suffixes.
 ascii_long=base/('A'*42+'.w3x');data=payload+b'long-ascii';ascii_long.write_bytes(data)
 expected='map-'+hashlib.sha256(data).hexdigest()[:24]+'.w3x'
 before=set(download.iterdir());run(ascii_long,'long-ascii')
 check(set(download.iterdir())-before=={download/expected},'MAP-NAME-LENGTH: long ASCII basename was retained')
 boundary=base/('B'*28+'.w3x');boundary.write_bytes(payload+b'boundary')
 run(boundary,'boundary');assert (download/boundary.name).read_bytes()==boundary.read_bytes()
 boundary.write_bytes(payload+b'boundary-other')
 expected='map-'+hashlib.sha256(boundary.read_bytes()).hexdigest()[:22]+'-2.w3x'
 before=set(download.iterdir());run(boundary,'boundary-collision')
 check(set(download.iterdir())-before=={download/expected},'MAP-NAME-SUFFIX: collision exceeded short-name envelope')
 assert (download/expected).read_bytes()==boundary.read_bytes()
 assert (download/boundary.name).read_bytes()==payload+b'boundary'
 assert run(boundary,'boundary-repeat').splitlines()[-1]=='1'

 pack=base/'maps.zip'
 with zipfile.ZipFile(pack,'w',compression=zipfile.ZIP_DEFLATED) as z:
  z.writestr('Pack/Forest.w3m',payload);z.writestr('Pack/Other.w3x',payload)
  z.writestr('Pack/readme.txt','not imported');z.writestr('game.dll',b'ignored');z.writestr('__MACOSX/._Forest.w3m',b'ignored')
 run(pack,'zip');assert (download/'Forest.w3m').read_bytes()==payload
 assert (download/'Other.w3x').read_bytes()==payload
 assert all(path.is_file() for path in download.iterdir())
 assert not (download/'game.dll').exists()
 with zipfile.ZipFile(pack,'w') as z:
  z.writestr('A/First.w3x',payload);z.writestr('B/First.w3x',payload+b'different')
 assert 'cancelled' in run(pack,'cancel-publish',False)
 assert not (download/'First.w3x').exists() and not (download/'First-2.w3x').exists()
 run(pack,'zip-collision')
 assert (download/'First.w3x').read_bytes()==payload
 assert (download/'First-2.w3x').read_bytes()==payload+b'different'
 # MPQ user-data wrapper between the map preamble and classic archive.
 wrapper=b'MPQ\x1b'+struct.pack('<III',16,512,16)+bytes(496)
 wrapped=base/'Wrapped.w3x';wrapped.write_bytes(payload[:512]+wrapper+payload[512:])
 assert run(wrapped,'normalize').splitlines()[-2:] == ['1','0']
 check((download/wrapped.name).read_bytes()==payload,'normalized bytes differ from original')
 assert wrapped.read_bytes()==payload[:512]+wrapper+payload[512:]
 assert run(wrapped,'normalize-repeat').splitlines()[-2:] == ['1','1']
 bare=base/'Bare.w3x';bare.write_bytes(wrapper+payload[512:])
 run(bare,'normalize-bare');assert (download/bare.name).read_bytes()==payload[512:]
 for index,invalid in enumerate((wrapper[:4]+struct.pack('<III',16,513,16)+wrapper[16:],
                                wrapper[:4]+struct.pack('<III',4,512,16)+wrapper[16:],
                                wrapper[:16]+b'keep this data'+wrapper[30:])):
  bad_wrapper=base/f'bad-wrapper-{index}.w3x'
  bad_wrapper.write_bytes(payload[:512]+invalid+payload[512:])
  run(bad_wrapper,f'bad-wrapper-{index}',False)
  assert not (download/bad_wrapper.name).exists()
 ambiguous=base/'Trailing.w3x';ambiguous.write_bytes(wrapped.read_bytes()+b'unknown trailer')
 run(ambiguous,'wrapper-trailer',False)
 with zipfile.ZipFile(pack,'w') as z:
  z.writestr('would-normalize.w3x',wrapped.read_bytes());z.writestr('invalid.w3x',b'bad')
 run(pack,'normalize-atomic',False);assert not (download/'would-normalize.w3x').exists()
 # Use real MPQ hash/block tables and named files to verify the read-only inspection.
 def archive_map(name, members):
  path=base/name
  handle=ctypes.c_void_p()
  assert lib.SFileCreateArchive(bytes(path),0,16,ctypes.byref(handle))
  try:
   member=base/'member.bin'
   for filename,data in members.items():
    member.write_bytes(data)
    assert lib.SFileAddFileEx(handle,bytes(member),filename.encode(),0,0,0)
  finally:
   assert lib.SFileCloseArchive(handle)
  path.write_bytes(payload[:512]+path.read_bytes())
  return path
 classic=archive_map('Classic.w3x',{'war3map.w3i':struct.pack('<I',25),'Scripts\\war3map.j':b'function main takes nothing returns nothing\nendfunction'})
 run(classic,'classic');assert (download/classic.name).read_bytes()==classic.read_bytes()
 newer=archive_map('Modern.w3x',{'war3map.w3i':struct.pack('<I',31),'war3map.j':b'JASS'})
 assert 'newer map information' in run(newer,'newer',False)
 newest=archive_map('Newest.w3x',{'war3map.w3i':struct.pack('<I',39),'war3map.j':b'JASS'})
 assert 'newer map information' in run(newest,'newest',False)
 lua=archive_map('Lua.w3x',{'Scripts\\war3map.lua':b'function main() end'})
 assert 'requires Lua' in run(lua,'lua',False)
 terrain=archive_map('Terrain.w3x',{'war3map.w3e':b'W3E!'+struct.pack('<I',12)})
 assert 'newer terrain' in run(terrain,'terrain',False)
 unknown=archive_map('Unknown.w3x',{'war3map.w3i':struct.pack('<I',0xFFFFFFFF)})
 run(unknown,'unknown');assert (download/unknown.name).read_bytes()==unknown.read_bytes()
 assert all(not (download / path.name).exists() for path in (newer,newest,lua,terrain))
 if sample:
  data=sample.read_bytes()
  assert data[:4]==b'HM3W' and data[512:516]==b'MPQ\x1a'
  run(sample,'real-original',limit=len(data)+len(wrapper))
  safe=all(c in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-' for c in sample.name)
  expected=sample.name if safe and len(sample.name.encode())<=32 else 'map-'+hashlib.sha256(data).hexdigest()[:24]+sample.suffix.lower()
  assert (download/expected).read_bytes()==data
  real=base/'Real-wrapped.w3x';real.write_bytes(data[:512]+wrapper+data[512:])
  run(real,'real-normalized',limit=len(data)+len(wrapper))
  assert (download/real.name).read_bytes()==data
  print('Original and normalized map SHA-256:',hashlib.sha256(data).hexdigest())
 bad=base/'invalid.w3x';bad.write_text('not an MPQ map');run(bad,'invalid',False);assert not (game/'Maps/Download/invalid').exists()
 with zipfile.ZipFile(pack,'w') as z:z.writestr('ok.w3x',payload);z.writestr('bad.w3x',b'bad')
 run(pack,'atomic',False);assert not (download/'ok.w3x').exists()
 with zipfile.ZipFile(pack,'w') as z:z.writestr('../escape.w3x',payload)
 run(pack,'traversal',False)
 with zipfile.ZipFile(pack,'w') as z:z.writestr('readme.txt','no maps')
 run(pack,'empty',False)
 run(one,'limit',False,10);run(one,'../bad',False)
 link=base/'link.w3x';link.symlink_to(one);run(link,'symlink',False)
 print('PASS direct/ZIP maps, filtering, invalid container/path/limits, flat publication, duplicates, classic MPQ normalization, format diagnostics, cancellation and preservation')
