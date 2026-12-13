#pragma once
#include "../../ios/game/MobileGraphics.h"
#include "runtime/display.h"
#include "runtime/cursor.h"
#include "MacDisplayPolicy.h"
#include <cstdlib>
#include <cstdio>
#include <string_view>

namespace refrozen::mac {
// The launcher defaults to auto primary-display pixels; legacy direct launches
// without a display policy retain game-owned settings.
// The existing registry transaction preserves all unrelated preferences and
// rolls back in-memory changes if atomic persistence fails.
inline void configureGraphics(recomp::GameConfig& game) {
  // Warcraft renders its own gauntlet in both the menu and the world.
  recomp::SetSoftwareCursor(true);
  const char* windowed=std::getenv("NUKEWAR_MAC_WINDOWED");
  game.fullscreen=windowed&&std::string_view(windowed)=="1"?recomp::GameConfig::Fullscreen::Window:recomp::GameConfig::Fullscreen::Desktop;
  const char* resolution=std::getenv("NUKEWAR_MAC_RESOLUTION");
  if(resolution&&(!validResolution(resolution)||std::string_view(resolution)=="game"))return;
  const char* value=std::getenv("NUKEWAR_MAC_RENDER_PERCENT");
  if(!resolution&&!value)return; // Legacy command-line launch remains game-owned.
  const std::string_view preset(value?value:"100");
  if(preset!="60"&&preset!="80"&&preset!="100")return;
  const int percent=preset=="60"?60:preset=="80"?80:100;
  int width=0,height=0;recomp::DesktopSize(&width,&height);
  RenderSize source{width,height};
  if(resolution&&std::string_view(resolution)!="auto")parseResolution(resolution,source);
  const auto size=scaleResolution(source,percent);
  for(int scale:{100,80,60}){auto mode=scaleResolution(source,scale);game.extra_display_modes.push_back({mode.width,mode.height});}
  const std::string key="HKCU\\Software\\Blizzard Entertainment\\Warcraft III\\Video";
  game.registry_startup_update={{key,"reswidth",uint32_t(size.width)},{key,"resheight",uint32_t(size.height)}};
  game.registry_startup_update_complete=[size](bool saved){
    std::fprintf(stderr,"mac-graphics: requested %dx%d saved=%d\n",size.width,size.height,saved);
  };
}
}
