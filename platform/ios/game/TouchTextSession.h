#pragma once
#include <cstdint>
#include <mutex>
#include <optional>
#include <string>
namespace refrozen::ios {
// Value-only handoff. Never hold the mutex across UIKit or a guest call.
class TextSession {
public:
 struct Commit {uint32_t field;std::string before,after;};
 uint64_t open(uint32_t field,std::string text,size_t limit){
  std::lock_guard lock(mutex_);++token_;field_=field;before_=std::move(text);limit_=limit;pending_.reset();return token_;
 }
 bool submit(uint64_t token,const std::string& text){
  std::lock_guard lock(mutex_);
  if(!field_||token!=token_||text.empty()||text.size()>limit_)return false;
  for(unsigned char c:text)if(c<32||c==127)return false;
  pending_=Commit{field_,before_,text};return true;
 }
 void close(uint32_t field){std::lock_guard lock(mutex_);if(field_==field){field_=0;++token_;pending_.reset();}}
 void cancel(uint64_t token){std::lock_guard lock(mutex_);if(token==token_){pending_=Commit{field_,before_,before_};++token_;}}
 void reset(){std::lock_guard lock(mutex_);field_=0;++token_;pending_.reset();}
 std::optional<Commit> take(){std::lock_guard lock(mutex_);auto result=std::move(pending_);pending_.reset();return result;}
private:
 std::mutex mutex_;uint64_t token_=0;uint32_t field_=0;size_t limit_=0;std::string before_;std::optional<Commit> pending_;
};
}
