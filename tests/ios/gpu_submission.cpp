// SDL's contract: dynamic state applies to subsequent draws in this render
// pass; switching pipelines does not reset viewport/scissor/stencil reference.
// Independent recording backend checks the state at EVERY draw, not just totals.
#include <SDL3/SDL.h>
#include "runtime/gfx/workload_sdl.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>

void check(bool ok, const char* label) {
  if (!ok) { std::fprintf(stderr,"FAIL %s\n",label); std::exit(1); }
}
template<class T> T* token(uintptr_t i) { return reinterpret_cast<T*>(i); }
struct Draw {
  SDL_GPUViewport viewport{}; SDL_Rect scissor{}; Uint8 stencil=0;
  uintptr_t pipeline=0; bool indexed=false;
  Uint32 count=0, first=0; Sint32 base=0;
};
Draw current;
std::vector<Draw> draws;
unsigned viewportCalls=0,scissorCalls=0,stencilCalls=0,passes=0,acquires=0,submits=0;
unsigned textureUploads=0,bufferUploads=0,clears=0,uniforms=0,samplers=0;
std::vector<uint8_t> transfer;

SDL_GPUCommandBuffer* SDL_AcquireGPUCommandBuffer(SDL_GPUDevice*) { ++acquires; return token<SDL_GPUCommandBuffer>(1); }
SDL_GPURenderPass* SDL_BeginGPURenderPass(SDL_GPUCommandBuffer*,const SDL_GPUColorTargetInfo* color,Uint32 n,const SDL_GPUDepthStencilTargetInfo*) {
  ++passes; check(n==1&&color[0].texture==token<SDL_GPUTexture>(9),"render target preserved");
  if(color[0].load_op==SDL_GPU_LOADOP_CLEAR)++clears;
  // New encoders have their own default state. Poison it to detect stale caches.
  current={}; current.viewport={-99,-99,-99,-99,-99,-99};current.scissor={-99,-99,-99,-99};current.stencil=255;
  return token<SDL_GPURenderPass>(passes);
}
void SDL_EndGPURenderPass(SDL_GPURenderPass*) {}
void SDL_BindGPUGraphicsPipeline(SDL_GPURenderPass*,SDL_GPUGraphicsPipeline* p) { current.pipeline=reinterpret_cast<uintptr_t>(p); }
void SDL_SetGPUViewport(SDL_GPURenderPass*,const SDL_GPUViewport* p) {current.viewport=*p;++viewportCalls;}
void SDL_SetGPUScissor(SDL_GPURenderPass*,const SDL_Rect* p) {current.scissor=*p;++scissorCalls;}
void SDL_SetGPUStencilReference(SDL_GPURenderPass*,Uint8 p) {current.stencil=p;++stencilCalls;}
void SDL_SetGPUBlendConstants(SDL_GPURenderPass*,SDL_FColor) {}
void SDL_BindGPUVertexStorageBuffers(SDL_GPURenderPass*,Uint32,SDL_GPUBuffer* const*,Uint32) {}
void SDL_BindGPUIndexBuffer(SDL_GPURenderPass*,const SDL_GPUBufferBinding*,SDL_GPUIndexElementSize) {}
void SDL_PushGPUVertexUniformData(SDL_GPUCommandBuffer*,Uint32,const void*,Uint32) {++uniforms;}
void SDL_PushGPUFragmentUniformData(SDL_GPUCommandBuffer*,Uint32,const void*,Uint32) {++uniforms;}
void SDL_BindGPUVertexSamplers(SDL_GPURenderPass*,Uint32,const SDL_GPUTextureSamplerBinding*,Uint32) {++samplers;}
void SDL_BindGPUFragmentSamplers(SDL_GPURenderPass*,Uint32,const SDL_GPUTextureSamplerBinding*,Uint32) {++samplers;}
void SDL_DrawGPUPrimitives(SDL_GPURenderPass*,Uint32 n,Uint32 instances,Uint32 first,Uint32 instance) {
  check(instances==1&&instance==0,"draw instance arguments retained");
  current.indexed=false;current.count=n;current.first=first;current.base=0;draws.push_back(current);
}
void SDL_DrawGPUIndexedPrimitives(SDL_GPURenderPass*,Uint32 n,Uint32 instances,Uint32 first,Sint32 base,Uint32 instance) {
  check(instances==1&&instance==0,"indexed instance arguments retained");
  current.indexed=true;current.count=n;current.first=first;current.base=base;draws.push_back(current);
}
SDL_GPUTransferBuffer* SDL_CreateGPUTransferBuffer(SDL_GPUDevice*,const SDL_GPUTransferBufferCreateInfo* p) {
  check(p->size<=8u*1024*1024,"bounded fixture transfer allocation");transfer.resize(p->size);return token<SDL_GPUTransferBuffer>(1);
}
void SDL_ReleaseGPUTransferBuffer(SDL_GPUDevice*,SDL_GPUTransferBuffer*) {}
void* SDL_MapGPUTransferBuffer(SDL_GPUDevice*,SDL_GPUTransferBuffer*,bool) {return transfer.data();}
void SDL_UnmapGPUTransferBuffer(SDL_GPUDevice*,SDL_GPUTransferBuffer*) {}
SDL_GPUCopyPass* SDL_BeginGPUCopyPass(SDL_GPUCommandBuffer*) {return token<SDL_GPUCopyPass>(1);}
void SDL_EndGPUCopyPass(SDL_GPUCopyPass*) {}
void SDL_UploadToGPUTexture(SDL_GPUCopyPass*,const SDL_GPUTextureTransferInfo* from,const SDL_GPUTextureRegion* to,bool cycle) {
  ++textureUploads;check(from->offset==0&&to->w==1&&to->h==1&&cycle,"texture upload arguments retained");
  check(transfer[0]==0x31&&transfer[3]==0x34,"texture upload bytes retained");
}
void SDL_UploadToGPUBuffer(SDL_GPUCopyPass*,const SDL_GPUTransferBufferLocation* from,const SDL_GPUBufferRegion* to,bool cycle) {
  ++bufferUploads;check(cycle&&to->size==4,"buffer upload arguments retained");
  check((from->offset==16&&transfer[16]==0x41&&transfer[19]==0x44)||
        (from->offset==20&&transfer[20]==0x51&&transfer[23]==0x54),"vertex and index upload bytes retained");
}
const char* SDL_GetError() {return "fixture failure";}
[[noreturn]] void FatalF(const char*,...) {std::abort();}

