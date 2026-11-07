#!/usr/bin/env python3
"""Execute real GPU texture allocation/update methods against a recording SDL sink.

No GPU/device: proves capability selection and queued bytes, not rendering.
"""
from pathlib import Path
import os,subprocess,sys
TREE=Path(__file__).resolve().parents[1]
ROOT=Path(os.environ.get('REFROZEN_ROOT',TREE))
X86=Path(os.environ.get('REFROZEN_X86RECOMP',ROOT/'tools/x86recomp'))
source=(X86/'src/runtime/gfx/gpu_device.cpp').read_text()
def section(a,b):return source[source.index(a):source.index(b,source.index(a))]
fixture=r'''
#include <SDL3/SDL.h>
#include "runtime/gfx/device.h"
#include "runtime/gfx/bc_decode.h"
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <mutex>
#include <vector>
using namespace recomp::gfx;
static bool supported=false;
static SDL_GPUTextureCreateInfo allocation{};
extern "C" bool SDL_GPUTextureSupportsFormat(SDL_GPUDevice*,SDL_GPUTextureFormat f,SDL_GPUTextureType,SDL_GPUTextureUsageFlags){return supported||f==SDL_GPU_TEXTUREFORMAT_B8G8R8A8_UNORM;}
extern "C" SDL_GPUTexture* SDL_CreateGPUTexture(SDL_GPUDevice*,const SDL_GPUTextureCreateInfo* info){allocation=*info;return reinterpret_cast<SDL_GPUTexture*>(1);}
extern "C" const char* SDL_GetError(){return "recording sink";}
static void WarnF(const char*,...){}
namespace recomp::gfx { void (*g_work_begin)(Work)=nullptr;void (*g_work_end)()=nullptr; }
class Driver {
public:
'''+section('  struct Tex {','  struct Depth {')+r'''
 std::recursive_mutex mu_;
 SDL_GPUDevice* dev_=nullptr;
 std::map<TextureId,Tex> textures_;
 TextureId next_id_=1;
 std::vector<unsigned char> uploaded;
 bool compressed=false;int upload_layer=-1,upload_level=-1;
 bool Pending(SDL_GPUTexture*){return false;}
 void Flush(){}
 void QueueUpload(SDL_GPUTexture*,int level,int,int,int,int,const void* p,uint32_t pitch,uint32_t rows,uint32_t row,bool=false,bool bc=false,int layer=0){
  compressed=bc;upload_layer=layer;upload_level=level;uploaded.clear();
  for(unsigned i=0;i<rows;i++)uploaded.insert(uploaded.end(),(const unsigned char*)p+i*pitch,(const unsigned char*)p+i*pitch+row);
 }
'''+section('  static Rect Intersect(', '  Rect ViewportRect()')+section('  static void ConvertToArgb(', '  // ---- DirectDraw blits')+section('  SDL_GPUTextureFormat GpuFormat(', '  static int LevelSize')+section('  TextureId CreateTexture(', '  void DestroyTexture(')+section('  void Update(TextureId', '  void UpdateCubeTexture(').replace(' override','')+r'''
};
static void check(bool ok,const char* name){if(!ok){fprintf(stderr,"FAIL %s\n",name);exit(1);}}
int main(){
 Driver d;unsigned char red[16]={0,0xf8,0,0,0,0,0,0};
 auto id=d.CreateTexture(4,4,1,Format::DXT1,false);
 check(allocation.format==SDL_GPU_TEXTUREFORMAT_B8G8R8A8_UNORM,"BC unsupported allocation fallback");
 d.Update(id,0,0,{0,0,4,4},red,8);
 check(!d.compressed&&d.uploaded.size()==64&&d.uploaded[2]==255&&d.uploaded[3]==255,"BC decoded upload bytes");
 supported=true;id=d.CreateTexture(4,4,1,Format::DXT1,false);
 check(allocation.format==SDL_GPU_TEXTUREFORMAT_BC1_RGBA_UNORM,"BC supported allocation unchanged");
 d.Update(id,0,0,{0,0,4,4},red,8);
 check(d.compressed&&d.uploaded.size()==8&&d.uploaded[1]==0xf8,"BC native upload unchanged");
 supported=false;id=d.CreateTexture(4,4,1,Format::DXT1,true);
 check(allocation.format==SDL_GPU_TEXTUREFORMAT_BC1_RGBA_UNORM,"BC invalid compressed target not converted");
 supported=false;id=d.CreateCubeTexture(4,2,Format::DXT5);
 check(allocation.type==SDL_GPU_TEXTURETYPE_CUBE&&allocation.format==SDL_GPU_TEXTUREFORMAT_B8G8R8A8_UNORM,"BC cube allocation fallback");
 unsigned char blue[16]={255,255,0,0,0,0,0,0,0x1f,0,0,0,0,0,0,0};
 d.Update(id,5,1,{0,0,2,2},blue,16);
 check(!d.compressed&&d.uploaded.size()==16&&d.uploaded[0]==255&&d.uploaded[3]==255&&d.upload_layer==5&&d.upload_level==1,"BC cube mip upload");
 for(auto fmt:{Format::DXT2,Format::DXT3,Format::DXT4,Format::DXT5}){
  id=d.CreateTexture(4,4,1,fmt,false);d.Update(id,0,0,{0,0,4,4},blue,16);
  check(!d.compressed&&d.uploaded.size()==64,"BC all DXT formats fall back");
 }
 puts("PASS actual GPU allocation/update BC fallback and native path");
}
'''
fixture=fixture.replace(' override','')
out=ROOT/'build/bc-upload-tests';out.mkdir(parents=True,exist_ok=True)
path=out/'upload.cpp';path.write_text(fixture)
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-flto','-Wall','-Wextra','-Werror','-I'+str(X86/'src'),'-I'+str(ROOT/'tools/ios-media/.sources/SDL3-3.4.18/include'),str(path),str(X86/'src/runtime/gfx/format.cpp'),'-o',str(out/'upload')],check=True,timeout=45)
subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(out/'upload')],check=True,timeout=15)
