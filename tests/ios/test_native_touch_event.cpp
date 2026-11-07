// SDL custom events preserve an explicit native gesture envelope. Expected
// routing follows SDL3's registered event queue, not mouse click-count guesses.
#include "runtime/hle/native_touch_event.h"
#include "runtime/hle/native_cancel_event.h"
#include <cstdio>
#include <cstdlib>
static void check(bool ok,const char* name){if(!ok){std::fprintf(stderr,"FAIL %s\n",name);std::exit(1);}std::printf("ok %s\n",name);}
int main(){
 check(SDL_Init(SDL_INIT_EVENTS),"SDL event init");
 check(SDL_GetVersion()==SDL_VERSIONNUM(3,4,18),"fixed SDL version");
 SDL_Event event{},decoded{};bool complete=true;
 event.type=SDL_EVENT_MOUSE_BUTTON_DOWN;event.button.which=SDL_TOUCH_MOUSEID;event.button.clicks=1;event.button.windowID=7;event.button.button=SDL_BUTTON_LEFT;event.button.down=true;
 check(!recomp::hle::DecodeNativeTouchButton(event,&decoded,&complete),"ordinary SDL synthesis is unknown");
 event.button.which=42;
 check(!recomp::hle::DecodeNativeTouchButton(event,&decoded,&complete),"physical mouse is unknown");
 check(recomp::hle::PushNativeTouchButton(7,SDL_BUTTON_LEFT,true,true,120,140),"publish completed native tap");
 check(SDL_PollEvent(&event),"custom event received");
 check(event.type>=SDL_EVENT_USER,"native envelope uses registered event");
 check(recomp::hle::DecodeNativeTouchButton(event,&decoded,&complete),"native envelope decoded");
 check(complete&&decoded.type==SDL_EVENT_MOUSE_BUTTON_DOWN&&decoded.button.down&&decoded.button.clicks==1,"completed tap retains edge");
 check(decoded.button.windowID==7&&decoded.button.which==SDL_TOUCH_MOUSEID&&decoded.button.button==SDL_BUTTON_LEFT&&decoded.button.x==120&&decoded.button.y==140,"native envelope retains position and target");
 check(recomp::hle::PushNativeTouchButton(7,SDL_BUTTON_LEFT,false,false,20,30),"publish cancellation");
 // SDL poll sentinels may separate batches; SDL_PeepEvents reads actual queue.
 check(SDL_PeepEvents(&event,1,SDL_GETEVENT,SDL_EVENT_USER,SDL_EVENT_LAST)==1,"cancellation received");
 check(recomp::hle::DecodeNativeTouchButton(event,&decoded,&complete)&&!complete&&decoded.type==SDL_EVENT_MOUSE_BUTTON_UP&&!decoded.button.down,"cancellation cannot become tap");
 check(!recomp::hle::PushNativeTouchButton(0,SDL_BUTTON_LEFT,true,true,0,0),"destroyed window rejected");
 check(!recomp::hle::PushNativeTouchButton(7,0,true,true,0,0),"invalid button rejected");
 check(!recomp::hle::PushNativeTouchButton(7,SDL_BUTTON_LEFT,true,true,__builtin_nanf(""),0),"nonfinite position rejected");
 check(!recomp::hle::PushNativeCancel(0),"cancel rejects missing window");
 check(recomp::hle::PushNativeCancel(7),"publish dedicated cancel event");
 check(SDL_PeepEvents(&event,1,SDL_GETEVENT,SDL_EVENT_USER,SDL_EVENT_LAST)==1,"cancel event received");
 check(event.type==recomp::hle::NativeCancelType()&&event.user.windowID==7,"cancel target preserved");
 check(!recomp::hle::DecodeNativeTouchButton(event,&decoded,&complete),"cancel cannot become mouse order");
 SDL_Quit();return 0;
}
