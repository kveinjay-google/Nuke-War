#pragma once
#include "GameDataValidation.h"
#include <dirent.h>
#include <functional>
#include <vector>

namespace refrozen::ios {
enum class GameMapsError { None,Source,Destination,Limit,Cancelled,IO };
struct ImportedMap {std::string path,sha256;};
struct GameMapsResult {
  GameMapsError error=GameMapsError::None;
  int systemError=0;
  uint64_t copied=0;
  std::vector<ImportedMap> files;
  explicit operator bool() const{return error==GameMapsError::None;}
};
namespace game_maps_detail {
struct Directory {
  DIR* value;
  explicit Directory(int fd):value(fd<0?nullptr:fdopendir(fd)){if(fd>=0&&!value)close(fd);}
  ~Directory(){if(value)closedir(value);}
};
inline bool MapExtension(const std::string& name){
  if(name.size()<4)return false;
  auto ext=name.substr(name.size()-4);
  for(char& c:ext)if(c>='A'&&c<='Z')c+= 'a'-'A';
  return ext==".w3x"||ext==".w3m";
}
inline bool CopyTree(int source,int destination,const std::string& prefix,unsigned depth,
    unsigned& entries,uint64_t maxBytes,const std::function<bool(uint64_t)>& progress,
    GameMapsResult& result){
  if(depth>8){result.error=GameMapsError::Limit;return false;}
  Directory directory(dup(source));
  if(!directory.value){result.error=GameMapsError::IO;result.systemError=errno;return false;}
  using game_data_detail::FD;
  for(;;){
    if(progress&&!progress(result.copied)){result.error=GameMapsError::Cancelled;return false;}
    errno=0;dirent* item=readdir(directory.value);
    if(!item){if(errno){result.error=GameMapsError::IO;result.systemError=errno;return false;}return true;}
    const std::string name(item->d_name);
    if(name=="."||name=="..")continue;
    if(++entries>4096||prefix.size()+name.size()>1024){result.error=GameMapsError::Limit;return false;}
    struct stat st{};
    if(fstatat(source,name.c_str(),&st,AT_SYMLINK_NOFOLLOW)!=0){result.error=GameMapsError::Source;result.systemError=errno;return false;}
    if(S_ISDIR(st.st_mode)){
      FD from(openat(source,name.c_str(),O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC));
      if(from.get()<0){result.error=GameMapsError::Source;result.systemError=errno;return false;}
      if(mkdirat(destination,name.c_str(),0700)!=0){result.error=GameMapsError::Destination;result.systemError=errno;return false;}
      FD to(openat(destination,name.c_str(),O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC));
      if(to.get()<0){result.error=GameMapsError::Destination;result.systemError=errno;return false;}
      if(!CopyTree(from.get(),to.get(),prefix+name+"/",depth+1,entries,maxBytes,progress,result))return false;
      continue;
    }
    // Reject unusual entries even when their extension would otherwise be skipped.
    if(!S_ISREG(st.st_mode)){result.error=GameMapsError::Source;return false;}
    if(!MapExtension(name))continue;
    FD input(openat(source,name.c_str(),O_RDONLY|O_NOFOLLOW|O_NONBLOCK|O_CLOEXEC));
    if(input.get()<0){result.error=GameMapsError::Source;result.systemError=errno;return false;}
    struct stat opened{};
    if(fstat(input.get(),&opened)!=0){result.error=GameMapsError::Source;result.systemError=errno;return false;}
    if(!S_ISREG(opened.st_mode)||opened.st_dev!=st.st_dev||opened.st_ino!=st.st_ino){result.error=GameMapsError::Source;return false;}
    if(opened.st_size<0||static_cast<uint64_t>(opened.st_size)>maxBytes-result.copied){result.error=GameMapsError::Limit;return false;}
    FD output(openat(destination,name.c_str(),O_WRONLY|O_CREAT|O_EXCL|O_NOFOLLOW|O_CLOEXEC,0600));
    if(output.get()<0){result.error=GameMapsError::Destination;result.systemError=errno;return false;}
    CC_SHA256_CTX hash;CC_SHA256_Init(&hash);
    std::array<unsigned char,65536> buffer;
    for(;;){
      if(progress&&!progress(result.copied)){result.error=GameMapsError::Cancelled;return false;}
      ssize_t count=read(input.get(),buffer.data(),buffer.size());
      if(count<0){if(errno==EINTR)continue;result.error=GameMapsError::IO;result.systemError=errno;return false;}
      if(!count)break;
      if(static_cast<uint64_t>(count)>maxBytes-result.copied){result.error=GameMapsError::Limit;return false;}
      size_t done=0;
      while(done<static_cast<size_t>(count)){
        ssize_t written=write(output.get(),buffer.data()+done,static_cast<size_t>(count)-done);
        if(written<0){if(errno==EINTR)continue;result.error=GameMapsError::IO;result.systemError=errno;return false;}
        if(!written){result.error=GameMapsError::IO;result.systemError=EIO;return false;}
        done+=static_cast<size_t>(written);result.copied+=static_cast<uint64_t>(written);
      }
      CC_SHA256_Update(&hash,buffer.data(),static_cast<CC_LONG>(count));
    }
    if(fsync(output.get())!=0){result.error=GameMapsError::IO;result.systemError=errno;return false;}
    unsigned char digest[CC_SHA256_DIGEST_LENGTH];CC_SHA256_Final(digest,&hash);
    std::string hex;static constexpr char chars[]="0123456789abcdef";
    for(unsigned char b:digest){hex+=chars[b>>4];hex+=chars[b&15];}
    result.files.push_back({"Maps/"+prefix+name,hex});
  }
}
}
// Call only for a fresh private candidate prepared by PrepareGameData. No
// concurrent writer in candidate. Optional absent Maps is valid; symlinks are not.
inline GameMapsResult PrepareGameMaps(const std::string& source,const std::string& candidate,
    uint64_t maxBytes,const std::function<bool(uint64_t)>& progress={}){
  GameMapsResult result;
  if(source.find('\0')!=std::string::npos||candidate.find('\0')!=std::string::npos){result.error=GameMapsError::Source;result.systemError=EINVAL;return result;}
  using game_data_detail::FD;
  FD root(open(source.c_str(),O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC));
  if(root.get()<0){result.error=GameMapsError::Source;result.systemError=errno;return result;}
  FD maps(openat(root.get(),"Maps",O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC));
  if(maps.get()<0){if(errno==ENOENT)return result;result.error=GameMapsError::Source;result.systemError=errno;return result;}
  FD target(open(candidate.c_str(),O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC));
  if(target.get()<0){result.error=GameMapsError::Destination;result.systemError=errno;return result;}
  if(mkdirat(target.get(),"Maps",0700)!=0){result.error=GameMapsError::Destination;result.systemError=errno;return result;}
  FD to(openat(target.get(),"Maps",O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC));
  if(to.get()<0){result.error=GameMapsError::Destination;result.systemError=errno;return result;}
  unsigned entries=0;
  game_maps_detail::CopyTree(maps.get(),to.get(),"",0,entries,maxBytes,progress,result);
  return result;
}
}
