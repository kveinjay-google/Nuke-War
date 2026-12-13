#pragma once
#include "CommandPopup.h"
#include "runtime/hle/present.h"

namespace refrozen::ios::popup {
// Guest presentation owner only. UIKit invalidates through an epoch, never
// touches a GPU ticket. The device owns abandoned tickets on destruction.
class CommandReadback {
  recomp::gfx::Device* owner_=nullptr;
  std::weak_ptr<const void> lifetime_;
  uint32_t ticket_=0;
  uint64_t epoch_=0;
  std::shared_ptr<Snapshot> pending_,completed_;

  void cancel() {
    if(ticket_&&!lifetime_.expired())
      owner_->FinishReadBack(ticket_,nullptr,0,recomp::gfx::Format::X8R8G8B8);
    ticket_=0;pending_.reset();completed_.reset();
  }
  static bool matches(const Snapshot& a,const Snapshot& b) {
    return a.state==b.state&&a.worker==b.worker&&a.sourceWidth==b.sourceWidth&&
      a.sourceHeight==b.sourceHeight&&a.left==b.left&&a.top==b.top&&
      a.width==b.width&&a.height==b.height;
  }
 public:
  void begin(recomp::gfx::Device& device,uint64_t epoch,bool enabled) {
    // completed_ is shared only within this presentation, not across cooldown
    // refreshes. Position-only copies continue to share their immutable bytes.
    completed_.reset();
    if(!enabled||owner_!=&device||lifetime_.expired()||epoch_!=epoch)cancel();
    owner_=&device;lifetime_=device.ReadBackLifetime();epoch_=epoch;
  }
  std::shared_ptr<Snapshot> capture(std::shared_ptr<Snapshot> request,uint64_t now) {
    if(completed_&&matches(*completed_,*request))return std::make_shared<Snapshot>(*completed_);
    if(pending_&&(!matches(*pending_,*request)||now<pending_->born||now-pending_->born>750))cancel();
    if(!pending_){
      request->born=now;pending_=std::move(request);
      ticket_=owner_->StartReadBack({pending_->left,pending_->top,
        pending_->left+pending_->width,pending_->top+pending_->height});
      if(!ticket_){pending_.reset();return {};}
    }
    // FinishReadBack waits; never invoke it on a busy fence with a destination.
    if(!owner_->ReadBackReady(ticket_))return {};
    auto pixels=std::make_shared<std::vector<uint8_t>>(size_t(pending_->width)*pending_->height*4);
    owner_->FinishReadBack(ticket_,pixels->data(),uint32_t(pending_->width*4),recomp::gfx::Format::X8R8G8B8);
    ticket_=0;pending_->bgra=std::move(pixels);completed_=std::move(pending_);
    return std::make_shared<Snapshot>(*completed_);
  }
};
}
