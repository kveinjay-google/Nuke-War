#include "runtime/hle/native_text_event.h"
#include <cstdio>
#include "text_handler.h"
#include <cstdlib>
static void check(bool yes,const char* s){if(!yes){std::fprintf(stderr,"FAIL %s\n",s);std::exit(1);}}
int main(){
 check(SDL_Init(SDL_INIT_EVENTS),"SDL events");
 check(!recomp::hle::PushNativeTextByte(0,'a'),"invalid window");
 check(!recomp::hle::PushNativeTextByte(7,0),"NUL rejected");
 check(!recomp::hle::PushNativeTextByte(7,256),"oversized value rejected");
 check(recomp::hle::PushNativeTextByte(7,'a'),"ASCII enqueue");
 check(recomp::hle::PushNativeTextByte(7,0xc4),"DBCS lead enqueue");
 check(recomp::hle::PushNativeTextByte(7,0xe3),"DBCS trail enqueue");
 check(recomp::hle::PushNativeTextByte(7,8),"backspace enqueue");
 const unsigned expected[]={'a',0xc4,0xe3,8};
 unsigned ordinal=0;
 for(auto byte:expected){SDL_Event e{};check(SDL_PollEvent(&e),"queued character");SDL_WindowID window=0;unsigned value=0;
  check(recomp::hle::DecodeNativeTextByte(e,&window,&value),"decode");check(window==7&&value==byte,"ordered window and byte");HandleSdlEvent(e);
  check(posted.size()==++ordinal,"actual handler character delivery");
  check(posted.back().hwnd==77&&posted.back().msg==WM_CHAR&&posted.back().byte==byte&&posted.back().lp==1,"actual handler character delivery");}
 SDL_Event spoof{};spoof.type=SDL_EVENT_KEY_DOWN;spoof.user.windowID=7;spoof.user.code=65;SDL_WindowID window=0;unsigned value=0;
 check(!recomp::hle::DecodeNativeTextByte(spoof,&window,&value),"ordinary key rejected");
 spoof.type=recomp::hle::NativeTextByteType();spoof.user.windowID=7;spoof.user.code=-1;
 check(!recomp::hle::DecodeNativeTextByte(spoof,&window,&value),"invalid payload rejected");
 spoof.user.code='x';spoof.user.windowID=8;auto count=posted.size();HandleSdlEvent(spoof);
 check(posted.size()==count,"unmapped window emits nothing");
 SDL_Quit();puts("PASS real SDL native text queue");
}
