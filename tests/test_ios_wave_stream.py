#!/usr/bin/env python3
"""Execute production waveOut transport against real SDL streams, no game data."""
from pathlib import Path
import subprocess,sys,os
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'build/wave-stream';OUT.mkdir(exist_ok=True)
wave=Path(os.environ.get('REFROZEN_WAVE_SOURCE', ROOT/'tools/x86recomp/src/runtime/hle/winmm_wave.cpp'))
src=wave.read_text()
src='\n'.join(line for line in src.splitlines() if not line.startswith('#include "runtime/'))
pre=r'''
#include <cstdint>
#include <cstdlib>
#include <cstdarg>
#include <cstring>
#include <cstdio>
namespace recomp {
struct Ctx { uint32_t args[6]{}; }; struct Thread { Ctx ctx; };
static unsigned char mem[262144]{};
void* GPtr(uint32_t p) { if(p>=sizeof mem) abort(); return mem+p; }
uint32_t Rd32(uint32_t p){uint32_t v;memcpy(&v,GPtr(p),4);return v;}
uint16_t Rd16(uint32_t p){uint16_t v;memcpy(&v,GPtr(p),2);return v;}
void Wr32(uint32_t p,uint32_t v){memcpy(GPtr(p),&v,4);}
const char* Env(const char*){return nullptr;}
void WarnF(const char* f,...){va_list a;va_start(a,f);vfprintf(stderr,f,a);va_end(a);}
[[noreturn]] void FatalF(const char*,...){abort();}
Thread* CreateGuestThread(uint32_t){return new Thread;}
template<class F> void StartServiceThread(Thread*,F){}
void CallGuest(Ctx&,uint32_t,std::initializer_list<uint32_t>){}
namespace hle { uint32_t Arg(Ctx& c,int i){return c.args[i];}
bool Background(){return false;} void SignalEventHandle(uint32_t,bool){} }
}
#define HLE(dll,name,n) uint32_t hle_##name(recomp::Ctx& c)
'''
post=r'''
int main(){
 using namespace recomp; using namespace recomp::hle;
 SDL_AudioSpec spec{SDL_AUDIO_S16LE,2,44100};
 Device d; d.handle=123;d.stream=SDL_CreateAudioStream(&spec,&spec);d.thread=new Thread;
 if(!d.stream)return 2;
 d.slack=64;
 g_devices[d.handle]=&d;
 Ctx c; c.args[0]=123;c.args[1]=100;c.args[2]=32;
 Wr32(100,1000);Wr32(104,512);Wr32(116,kWhdrPrepared);
 // Windows keeps ownership of the guest buffer until WOM_DONE. The producer
 // may finish updating a future queued block before the device reads it.
 memset(GPtr(1000),0x11,512);
 if(hle_waveOutWrite(c))return 3;
 memset(GPtr(1000),0x22,512);
 std::thread worker([&]{Loop(&d);});
 for(int i=0;i<100 && SDL_GetAudioStreamAvailable(d.stream)<512;i++)
   std::this_thread::sleep_for(std::chrono::milliseconds(1));
 std::this_thread::sleep_for(std::chrono::milliseconds(5));
 bool still_queued;
 {std::lock_guard<std::mutex> lock(g_mu);still_queued=(Rd32(116)&kWhdrInQueue)!=0 && !(Rd32(116)&kWhdrDone);}
 unsigned char actual[512]{};
 int got=SDL_GetAudioStreamData(d.stream,actual,512);
 bool ok=got==512 && still_queued;
 for(auto v:actual)ok &= v==0x22;
 printf("%s queued PCM is read at playback, not snapshotted at waveOutWrite\n",ok?"PASS":"FAIL");
 for(int i=0;i<100;i++) {
   {std::lock_guard<std::mutex> lock(g_mu);if(Rd32(116)&kWhdrDone)break;}
   std::this_thread::sleep_for(std::chrono::milliseconds(1));
 }
 {std::lock_guard<std::mutex> lock(g_mu);ok &= (Rd32(116)&(kWhdrDone|kWhdrInQueue))==kWhdrDone;}
 Wr32(104,8192);memset(GPtr(1000),0x33,8192);
 ok &= hle_waveOutWrite(c)==0;
 ok &= hle_waveOutClose(c)==kWaverrStillPlaying;
 for(int i=0;i<100 && SDL_GetAudioStreamQueued(d.stream)==0;i++)
   std::this_thread::sleep_for(std::chrono::milliseconds(1));
 ok &= SDL_GetAudioStreamQueued(d.stream)>0;
 ok &= hle_waveOutReset(c)==0;
 ok &= SDL_GetAudioStreamQueued(d.stream)==0;
 ok &= (Rd32(116)&(kWhdrDone|kWhdrInQueue))==kWhdrDone;
 Wr32(104,512);memset(GPtr(1000),0x44,512);
 ok &= hle_waveOutWrite(c)==0;
 for(int i=0;i<100 && SDL_GetAudioStreamAvailable(d.stream)<512;i++)
   std::this_thread::sleep_for(std::chrono::milliseconds(1));
 got=SDL_GetAudioStreamData(d.stream,actual,512);ok &= got==512;
 for(auto v:actual)ok &= v==0x44;
 for(int i=0;i<100;i++) {
   {std::lock_guard<std::mutex> lock(g_mu);if(Rd32(116)&kWhdrDone)break;}
   std::this_thread::sleep_for(std::chrono::milliseconds(1));
 }
 bool closed=hle_waveOutClose(c)==0;ok &= closed;
 if(!closed){std::lock_guard<std::mutex> lock(g_mu);d.closing=true;g_cv.notify_all();}
 worker.join();
 if(!closed)SDL_DestroyAudioStream(d.stream);
 printf("%s completion/reset/reuse/close preserve wave header ownership\n",ok?"PASS":"FAIL");
 return ok?0:1;
}
'''
# initializer_list is required before the runtime shim, independent of transitive headers.
p=OUT/'host.cpp';p.write_text('#include <initializer_list>\n'+pre+src+post)
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-I/opt/homebrew/include',str(p),'-L/opt/homebrew/lib','-lSDL3','-o',str(OUT/'host')],check=True,timeout=60)
r=subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','16',str(OUT/'host')],timeout=15)
sys.exit(r.returncode)
