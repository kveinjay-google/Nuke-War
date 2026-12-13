// D3DTOP_DISABLE terminates the stage cascade; user clip planes require the
// full vertex shader. Compare optimized output against both hand-computed
// color vectors and the original full shader on a real Metal device.
#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <array>
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include "uniforms.inc"
#include "ff_screen_vert.h"
#include "ff_screen_frag.h"
#include "ff_Single_vert.h"
#include "ff_Multi_vert.h"
static void check(bool ok,const char* msg) {
  if(!ok){fprintf(stderr,"FAIL %s\n",msg);exit(1);}
}
enum class FixedVariant {Full,Screen,Single,Multi};
static FixedVariant select(const VsUniforms& vu,const FsUniforms& fu,
                           bool screen_vs_=true,bool screen_fs_=true,
                           bool single_vs_=true,bool multi_vs_=true) {
#include "select.inc"
}
static id<MTLDevice> device;
static id<MTLCommandQueue> queue;
using Uint8=uint8_t;
struct SDL_GPUShader {};
struct SDL_GPUShaderCreateInfo {const Uint8* code;size_t code_size;unsigned num_samplers;};
static std::vector<unsigned> counts;
static SDL_GPUShader* SDL_CreateGPUShader(void*,const SDL_GPUShaderCreateInfo* info){
  check(info->code_size==std::strlen(reinterpret_cast<const char*>(info->code)),"MSL code length excludes terminator");
  counts.push_back(info->num_samplers);return reinterpret_cast<SDL_GPUShader*>(uintptr_t(counts.size()));
}
static void checkInitialization(){
  void* dev_=nullptr;SDL_GPUShaderCreateInfo vs{},fs{};
  SDL_GPUShader *screen_vs_=nullptr,*screen_fs_=nullptr,*single_vs_=nullptr,*multi_vs_=nullptr;
#include "init.inc"
  check(counts.size()==4&&screen_vs_&&screen_fs_&&single_vs_&&multi_vs_,"Metal variants created");
  check(counts==std::vector<unsigned>{0,1,0,0},"specialized sampler ABI");
}
static id<MTLFunction> function(NSString* folder,NSString* name) {
  NSError* error=nil;
  NSString* path=[folder stringByAppendingPathComponent:[name stringByAppendingString:@".metal"]];
  NSString* source=[NSString stringWithContentsOfFile:path encoding:NSUTF8StringEncoding error:&error];
  check(source!=nil,"shader source readable");
  MTLCompileOptions* options=[MTLCompileOptions new];options.mathMode=MTLMathModeSafe;
  id<MTLLibrary> lib=[device newLibraryWithSource:source options:options error:&error];
  if(!lib)fprintf(stderr,"%s\n",error.description.UTF8String);
  check(lib!=nil,"Metal shader compilation");return [lib newFunctionWithName:@"main0"];
}
struct Vertex {float x,y,z,w,nx,ny,nz;uint32_t diffuse,specular;float u,v;};
static std::array<id<MTLRenderPipelineState>,4> pipelines;
static std::vector<uint8_t> render(int which,VsUniforms v,FsUniforms f) {
  auto desc=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatRGBA8Unorm width:32 height:32 mipmapped:NO];
  desc.usage=MTLTextureUsageRenderTarget;desc.storageMode=MTLStorageModeShared;
  id<MTLTexture> target=[device newTextureWithDescriptor:desc];
  Vertex verts[3]={{-1,-1,.5,1,0,0,1,0xff4080c0,0x80001020,.5,.5},
                   {3,-1,.5,1,0,0,1,0xff4080c0,0x80001020,.5,.5},
                   {-1,3,.5,1,0,0,1,0xff4080c0,0x80001020,.5,.5}};
  if(v.mode[0]==1)for(auto& a:verts){a.x=(a.x+1)*16-.5f;a.y=(1-a.y)*16-.5f;}
  auto vb=[device newBufferWithBytes:verts length:sizeof verts options:MTLResourceStorageModeShared];
  auto vu=[device newBufferWithBytes:&v length:sizeof v options:MTLResourceStorageModeShared];
  auto fu=[device newBufferWithBytes:&f length:sizeof f options:MTLResourceStorageModeShared];
  auto td=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatRGBA8Unorm width:1 height:1 mipmapped:NO];
  td.storageMode=MTLStorageModeShared;td.usage=MTLTextureUsageShaderRead;
  auto texture=[device newTextureWithDescriptor:td];uint8_t texel[4]={128,192,64,128};
  [texture replaceRegion:MTLRegionMake2D(0,0,1,1) mipmapLevel:0 withBytes:texel bytesPerRow:4];
  auto sd=[MTLSamplerDescriptor new];auto sampler=[device newSamplerStateWithDescriptor:sd];
  auto cb=[queue commandBuffer];auto rp=[MTLRenderPassDescriptor renderPassDescriptor];
  rp.colorAttachments[0].texture=target;rp.colorAttachments[0].loadAction=MTLLoadActionClear;
  rp.colorAttachments[0].storeAction=MTLStoreActionStore;rp.colorAttachments[0].clearColor=MTLClearColorMake(0,0,0,0);
  auto enc=[cb renderCommandEncoderWithDescriptor:rp];[enc setRenderPipelineState:pipelines[which]];
  [enc setVertexBuffer:vu offset:0 atIndex:0];[enc setVertexBuffer:vb offset:0 atIndex:1];
  [enc setFragmentBuffer:fu offset:0 atIndex:0];
  for(int i=0;i<8;++i){[enc setFragmentTexture:texture atIndex:i];[enc setFragmentSamplerState:sampler atIndex:i];}
  [enc drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];[enc endEncoding];
  [cb commit];[cb waitUntilCompleted];check(cb.status==MTLCommandBufferStatusCompleted,"Metal render completed");
  std::vector<uint8_t> bytes(32*32*4);[target getBytes:bytes.data() bytesPerRow:128 fromRegion:MTLRegionMake2D(0,0,32,32) mipmapLevel:0];return bytes;
}
static VsUniforms vertexDefaults(){
  VsUniforms v{};auto identity=[](float* m){m[0]=m[5]=m[10]=m[15]=1;};
  for(auto& m:v.world_view)identity(m);for(auto& m:v.normal)identity(m);for(auto& m:v.tex)identity(m);identity(v.proj);
  v.layout[0]=sizeof(Vertex);v.layout[2]=16;v.layout[3]=28;v.layout2[0]=32;v.layout2[1]=-1;
  std::fill_n(v.tex_offset,8,36);std::fill_n(v.tex_size,8,2);v.viewport[2]=v.viewport[3]=32;v.target[0]=v.target[1]=32;v.point[0]=1;return v;
}
static FsUniforms fragmentDefaults(){
  FsUniforms f{};for(int i=0;i<8;++i){f.color[i][0]=f.alpha[i][0]=1;f.stage[i][2]=-1;}
  f.color[0][0]=f.alpha[0][0]=2;return f;
}
int main(int argc,char** argv){@autoreleasepool{
  check(argc==2,"shader folder argument");device=MTLCreateSystemDefaultDevice();check(device!=nil,"Metal device required");queue=[device newCommandQueue];
  checkInitialization();
  NSString* folder=[NSString stringWithUTF8String:argv[1]];
  NSArray* vn=@[@"ff_vert",@"ff_screen_vert",@"ff_Single_vert",@"ff_Multi_vert"];
  NSArray* fn=@[@"ff_frag",@"ff_screen_frag",@"ff_screen_frag",@"ff_frag"];
  for(int i=0;i<4;++i){auto d=[MTLRenderPipelineDescriptor new];d.vertexFunction=function(folder,vn[i]);d.fragmentFunction=function(folder,fn[i]);d.colorAttachments[0].pixelFormat=MTLPixelFormatRGBA8Unorm;NSError* e=nil;pipelines[i]=[device newRenderPipelineStateWithDescriptor:d error:&e];if(e)fprintf(stderr,"%s\n",e.description.UTF8String);check(pipelines[i]!=nil,"Metal pipeline link");}
  auto v=vertexDefaults();auto f=fragmentDefaults();
  check(select(v,f)==FixedVariant::Single,"one-stage world specialization");
  v.mode4[2]=1;check(select(v,f)==FixedVariant::Full,"clip planes retain full shader");
  v.mode[0]=1;check(select(v,f)==FixedVariant::Screen,"pretransformed ignores user clip planes");
  v.mode4[2]=0;v.mode[0]=0;f.color[1][0]=4;check(select(v,f)==FixedVariant::Multi,"multi-stage preserves cascade");
  check(select(v,f,false,false,false,false)==FixedVariant::Full,"missing variants fall back");
  f=fragmentDefaults();auto base=render(0,v,f);size_t center=(16*32+16)*4;
  check(base[center]==64&&base[center+1]==128&&base[center+2]==192&&base[center+3]==255,"independent D3DCOLOR diffuse vector");
  unsigned cases=0;
  for(int kind=1;kind<4;++kind)for(int test=0;test<14;++test){
    v=vertexDefaults();f=fragmentDefaults();v.mode[0]=kind==1?1:0;
    if(test==1){f.color[0][1]=2;f.alpha[0][1]=2;f.stage[0][1]=1;}
    if(test==2){f.color[0][0]=4;f.color[0][1]=0;f.color[0][2]=2;f.stage[0][1]=1;}
    if(test==3){f.mode[0]=5;f.mode[1]=255;}
    if(test==4){f.mode[2]=1;f.fog_color[0]=.75;}
    if(test==5){f.mode2[1]=1;}
    if(test==6){f.mode2[0]=1;}
    if(test==7){v.mode[1]=1;v.mat_emissive[0]=.25;v.mat_diffuse[3]=1;}
    if(test==8){v.mode[1]=1;v.mode4[3]=1;v.lights[0].atten[3]=3;v.lights[0].direction[2]=1;v.lights[0].diffuse[1]=1;std::fill_n(v.mat_diffuse,4,1);}
    if(test==9){v.mode5[0]=1;v.mode3[1]=3;v.fog[1]=1;f.mode[2]=1;f.fog_color[2]=1;}
    if(test==10){v.mode5[0]=1;v.mode3[2]=3;f.mode[2]=2;f.mode[3]=3;f.fog[1]=1;f.fog_color[1]=1;}
    if(test==11){v.ttf[0]=2;v.tex[0][12]=.25;f.stage[0][1]=1;f.color[0][1]=2;}
    if(test==12){v.mode[0]=kind==1?1:2;v.mode4[1]=1;v.layout2[2]=1;}
    if(test==13){f.color[0][0]=1;}
    if(kind==3&&test!=13){f.color[1][0]=4;f.color[1][1]=1;f.color[1][2]=2;f.stage[1][1]=1;}
    auto full=render(0,v,f), specialized=render(kind,v,f);
    int delta=0;for(size_t i=0;i<full.size();++i)delta=std::max(delta,std::abs(int(full[i])-int(specialized[i])));
    if(delta>1)fprintf(stderr,"variant=%d case=%d max-delta=%d\n",kind,test,delta);
    check(delta<=1,"specialized pixels preserve full shader output");++cases;
  }
  printf("PASS Metal variants: %u GPU pixel comparisons, independent color vector, selection/fallback guards\n",cases);
}}
