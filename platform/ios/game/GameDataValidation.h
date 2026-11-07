#pragma once
#include "GameDataFiles.h"
#include <cstdio>
#include <CommonCrypto/CommonDigest.h>
#include <algorithm>
#include <array>
#include <cerrno>
#include <fcntl.h>
#include <map>
#include <string>
#include <sys/stat.h>
#include <unistd.h>

namespace refrozen::ios {
enum class GameDataError { None,Manifest,Folder,Missing,Unsafe,Read,Hash };
struct GameDataCheck {
  GameDataError error=GameDataError::None;
  std::string file;
  int systemError=0;
  explicit operator bool() const {return error==GameDataError::None;}
};
namespace game_data_detail {
class FD {
  int fd_;
public:
  explicit FD(int fd):fd_(fd){}
  ~FD(){if(fd_>=0)close(fd_);}
  FD(const FD&)=delete;
  FD& operator=(const FD&)=delete;
  int get() const{return fd_;}
  void reset(int fd){if(fd_>=0)close(fd_);fd_=fd;}
};
inline GameDataError OpenError(int error){
  if(error==ENOENT)return GameDataError::Missing;
  if(error==ELOOP||error==ENOTDIR)return GameDataError::Unsafe;
  return GameDataError::Read;
}
}
inline GameDataCheck ValidateGameData(const std::string& folder,const std::map<std::string,std::string>& hashes,int directory=AT_FDCWD){
  if(hashes.size()!=std::size(kRequiredGameInputs))return {GameDataError::Manifest,{},0};
  for(const char* name:kRequiredGameInputs){
    auto found=hashes.find(name);
    if(found==hashes.end()||found->second.size()!=64||
       !std::all_of(found->second.begin(),found->second.end(),[](char c){return (c>='0'&&c<='9')||(c>='a'&&c<='f');}))
      return {GameDataError::Manifest,{},0};
  }
  using game_data_detail::FD;
  FD root(openat(directory,folder.c_str(),O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC));
  if(root.get()<0)return {GameDataError::Folder,{},errno};
  for(const auto& [name,expected]:hashes){
    // Open each component relative to held directory descriptors. Neither a
    // symlink nor a renamed ancestor can redirect a read outside this folder.
    FD parent(dup(root.get()));
    if(parent.get()<0)return {GameDataError::Read,name,errno};
    size_t component=0,slash;
    while((slash=name.find('/',component))!=std::string::npos){
      const std::string part=name.substr(component,slash-component);
      int next=openat(parent.get(),part.c_str(),O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC);
      if(next<0)return {game_data_detail::OpenError(errno),name,errno};
      parent.reset(next);component=slash+1;
    }
    FD input(openat(parent.get(),name.c_str()+component,O_RDONLY|O_NOFOLLOW|O_CLOEXEC|O_NONBLOCK));
    if(input.get()<0)return {game_data_detail::OpenError(errno),name,errno};
    struct stat info{};
    if(fstat(input.get(),&info)!=0)return {GameDataError::Read,name,errno};
    if(!S_ISREG(info.st_mode))return {GameDataError::Unsafe,name,0};
    fprintf(stderr,"ios-data: hashing %s bytes=%lld\n",name.c_str(),static_cast<long long>(info.st_size));
    CC_SHA256_CTX context;CC_SHA256_Init(&context);
    std::array<unsigned char,65536> buffer;
    for(;;){
      ssize_t count=read(input.get(),buffer.data(),buffer.size());
      if(count<0){if(errno==EINTR)continue;return {GameDataError::Read,name,errno};}
      if(!count)break;
      CC_SHA256_Update(&context,buffer.data(),static_cast<CC_LONG>(count));
    }
    unsigned char digest[CC_SHA256_DIGEST_LENGTH];CC_SHA256_Final(digest,&context);
    static constexpr char hex[]="0123456789abcdef";
    std::string actual;actual.reserve(64);
    for(unsigned char byte:digest){actual+=hex[byte>>4];actual+=hex[byte&15];}
    fprintf(stderr,"ios-data: hashed %s match=%d\n",name.c_str(),actual==expected);
    if(actual!=expected)return {GameDataError::Hash,name,0};
  }
  return {};
}
}
