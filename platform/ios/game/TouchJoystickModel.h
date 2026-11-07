#pragma once
#include "TouchControlsModel.h"
namespace refrozen::ios {
// UIKit positions use positive Y downward. Directional keys move the RTS
// camera; they never issue orders or change the guest selection.
class CameraJoystick {
  unsigned held=0;
  std::vector<KeyEdge> transition(unsigned next) {
    std::vector<KeyEdge> edges;
    for(int key=Up;key<=Left;key++)if((held&(1u<<key))&&!(next&(1u<<key)))edges.push_back({key,false});
    for(int key=Up;key<=Left;key++)if(!(held&(1u<<key))&&(next&(1u<<key)))edges.push_back({key,true});
    held=next;return edges;
  }
public:
  enum Direction { Up=1,Right,Down,Left };
  std::vector<KeyEdge> update(Point point) {
    if(!std::isfinite(point.x)||!std::isfinite(point.y))return cancel();
    double length=std::hypot(point.x,point.y);
    if(length<.22)return cancel();
    double x=point.x/length,y=point.y/length;
    constexpr double diagonal=.382683432365;
    unsigned next=0;
    if(x>diagonal)next|=1u<<Right;if(x<-diagonal)next|=1u<<Left;
    if(y>diagonal)next|=1u<<Down;if(y<-diagonal)next|=1u<<Up;
    return transition(next);
  }
  std::vector<KeyEdge> cancel(){return transition(0);}
};
}
