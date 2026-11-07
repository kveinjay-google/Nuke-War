#define SDL_MAIN_USE_CALLBACKS 1
#include <SDL3/SDL.h>
#include <SDL3/SDL_main.h>
#import <UIKit/UIKit.h>
#include <mach/mach.h>
#include <sys/mman.h>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <stdexcept>
#include <execinfo.h>
#include "GuestReservation.h"
#include "FaultProbe.h"
#include "runtime/guest_memory.h"
#include "runtime/platform.h"

extern "C" int rf_probe_getcontext_errno();
namespace {
SDL_Window* window;
SDL_GPUDevice* gpu;
SDL_GPUTexture* texture;
SDL_AudioStream* audio;
UILabel* label;
NSMutableDictionary* report;
NSString* reportPath;
Uint64 frames, touches;
bool foreground = true;
bool stackReturned = false;
uintptr_t stackLower, stackUpper;
void ThrowAcrossStack() { throw std::runtime_error("outer unwind probe"); }
float phase;

void Save() {
  report[@"frames"] = @(frames);
  report[@"touches"] = @(touches);
  NSError* error = nil;
  NSData* data = [NSJSONSerialization dataWithJSONObject:report options:NSJSONWritingPrettyPrinted error:&error];
  if (!data || ![data writeToFile:reportPath options:NSDataWritingAtomic error:&error])
    SDL_Log("report write failed: %s", error.description.UTF8String);
}
uint64_t Footprint() {
  task_vm_info_data_t info{};
  mach_msg_type_number_t count = TASK_VM_INFO_COUNT;
  if (task_info(mach_task_self(), TASK_VM_INFO, reinterpret_cast<task_info_t>(&info), &count) != KERN_SUCCESS) return 0;
  return info.phys_footprint;
}
void OnStack() {
  volatile int marker = 1;
  report[@"stackLocal"] = [NSString stringWithFormat:@"%p", &marker];
  report[@"stackIsMainThread"] = @([NSThread isMainThread]);
  report[@"stackWithinReservation"] = @(uintptr_t(&marker) >= stackLower && uintptr_t(&marker) < stackUpper);
  void* trace[32];
  report[@"stackBacktraceFrames"] = @(backtrace(trace, 32));
  try { throw std::runtime_error("callback exception probe"); }
  catch (const std::runtime_error&) { stackReturned = true; }
  const auto fault = rf_probe_fault_redirect();
  report[@"faultHandlerInstalled"] = @(fault.installed);
  report[@"faultRedirectCaught"] = @(fault.caught);
  report[@"faultWriteDecoded"] = @(fault.writeKnown && fault.wasWrite);
  report[@"faultAddressMatched"] = @(fault.addressMatched && fault.pcPresent);
  report[@"faultOnSignalStack"] = @(fault.handlerOnAltStack);
  report[@"faultHandlersRestored"] = @(fault.restored);
}
void MemoryProbe() {
  report[@"footprintBefore"] = @(Footprint());
  rfios::GuestReservation m;
  bool reserved = m.reserve();
  report[@"rawReserve4GiB"] = @(reserved);
  report[@"hostPageBytes"] = @(m.page_size());
  report[@"footprintReserved"] = @(Footprint());
  if (reserved) {
    const size_t n = m.page_size();
    bool ok = m.commit(0x10000, n);
    if (ok) {
      m.at(0x10000)[0] = 0x5a;
      ok = m.at(0x10000)[0] == 0x5a;
      ok = m.protect_readonly(0x10000, n) && ok;
      ok = m.decommit(0x10000, n) && ok;
      bool committed = m.commit(0x10000, n);
      ok = committed && ok;
      if (committed) ok = m.at(0x10000)[0] == 0 && ok;
    }
    report[@"rawCommitProtectZero"] = @(ok);
    report[@"footprintTouched"] = @(Footprint());
    report[@"rawRelease"] = @(m.release());
  }
  // Exercise the exact pinned runtime too: sibling guest pages share one
  // 16 KiB host page. Protection is guest metadata, not host mprotect.
  recomp::GuestMemory g;
  bool guest = g.Reserve();
  report[@"upstreamReserve4GiB"] = @(guest);
  if (guest) {
    bool ok = g.Commit(0x10000, 4096, recomp::Prot::RW) && g.Commit(0x11000, 4096, recomp::Prot::RW);
    if (ok) {
      g.write<uint32_t>(0x11000, 0xabcdef01);
      ok = g.Protect(0x10000, 4096, recomp::Prot::R);
      g.Decommit(0x10000, 4096);
      ok = !g.IsCommitted(0x10000) && g.read<uint32_t>(0x11000) == 0xabcdef01 && ok;
      bool recommitted = g.Commit(0x10000, 4096, recomp::Prot::RW);
      ok = recommitted && ok;
      if (recommitted) ok = g.read<uint32_t>(0x10000) == 0 && ok;
    }
    report[@"upstream4KiBSiblings"] = @(ok);
    report[@"upstreamRelease"] = @(munmap(g.base(), recomp::GuestMemory::kSize) == 0);
  }
  Save();
  constexpr size_t bytes = 256u << 20; // same virtual stack size as runtime
  void* stack = mmap(nullptr, bytes, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0);
  report[@"stackReserved"] = @(stack != MAP_FAILED);
  report[@"stackStage"] = @"before RunOnStack";
  Save();
  if (stack != MAP_FAILED) {
    stackLower = uintptr_t(stack); stackUpper = stackLower + bytes;
    recomp::platform::RunOnStack(stack, bytes, OnStack);
    bool caught = false;
    try { recomp::platform::RunOnStack(stack, bytes, ThrowAcrossStack); }
    catch (const std::runtime_error&) { caught = true; }
    report[@"stackOuterUnwind"] = @(caught);
    report[@"stackReturned"] = @(stackReturned);
    report[@"stackRelease"] = @(munmap(stack, bytes) == 0);
  }
  report[@"stackStage"] = @"returned";
  report[@"footprintAfter"] = @(Footprint());
  Save();
}
bool UploadTexture() {
  SDL_GPUTextureCreateInfo ti{};
  ti.type = SDL_GPU_TEXTURETYPE_2D;
  ti.format = SDL_GPU_TEXTUREFORMAT_R8G8B8A8_UNORM;
  ti.usage = SDL_GPU_TEXTUREUSAGE_SAMPLER;
  ti.width = ti.height = 64;
  ti.layer_count_or_depth = ti.num_levels = 1;
  texture = SDL_CreateGPUTexture(gpu, &ti);
  if (!texture) return false;
  SDL_GPUTransferBufferCreateInfo bi{};
  bi.usage = SDL_GPU_TRANSFERBUFFERUSAGE_UPLOAD;
  bi.size = 64 * 64 * 4;
  auto* transfer = SDL_CreateGPUTransferBuffer(gpu, &bi);
  if (!transfer) return false;
  auto* pixels = static_cast<Uint8*>(SDL_MapGPUTransferBuffer(gpu, transfer, false));
  if (!pixels) { SDL_ReleaseGPUTransferBuffer(gpu, transfer); return false; }
  for (int y = 0; y < 64; ++y) for (int x = 0; x < 64; ++x) {
    int i = (y * 64 + x) * 4;
    bool check = ((x / 8) ^ (y / 8)) & 1;
    pixels[i] = check ? 90 : 150; pixels[i+1] = check ? 170 : 190;
    pixels[i+2] = check ? 200 : 230; pixels[i+3] = 255;
  }
  SDL_UnmapGPUTransferBuffer(gpu, transfer);
  auto* cmd = SDL_AcquireGPUCommandBuffer(gpu);
  if (!cmd) { SDL_ReleaseGPUTransferBuffer(gpu, transfer); return false; }
  auto* copy = SDL_BeginGPUCopyPass(cmd);
  SDL_GPUTextureTransferInfo src{}; src.transfer_buffer = transfer;
  SDL_GPUTextureRegion dst{}; dst.texture = texture; dst.w = dst.h = 64; dst.d = 1;
  SDL_UploadToGPUTexture(copy, &src, &dst, false);
  SDL_EndGPUCopyPass(copy);
  bool ok = SDL_SubmitGPUCommandBuffer(cmd);
  SDL_ReleaseGPUTransferBuffer(gpu, transfer);
  return ok;
}
// S3TC/BC known vector: RGB565 endpoint 0=f800, endpoint 1=07e0,
// every color selector=0. BC2/BC3 alpha selectors choose opaque alpha.
// Check the actual sampled pixels through Metal, not just format queries.
bool CompressedPixels(SDL_GPUTextureFormat format) {
  SDL_GPUTextureCreateInfo ti{};
  ti.type = SDL_GPU_TEXTURETYPE_2D; ti.format = format;
  ti.usage = SDL_GPU_TEXTUREUSAGE_SAMPLER;
  ti.width = ti.height = 4; ti.layer_count_or_depth = ti.num_levels = 1;
  auto* compressed = SDL_CreateGPUTexture(gpu, &ti);
  ti.format = SDL_GPU_TEXTUREFORMAT_R8G8B8A8_UNORM;
  ti.usage = SDL_GPU_TEXTUREUSAGE_SAMPLER | SDL_GPU_TEXTUREUSAGE_COLOR_TARGET;
  auto* output = SDL_CreateGPUTexture(gpu, &ti);
  SDL_GPUTransferBufferCreateInfo bi{};
  bi.usage = SDL_GPU_TRANSFERBUFFERUSAGE_UPLOAD; bi.size = 16;
  auto* upload = SDL_CreateGPUTransferBuffer(gpu, &bi);
  bi.usage = SDL_GPU_TRANSFERBUFFERUSAGE_DOWNLOAD; bi.size = 64;
  auto* download = SDL_CreateGPUTransferBuffer(gpu, &bi);
  bool ok = false;
  if (compressed && output && upload && download) {
    auto* bytes = static_cast<Uint8*>(SDL_MapGPUTransferBuffer(gpu, upload, false));
    if (bytes) {
      std::memset(bytes, 0, 16);
      int colorOffset = format == SDL_GPU_TEXTUREFORMAT_BC1_RGBA_UNORM ? 0 : 8;
      if (format == SDL_GPU_TEXTUREFORMAT_BC2_RGBA_UNORM) std::memset(bytes, 255, 8);
      if (format == SDL_GPU_TEXTUREFORMAT_BC3_RGBA_UNORM) bytes[0] = 255;
      bytes[colorOffset] = 0x00; bytes[colorOffset+1] = 0xf8;
      bytes[colorOffset+2] = 0xe0; bytes[colorOffset+3] = 0x07;
      SDL_UnmapGPUTransferBuffer(gpu, upload);
      auto* cmd = SDL_AcquireGPUCommandBuffer(gpu);
      if (cmd) {
        auto* copy = SDL_BeginGPUCopyPass(cmd);
        SDL_GPUTextureTransferInfo input{}; input.transfer_buffer = upload;
        SDL_GPUTextureRegion region{}; region.texture = compressed; region.w = region.h = 4; region.d = 1;
        SDL_UploadToGPUTexture(copy, &input, &region, false);
        SDL_EndGPUCopyPass(copy);
        SDL_GPUBlitInfo blit{};
        blit.source.texture = compressed; blit.source.w = blit.source.h = 4;
        blit.destination.texture = output; blit.destination.w = blit.destination.h = 4;
        blit.load_op = SDL_GPU_LOADOP_CLEAR; blit.filter = SDL_GPU_FILTER_NEAREST;
        SDL_BlitGPUTexture(cmd, &blit);
        copy = SDL_BeginGPUCopyPass(cmd);
        region.texture = output;
        SDL_GPUTextureTransferInfo result{}; result.transfer_buffer = download;
        SDL_DownloadFromGPUTexture(copy, &region, &result);
        SDL_EndGPUCopyPass(copy);
        auto* fence = SDL_SubmitGPUCommandBufferAndAcquireFence(cmd);
        if (fence) {
          if (SDL_WaitForGPUFences(gpu, true, &fence, 1)) {
            auto* pixels = static_cast<Uint8*>(SDL_MapGPUTransferBuffer(gpu, download, false));
            if (pixels) {
              ok = true;
              for (int i = 0; i < 16; ++i)
                ok = ok && pixels[4*i] == 255 && pixels[4*i+1] == 0 && pixels[4*i+2] == 0 && pixels[4*i+3] == 255;
              SDL_UnmapGPUTransferBuffer(gpu, download);
            }
          }
          SDL_ReleaseGPUFence(gpu, fence);
        }
      }
    }
  }
  if (upload) SDL_ReleaseGPUTransferBuffer(gpu, upload);
  if (download) SDL_ReleaseGPUTransferBuffer(gpu, download);
  if (compressed) SDL_ReleaseGPUTexture(gpu, compressed);
  if (output) SDL_ReleaseGPUTexture(gpu, output);
  return ok;
}
}
SDL_AppResult SDL_AppInit(void**, int, char**) {
  @autoreleasepool {
    report = [NSMutableDictionary dictionary];
    NSString* documents = NSSearchPathForDirectoriesInDomains(NSDocumentDirectory, NSUserDomainMask, YES).firstObject;
    reportPath = [documents stringByAppendingPathComponent:@"probe-report.json"];
    freopen([[documents stringByAppendingPathComponent:@"probe-stderr.log"] fileSystemRepresentation], "w", stderr);
    report[@"system"] = UIDevice.currentDevice.systemVersion;
    report[@"model"] = UIDevice.currentDevice.model;
    report[@"bundle"] = NSBundle.mainBundle.bundleIdentifier;
    report[@"launchArguments"] = NSProcessInfo.processInfo.arguments;
    report[@"mainThreadInit"] = @([NSThread isMainThread]);
    report[@"guestSEH"] = @"not tested";
    report[@"getcontextErrno"] = @(rf_probe_getcontext_errno());
    MemoryProbe();
    SDL_SetHint(SDL_HINT_TOUCH_MOUSE_EVENTS, "0");
    SDL_SetHint(SDL_HINT_MOUSE_TOUCH_EVENTS, "0");
    SDL_SetHint(SDL_HINT_ORIENTATIONS, "LandscapeLeft LandscapeRight");
    if (!SDL_Init(SDL_INIT_VIDEO | SDL_INIT_AUDIO)) return SDL_APP_FAILURE;
    window = SDL_CreateWindow("reFrozen iPad probe", 1024, 768, SDL_WINDOW_FULLSCREEN | SDL_WINDOW_HIGH_PIXEL_DENSITY);
    if (!window) return SDL_APP_FAILURE;
    gpu = SDL_CreateGPUDevice(SDL_GPU_SHADERFORMAT_MSL, true, "metal");
    if (!gpu || !SDL_ClaimWindowForGPUDevice(gpu, window)) return SDL_APP_FAILURE;
    report[@"gpuDriver"] = @(SDL_GetGPUDeviceDriver(gpu));
    report[@"BC1"] = @(SDL_GPUTextureSupportsFormat(gpu, SDL_GPU_TEXTUREFORMAT_BC1_RGBA_UNORM, SDL_GPU_TEXTURETYPE_2D, SDL_GPU_TEXTUREUSAGE_SAMPLER));
    report[@"BC2"] = @(SDL_GPUTextureSupportsFormat(gpu, SDL_GPU_TEXTUREFORMAT_BC2_RGBA_UNORM, SDL_GPU_TEXTURETYPE_2D, SDL_GPU_TEXTUREUSAGE_SAMPLER));
    report[@"BC3"] = @(SDL_GPUTextureSupportsFormat(gpu, SDL_GPU_TEXTUREFORMAT_BC3_RGBA_UNORM, SDL_GPU_TEXTURETYPE_2D, SDL_GPU_TEXTUREUSAGE_SAMPLER));
    if ([report[@"BC1"] boolValue]) report[@"BC1Pixels"] = @(CompressedPixels(SDL_GPU_TEXTUREFORMAT_BC1_RGBA_UNORM));
    if ([report[@"BC2"] boolValue]) report[@"BC2Pixels"] = @(CompressedPixels(SDL_GPU_TEXTUREFORMAT_BC2_RGBA_UNORM));
    if ([report[@"BC3"] boolValue]) report[@"BC3Pixels"] = @(CompressedPixels(SDL_GPU_TEXTUREFORMAT_BC3_RGBA_UNORM));
    report[@"textureUpload"] = @(UploadTexture());
    SDL_AudioSpec spec{SDL_AUDIO_F32, 1, 48000};
    audio = SDL_OpenAudioDeviceStream(SDL_AUDIO_DEVICE_DEFAULT_PLAYBACK, &spec, nullptr, nullptr);
    report[@"audioOpened"] = @(audio != nullptr);
    if (audio) report[@"audioResumed"] = @(SDL_ResumeAudioStreamDevice(audio));
    UIWindow* ui = (__bridge UIWindow*)SDL_GetPointerProperty(SDL_GetWindowProperties(window), SDL_PROP_WINDOW_UIKIT_WINDOW_POINTER, nullptr);
    label = [[UILabel alloc] initWithFrame:CGRectMake(40, 30, 700, 160)];
    label.numberOfLines = 0; label.textColor = UIColor.blackColor;
    label.font = [UIFont monospacedSystemFontOfSize:19 weight:UIFontWeightMedium];
    label.userInteractionEnabled = NO;
    label.text = @"reFrozen ARM64 / SDL_GPU Metal\n4 GiB VM + 256 MiB stack probe\nTouch screen; keyboard/mouse events logged\nReport: Files > reFrozen Probe";
    [ui.rootViewController.view addSubview:label];
    Save();
    return SDL_APP_CONTINUE;
  }
}
SDL_AppResult SDL_AppEvent(void*, SDL_Event* event) {
  switch (event->type) {
    case SDL_EVENT_QUIT: return SDL_APP_SUCCESS;
    case SDL_EVENT_WILL_ENTER_BACKGROUND:
      foreground = false;
      if (audio) SDL_PauseAudioStreamDevice(audio);
      report[@"backgroundObserved"] = @YES; Save(); break;
    case SDL_EVENT_DID_ENTER_FOREGROUND:
      foreground = true;
      if (audio) SDL_ResumeAudioStreamDevice(audio);
      report[@"foregroundObserved"] = @YES; Save(); break;
    case SDL_EVENT_FINGER_DOWN:
      ++touches;
      report[@"lastTouch"] = @[@(event->tfinger.x), @(event->tfinger.y)];
      label.text = [NSString stringWithFormat:@"reFrozen Metal — touch %llu\nx %.3f y %.3f\nVM %@; stack %@\nFrames %llu", touches, event->tfinger.x, event->tfinger.y, report[@"rawReserve4GiB"], report[@"stackReturned"], frames];
      Save(); break;
    case SDL_EVENT_KEY_DOWN: report[@"keyboardObserved"] = @YES; Save(); break;
    case SDL_EVENT_MOUSE_BUTTON_DOWN: report[@"mouseObserved"] = @YES; Save(); break;
    case SDL_EVENT_AUDIO_DEVICE_REMOVED: report[@"audioDeviceRemoved"] = @YES; Save(); break;
  }
  return SDL_APP_CONTINUE;
}
SDL_AppResult SDL_AppIterate(void*) {
  if (!foreground) { SDL_Delay(20); return SDL_APP_CONTINUE; }
  if (audio && frames < 120 && SDL_GetAudioStreamQueued(audio) < 4800 * 4) {
    float samples[2400];
    for (auto& s : samples) { s = .035f * std::sin(phase); phase += 2.f * 3.14159265f * 440.f / 48000.f; }
    if (!SDL_PutAudioStreamData(audio, samples, sizeof(samples))) report[@"audioQueueError"] = @(SDL_GetError());
  }
  auto* cmd = SDL_AcquireGPUCommandBuffer(gpu);
  if (!cmd) return SDL_APP_FAILURE;
  SDL_GPUTexture* swap = nullptr; Uint32 w = 0, h = 0;
  if (!SDL_WaitAndAcquireGPUSwapchainTexture(cmd, window, &swap, &w, &h)) { SDL_CancelGPUCommandBuffer(cmd); return SDL_APP_FAILURE; }
  if (swap && texture) {
    SDL_GPUBlitInfo blit{};
    blit.source.texture = texture; blit.source.w = blit.source.h = 64;
    blit.destination.texture = swap; blit.destination.w = w; blit.destination.h = h;
    blit.load_op = SDL_GPU_LOADOP_CLEAR; blit.clear_color = {.6f,.7f,.8f,1.f};
    blit.filter = SDL_GPU_FILTER_NEAREST;
    SDL_BlitGPUTexture(cmd, &blit);
    report[@"pixelWidth"] = @(w); report[@"pixelHeight"] = @(h);
  }
  if (!SDL_SubmitGPUCommandBuffer(cmd)) return SDL_APP_FAILURE;
  ++frames;
  if (frames == 1 || frames % 120 == 0) {
    report[@"footprintCurrent"] = @(Footprint());
    report[@"mainThreadRender"] = @([NSThread isMainThread]);
    Save();
  }
  return SDL_APP_CONTINUE;
}
void SDL_AppQuit(void*, SDL_AppResult result) {
  if (report) { report[@"exitResult"] = @(result); report[@"lastError"] = @(SDL_GetError()); Save(); }
  if (audio) SDL_DestroyAudioStream(audio);
  if (gpu) {
    SDL_WaitForGPUIdle(gpu);
    if (texture) SDL_ReleaseGPUTexture(gpu, texture);
    if (window) SDL_ReleaseWindowFromGPUDevice(gpu, window);
    SDL_DestroyGPUDevice(gpu);
  }
  if (window) SDL_DestroyWindow(window);
  SDL_Quit();
}
