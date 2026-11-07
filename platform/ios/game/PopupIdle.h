#pragma once
#include <cstdint>
namespace refrozen::ios::popup {
// UIKit owns this clock. Capture IDs and render refreshes are not interaction.
class PopupIdle {
 uint64_t activation_=0,last_=0;
public:
 void interact(uint64_t now){last_=now;}
 bool visible(uint64_t activation,uint64_t now,bool autoHide,bool touching){
  if(activation_!=activation){activation_=activation;last_=now;}
  if(touching)last_=now;
  return !autoHide||touching||now<last_||now-last_<3000;
 }
};
}
