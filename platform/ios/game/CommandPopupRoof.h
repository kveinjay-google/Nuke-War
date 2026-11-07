#pragma once
#include "CommandPopupModel.h"
#include <optional>
#include <vector>
namespace refrozen::ios::popup {
// TFT basis columns followed by translation. Capture the world camera before
// portrait/HUD rendering changes it. Skin palettes already contain world space.
struct Camera {
 uint32_t rectangle=0;uint64_t born=0;
 Rect viewport;
 std::array<double,12> view{};
 std::array<double,16> projection{};
};
inline std::array<double,3> transform(const std::array<double,12>& m,const std::array<double,3>& p){
 std::array<double,3> out{};
 for(unsigned i=0;i<3;++i)out[i]=m[i]*p[0]+m[3+i]*p[1]+m[6+i]*p[2]+m[9+i];
 return out;
}
inline std::optional<Point> projectVertex(std::array<double,3> p,const Camera& camera){
 if(camera.viewport.width()<=0||camera.viewport.height()<=0)return {};
 p=transform(camera.view,p);std::array<double,4> clip{};
 for(unsigned j=0;j<4;++j){clip[j]=camera.projection[12+j];for(unsigned k=0;k<3;++k)clip[j]+=camera.projection[k*4+j]*p[k];if(!std::isfinite(clip[j]))return {};}
 if(clip[3]<=1e-6)return {};
 return Point{camera.viewport.left+(.5+.5*clip[0]/clip[3])*camera.viewport.width(),
              camera.viewport.top+(.5-.5*clip[1]/clip[3])*camera.viewport.height()};
}
// Freeze the initially visible bind-body membership for a model identity.
// Animation visibility/bone effects must not move an existing anchor. The live
// graph still determines whether the whole model is invisible (fog/removal).
// A saved (interactive) anchor uses the model's bind geometry and its instance
// world transform at +64. Skin/bone effects must not change panel height.
// Uncached diagnostic reads still expose the animated rendered silhouette.
// One selection, <=128 geosets and <=32768 vertices; no per-frame vertex reads.
struct RoofCache {
 struct Vertex {std::array<double,3> position;uint8_t bone=0;};
 struct Geoset {
  uint32_t address=0,positions=0,indices=0,stride=0;
  bool sampled=false,included=false;
  std::vector<Vertex> vertices;
 };
 Unit unit;uint32_t instance=0,model=0,list=0;
 std::vector<Geoset> geosets;
};
template<class Read> std::optional<Point> readRoof(Read read,Unit unit,const Camera& camera,RoofCache* saved=nullptr){
 auto word=[&](uint32_t p,uint64_t o,uint32_t& value){return p&&o<=UINT32_MAX-3&&p<=UINT32_MAX-o-3&&read(p+uint32_t(o),value);};
 auto floats=[&](uint32_t p,uint64_t o,auto& out){for(unsigned i=0;i<out.size();++i){uint32_t v;if(!word(p,o+i*4,v))return false;out[i]=std::bit_cast<float>(v);if(!std::isfinite(out[i]))return false;}return true;};
 uint32_t vt,index,generation,sprite,instance,model,count,list,visibility,palette;
 if(!word(unit.address,0,vt)||vt!=0x6F931934||!word(unit.address,0xc,index)||index!=unit.index||
    !word(unit.address,0x10,generation)||generation!=unit.generation||!word(unit.address,0x28,sprite)||
    !word(sprite,0x20,instance)||!word(instance,0x9c,model)||!model||
    !word(instance,0xc,count)||!count||count>128||!word(instance,0x10,list)||!list||
    !word(instance,0x20,visibility)||!visibility||!read(0x6facbc68,palette))return {};
 RoofCache local;auto& cache=saved?*saved:local;
 if(cache.unit!=unit||cache.instance!=instance||cache.model!=model||cache.list!=list||cache.geosets.size()!=count){
  cache={};cache.unit=unit;cache.instance=instance;cache.model=model;cache.list=list;cache.geosets.resize(count);
 }
 std::array<double,12> bodyTransform{};
 if(saved&&!floats(instance,0x64,bodyTransform))return {};
 double left=1e30,right=-1e30,top=1e30;unsigned total=0;bool found=false,anyVisible=false;
 // Same visible-geoset graph and matrix selection as original 6F50B790 /
 // 6F509420 / 6F7B86C0. Project actual vertices instead of nonexistent AABB
 // corners (Town Hall's old anchor was about 75 source pixels above its roof).
 for(unsigned g=0;g<count;++g){
  uint32_t wrapper,disabled,geo,vi,color,n,positions,indices,stride,base;
  if(!word(list,g*4,wrapper)||!word(wrapper,0x10,disabled))return {};
  auto& shape=cache.geosets[g];
  if(disabled&&!saved){shape={};continue;}
  if(!word(wrapper,0xc,geo)||!word(geo,0x11c,vi)||!word(visibility,uint64_t(vi)*16,color)||
     !word(geo,0xc,n)||n>32768-total)return {};
  total+=n;
  anyVisible|=!disabled&&(color>>24)&&n;
  if(saved){
   if(!shape.sampled){shape.sampled=true;shape.included=!disabled&&(color>>24)&&n;}
   if(!shape.included)continue;
  }else if(!(color>>24)||!n)continue;
  if(!word(geo,0x10,positions)||!positions||!word(geo,0x4c,indices)||!word(geo,0x104,stride)||!word(wrapper,8,base))return {};
  if(shape.address!=geo||shape.positions!=positions||shape.indices!=indices||shape.stride!=stride||shape.vertices.size()!=n){
   // Publish a cache entry only after all source reads succeed.
   RoofCache::Geoset next;next.sampled=true;next.included=true;next.address=geo;next.positions=positions;next.indices=indices;next.stride=stride;next.vertices.resize(n);
   for(unsigned i=0;i<n;++i){
    auto& v=next.vertices[i];if(!floats(positions,uint64_t(i)*12,v.position))return {};
    if(indices){uint32_t packed;const uint32_t offset=stride==1?i:0;
     if(!word(indices,offset&~3u,packed))return {};
     v.bone=uint8_t(packed>>((offset&3)*8));
    }
   }
   shape=std::move(next);
  }
  std::array<std::array<double,12>,256> matrices{};std::array<bool,256> ready{};
  for(const auto& v:shape.vertices){
   auto p=v.position;
   if(saved)p=transform(bodyTransform,p);
   else if(base!=UINT32_MAX){
    if(!palette)return {};
    if(!ready[v.bone]){if(!floats(palette,(uint64_t(base)+v.bone)*48,matrices[v.bone]))return {};ready[v.bone]=true;}
    p=transform(matrices[v.bone],p);
   }
   auto point=projectVertex(p,camera);if(!point)return {};
   left=std::min(left,point->x);right=std::max(right,point->x);top=std::min(top,point->y);found=true;
  }
 }
 if(!found){if(saved)cache={};return {};}
 if(!anyVisible||!std::isfinite(top)||top<0||top>1||right<0||left>1)return {};
 return Point{(left+right)*.5,top};
}
// Air M4: 264 physical pixels/inch at native scale 2 => 25.98 UIKit points.
// UIKit has no general physical-DPI API; phone fallback is 460 PPI.
inline double halfCentimeterPoints(bool pad,double nativeScale){
 if(!std::isfinite(nativeScale)||nativeScale<=0)return 28.;
 return .5/2.54*(pad?264.:460.)/nativeScale;
}
}