struct PipelineKey {uintptr_t id=1;};
struct ShaderKey {uintptr_t id=2;};
struct VsUniforms {float values[4]{}; float mode[4]{}; float mode4[4]{};};
struct FsUniforms {float values[4]{}; float color[3][4]{};};
enum class FixedVariant { Full, Screen, Single, Multi };
class GPU : public recomp::gfx::WorkloadApi {
 public:
  GPU() : WorkloadApi(true) {}
  SDL_GPUShader *screen_vs_=nullptr, *screen_fs_=nullptr, *single_vs_=nullptr, *multi_vs_=nullptr;
  SDL_GPUDevice* dev_=token<SDL_GPUDevice>(1);
  SDL_GPUTexture* dummy_=token<SDL_GPUTexture>(8);
  SDL_GPUTexture* pass_color_=token<SDL_GPUTexture>(9);
  SDL_GPUTexture* pass_depth_=nullptr;
  SDL_GPUTexture* pass_colors_[4]={pass_color_};int pass_levels_[4]={};int pass_targets_=1;
  bool pass_clear_color_=false,pass_clear_depth_=false,pass_clear_stencil_=false;
  SDL_FColor clear_color_{};float clear_depth_=1;Uint8 clear_stencil_=0;
  SDL_GPUTransferBuffer* upload_tb_=nullptr;uint32_t upload_tb_cap_=0;
  SDL_GPUBuffer* vbuf_=nullptr;SDL_GPUBuffer* ibuf_=nullptr;uint32_t vbuf_cap_=0,ibuf_cap_=0;
  std::vector<uint8_t> verts_,upload_bytes_,ubytes_;
  std::vector<uint32_t> indices_;
  std::vector<VsUniforms> vs_list_;
  std::vector<FsUniforms> fs_list_;
  size_t blit_used_=0;
  void EnsureBuffer(SDL_GPUBuffer*& b,uint32_t& cap,size_t n,SDL_GPUBufferUsageFlags) {b=token<SDL_GPUBuffer>(1);cap=uint32_t(n);}
  SDL_GPUGraphicsPipeline* Pipeline(const PipelineKey& k, FixedVariant, const VsUniforms&, const FsUniforms&) {return token<SDL_GPUGraphicsPipeline>(k.id);}
  SDL_GPUGraphicsPipeline* ShaderPipeline(const ShaderKey& k) {return token<SDL_GPUGraphicsPipeline>(k.id);}
  void Submit(SDL_GPUCommandBuffer*) {++submits;}
#include "flush_under_test.inc"
  std::vector<Cmd> cmds_;
  std::vector<ShaderCmd> shader_cmds_;
  std::vector<Upload> uploads_;
  void queue(Cmd c) {
    if(vs_list_.empty())vs_list_.resize(1);
    if(fs_list_.empty())fs_list_.resize(1);
    if(c.shader>=0){ShaderCmd s{};s.nvs=1;s.nps=1;s.key.id=uintptr_t(100+c.shader);
      for(int i=0;i<6;++i){s.uoff[i]=uint32_t(i*16);s.ulen[i]=16;}
      ubytes_.resize(96);c.shader=int(shader_cmds_.size());shader_cmds_.push_back(s);
    }
    cmds_.push_back(c);
  }
};
GPU::Cmd standard() {
  GPU::Cmd c{};c.viewport={2,3,640,480,.1f,.9f};c.scissor={4,5,620,460};
  c.stencil_ref=7;c.count=6;c.first=12;return c;
}
void state(const Draw& d,SDL_GPUViewport v,SDL_Rect s,Uint8 ref) {
  check(d.viewport.x==v.x,"viewport x at draw");check(d.viewport.y==v.y,"viewport y at draw");
  check(d.viewport.w==v.w,"viewport width at draw");check(d.viewport.h==v.h,"viewport height at draw");
  check(d.viewport.min_depth==v.min_depth,"viewport min depth at draw");check(d.viewport.max_depth==v.max_depth,"viewport max depth at draw");
  check(d.scissor.x==s.x,"scissor x at draw");check(d.scissor.y==s.y,"scissor y at draw");
  check(d.scissor.w==s.w,"scissor width at draw");check(d.scissor.h==s.h,"scissor height at draw");
  check(d.stencil==ref,"stencil reference at draw");
}
int main(int argc,char** argv) {
  const bool observe=argc==2&&std::strcmp(argv[1],"--observe-only")==0;
  auto efficient=[&](bool ok,const char* label){if(!observe)check(ok,label);};
  GPU gpu;
  gpu.Flush();check(acquires==0&&submits==0,"empty flush does not submit");
  // Each dynamic field changes alone. Every draw must see the input values.
  std::vector<GPU::Cmd> sequence{standard()};
  auto add=[&](auto change){auto c=sequence.back();change(c);sequence.push_back(c);};
  add([](auto& c){c.viewport.x=0;});add([](auto& c){c.viewport.y=0;});
  add([](auto& c){c.viewport.w=800;});add([](auto& c){c.viewport.h=600;});
  add([](auto& c){c.viewport.min_depth=0;});add([](auto& c){c.viewport.max_depth=1;});
  add([](auto& c){c.scissor.x=0;});add([](auto& c){c.scissor.y=0;});
  add([](auto& c){c.scissor.w=800;});add([](auto& c){c.scissor.h=600;});
  add([](auto& c){c.stencil_ref=0;});sequence.push_back(standard());
  for(const auto& c:sequence)gpu.queue(c);
  gpu.Flush();check(draws.size()==13,"every changed-state draw retained");
  for(size_t i=0;i<sequence.size();++i)state(draws[i],sequence[i].viewport,sequence[i].scissor,sequence[i].stencil_ref);
  efficient(viewportCalls==8,"viewport changes only");efficient(scissorCalls==6,"scissor changes only");
  efficient(stencilCalls==3,"stencil changes only");

  // Alternating pipeline kinds must preserve state/draw order without rebinding.
  draws.clear();viewportCalls=scissorCalls=stencilCalls=0;
  for(unsigned i=0;i<512;++i){auto c=standard();c.key.id=1+i%2;c.shader=i%3==0?3:-1;
    c.indexed=i%2;c.first=i*3;c.count=3;c.base=-2;gpu.queue(c);}
  gpu.Flush();check(draws.size()==512,"all indexed and nonindexed draws retained");
  for(unsigned i=0;i<draws.size();++i){const auto& d=draws[i];
    state(d,{2,3,640,480,.1f,.9f},{4,5,620,460},7);
    check(d.first==i*3&&d.count==3&&d.indexed==bool(i%2)&&d.base==(i%2?-2:0),"draw ordering and arguments retained");
    check(d.pipeline==(i%3==0?103u:1+i%2),"fixed and translated pipelines retained");
  }
  efficient(viewportCalls==1&&scissorCalls==1&&stencilCalls==1,"repeated states submitted once per pass");
  check(uniforms>0&&samplers>0,"uniform and sampler paths retained");
  std::printf("OBSERVED synthetic batch: draws=%zu viewport=%u scissor=%u stencil=%u total=%u (not FPS)\n",
              draws.size(),viewportCalls,scissorCalls,stencilCalls,viewportCalls+scissorCalls+stencilCalls);

  // Same object, another pass: first draw must reset even zero stencil values.
  auto zero=standard();zero.stencil_ref=0;gpu.queue(zero);gpu.Flush();
  efficient(viewportCalls==2&&scissorCalls==2&&stencilCalls==2,"new pass binds every dynamic state");
  state(draws.back(),{2,3,640,480,.1f,.9f},{4,5,620,460},0);
  GPU another;another.queue(zero);another.Flush();
  efficient(viewportCalls==3&&scissorCalls==3&&stencilCalls==3,"new device binds every dynamic state");
  state(draws.back(),{2,3,640,480,.1f,.9f},{4,5,620,460},0);

  // Clear-only and upload-only passes must not acquire/destroy cached states.
  unsigned before=passes,updates=viewportCalls;
  gpu.pass_clear_color_=true;gpu.Flush();check(clears==1&&passes==before+1&&viewportCalls==updates,"clear-only pass unchanged");
  gpu.upload_bytes_={0x31,0x32,0x33,0x34};gpu.verts_={0x41,0x42,0x43,0x44};gpu.indices_={0x54535251};
  gpu.uploads_.push_back({token<SDL_GPUTexture>(9),0,0,0,0,1,1,0,1,1,true});
  gpu.Flush();check(textureUploads==1&&bufferUploads==2&&passes==before+1,"upload-only copy preserved");
  gpu.queue(zero);gpu.Flush();state(draws.back(),{2,3,640,480,.1f,.9f},{4,5,620,460},0);
  check(viewportCalls==updates+1&&scissorCalls==updates+1&&stencilCalls==updates+1,"bind after clear and upload boundaries");
  unsigned submitted=submits;gpu.Flush();check(submitted==submits,"finished flush clears command queues");
  std::puts(observe?"PASS production Flush semantic observation only (efficiency gate disabled explicitly)":
            "PASS complete production Flush dynamic state, pipeline ordering, uploads, clears and pass lifetime");
}
