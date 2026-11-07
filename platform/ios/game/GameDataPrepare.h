#pragma once
#include "GameDataValidation.h"
#include <functional>
#include <limits>

namespace refrozen::ios {
enum class GamePrepareError { None,Name,Candidate,Source,Capacity,Cancelled,Validation,IO };
struct GamePrepareResult {
  GamePrepareError error=GamePrepareError::None;
  GameDataCheck validation;
  int systemError=0;
  uint64_t copied=0;
  explicit operator bool() const{return error==GamePrepareError::None;}
};
// Core files only. Caller owns a private parent and serializes preparation and
// activation before guest startup. Failure leaves a private incomplete directory
// for diagnosis; it must NEVER be activated. No source or active data is removed.
// maxBytes is a caller-provided copy budget, NOT a free-space reservation.
// progress runs synchronously on this worker; false cancels before next write.
inline GamePrepareResult PrepareGameData(const std::string& source,
    const std::string& privateParent,const std::string& candidate,
    const std::map<std::string,std::string>& hashes,uint64_t maxBytes,
    const std::function<bool(uint64_t)>& progress={}){
  if(candidate.empty()||candidate=="."||candidate==".."||
     candidate.find('/')!=std::string::npos||candidate.find('\0')!=std::string::npos||
     source.empty()||privateParent.empty()||source.find('\0')!=std::string::npos||
     privateParent.find('\0')!=std::string::npos)
    return {GamePrepareError::Name,{},EINVAL,0};
  // Validate manifest shape without using untrusted manifest paths for copying.
  if(hashes.size()!=std::size(kRequiredGameInputs))
    return {GamePrepareError::Validation,{GameDataError::Manifest,{},0},0,0};
  for(const char* n:kRequiredGameInputs){
    auto it=hashes.find(n);
    if(it==hashes.end()||it->second.size()!=64||
       !std::all_of(it->second.begin(),it->second.end(),[](char c){return (c>='0'&&c<='9')||(c>='a'&&c<='f');}))
      return {GamePrepareError::Validation,{GameDataError::Manifest,{},0},0,0};
  }
  using game_data_detail::FD;
  FD src(open(source.c_str(),O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC));
  if(src.get()<0)return {GamePrepareError::Source,{},errno,0};
  FD parent(open(privateParent.c_str(),O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC));
  if(parent.get()<0)return {GamePrepareError::Candidate,{},errno,0};
  if(mkdirat(parent.get(),candidate.c_str(),0700)!=0)
    return {GamePrepareError::Candidate,{},errno,0};
  FD dst(openat(parent.get(),candidate.c_str(),O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC));
  if(dst.get()<0)return {GamePrepareError::Candidate,{},errno,0};
  uint64_t copied=0;
  std::array<unsigned char,65536> buffer;
  for(const char* raw:kRequiredGameInputs){
    if(progress&&!progress(copied))return {GamePrepareError::Cancelled,{},0,copied};
    const std::string name(raw);FD from(dup(src.get())),to(dup(dst.get()));
    if(from.get()<0||to.get()<0)return {GamePrepareError::IO,{},errno,copied};
    size_t start=0,slash;
    while((slash=name.find('/',start))!=std::string::npos){
      auto part=name.substr(start,slash-start);
      int next=openat(from.get(),part.c_str(),O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC);
      if(next<0)return {GamePrepareError::Source,{},errno,copied};
      from.reset(next);
      if(mkdirat(to.get(),part.c_str(),0700)!=0&&errno!=EEXIST)
        return {GamePrepareError::IO,{},errno,copied};
      next=openat(to.get(),part.c_str(),O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC);
      if(next<0)return {GamePrepareError::IO,{},errno,copied};
      to.reset(next);start=slash+1;
    }
    FD input(openat(from.get(),name.c_str()+start,O_RDONLY|O_NOFOLLOW|O_NONBLOCK|O_CLOEXEC));
    struct stat st{};
    if(input.get()<0)return {GamePrepareError::Source,{},errno,copied};
    if(fstat(input.get(),&st)!=0)return {GamePrepareError::Source,{},errno,copied};
    if(!S_ISREG(st.st_mode))return {GamePrepareError::Source,{},EINVAL,copied};
    if(st.st_size<0||static_cast<uint64_t>(st.st_size)>maxBytes-copied)
      return {GamePrepareError::Capacity,{},ENOSPC,copied};
    FD output(openat(to.get(),name.c_str()+start,O_WRONLY|O_CREAT|O_EXCL|O_NOFOLLOW|O_CLOEXEC,0600));
    if(output.get()<0)return {GamePrepareError::IO,{},errno,copied};
    for(;;){
      if(progress&&!progress(copied))return {GamePrepareError::Cancelled,{},0,copied};
      ssize_t count=read(input.get(),buffer.data(),buffer.size());
      if(count<0){if(errno==EINTR)continue;return {GamePrepareError::IO,{},errno,copied};}
      if(!count)break;
      if(static_cast<uint64_t>(count)>maxBytes-copied)
        return {GamePrepareError::Capacity,{},ENOSPC,copied};
      size_t done=0;
      while(done<static_cast<size_t>(count)){
        ssize_t written=write(output.get(),buffer.data()+done,static_cast<size_t>(count)-done);
        if(written<0){if(errno==EINTR)continue;return {GamePrepareError::IO,{},errno,copied};}
        if(!written)return {GamePrepareError::IO,{},EIO,copied};
        done+=static_cast<size_t>(written);copied+=static_cast<uint64_t>(written);
      }
    }
    if(fsync(output.get())!=0)return {GamePrepareError::IO,{},errno,copied};
  }
  if(progress&&!progress(copied))return {GamePrepareError::Cancelled,{},0,copied};
  auto checked=ValidateGameData(candidate,hashes,parent.get());
  if(!checked)return {GamePrepareError::Validation,checked,checked.systemError,copied};
  return {GamePrepareError::None,{},0,copied};
}
}
