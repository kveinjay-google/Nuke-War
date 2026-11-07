#pragma once
#include "GameZipImport.h"
#include "GameDataMaps.h"
namespace refrozen::ios {
struct StandaloneMapsResult {
  std::string error;
  uint64_t bytes=0;
  std::vector<ImportedMap> files;
  explicit operator bool()const{return error.empty();}
};
// Checks the native map/MPQ envelope only. Map scripts, game-version support
// and playability remain the game's responsibility; no map contents execute here.
inline bool HasMapEnvelope(const std::filesystem::path& path) {
  std::ifstream in(path,std::ios::binary|std::ios::ate);auto length=in.tellg();
  if(length<32)return false;
  std::array<unsigned char,32> h{};
  in.seekg(0);if(!in.read((char*)h.data(),h.size()))return false;
  uint64_t offset=0;
  if(std::memcmp(h.data(),"HM3W",4)==0){offset=512;if(length<544)return false;in.seekg(512);if(!in.read((char*)h.data(),h.size()))return false;}
  if(std::memcmp(h.data(),"MPQ\x1a",4)!=0)return false;
  auto u32=[](const unsigned char* p){return uint32_t(p[0])|(uint32_t(p[1])<<8)|(uint32_t(p[2])<<16)|(uint32_t(p[3])<<24);};
  uint32_t header=u32(h.data()+4),archive=u32(h.data()+8);
  return header>=32&&header<=uint64_t(length)-offset&&archive>=header&&archive<=uint64_t(length)-offset;
}
// Pre-launch serial worker only. Both directories are App-owned, on one volume.
// A batch is published with one exclusive rename; no existing map is replaced.
inline StandaloneMapsResult ImportStandaloneMaps(const std::string& source,const std::string& privateParent,
    const std::string& game,const std::string& batch,uint64_t limit,
    const std::function<bool(uint64_t)>& progress={}) {
  namespace fs=std::filesystem;StandaloneMapsResult result;
  auto fail=[&](const std::string& message){result.error=message;return result;};
  if(batch.empty()||batch.size()>80||batch=="."||batch==".."||batch.find_first_not_of("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_")!=batch.npos||source.find('\0')!=source.npos)return fail("Invalid map import path");
  fs::path work=fs::path(privateParent)/("maps-"+batch),payload=work/"payload";
  try {
    if(!fs::is_regular_file(fs::symlink_status(source)))return fail("Choose a regular map file or ZIP");
    if(!fs::create_directory(work))return fail("Map staging folder already exists");
    struct Cleanup {fs::path path;~Cleanup(){std::error_code ec;fs::remove_all(path,ec);}} cleanup{work};
    auto cancelled=[&](uint64_t bytes){result.bytes=bytes;return !progress||progress(bytes);};
    if(!cancelled(0))return fail("Map import cancelled");
    std::string extension=fs::path(source).extension().string();for(char& c:extension)if(c>='A'&&c<='Z')c+=32;
    if(extension==".zip"){
      auto extracted=ExtractGameZip(source,payload.string(),limit,cancelled,false,true);
      if(!extracted)return fail(extracted.error);result.bytes=extracted.bytes;
    }else{
      if(!game_maps_detail::MapExtension(source))return fail("Choose a .w3m, .w3x or ZIP file");
      fs::create_directory(payload);
      using game_data_detail::FD;
      FD input(open(source.c_str(),O_RDONLY|O_NOFOLLOW|O_NONBLOCK|O_CLOEXEC));
      struct stat st{};if(input.get()<0||fstat(input.get(),&st)||!S_ISREG(st.st_mode))return fail("Cannot read map file");
      if(st.st_size<32||uint64_t(st.st_size)>limit)return fail("Map exceeds import size limit or is truncated");
      std::ofstream out(payload/fs::path(source).filename(),std::ios::binary);if(!out)return fail("Cannot stage map");
      std::array<char,65536> buffer;
      for(;;){if(!cancelled(result.bytes))return fail("Map import cancelled");ssize_t n=read(input.get(),buffer.data(),buffer.size());if(n<0){if(errno==EINTR)continue;return fail("Map read failed");}if(!n)break;
        if(uint64_t(n)>limit-result.bytes)return fail("Map exceeds import size limit");out.write(buffer.data(),n);if(!out)return fail("Insufficient space or map write failure");result.bytes+=n;
      }
      out.close();if(!out)return fail("Map write failed");
    }
    unsigned entries=0;
    for(const auto& file:fs::recursive_directory_iterator(payload)){
      if(++entries>4096)return fail("Too many map entries");
      if(!cancelled(result.bytes))return fail("Map import cancelled");
      auto relative=fs::relative(file.path(),payload);if(std::distance(relative.begin(),relative.end())>8)return fail("Map folder nesting too deep");
      if(file.is_directory())continue;
      if(!fs::is_regular_file(file.symlink_status())||!game_maps_detail::MapExtension(file.path().string())||!HasMapEnvelope(file.path()))return fail("Invalid or incomplete Warcraft III map");
      if(result.files.size()>=512)return fail("Too many maps in one import");
      CC_SHA256_CTX hash;CC_SHA256_Init(&hash);std::ifstream input(file.path(),std::ios::binary);std::array<char,65536> buffer;
      while(input){input.read(buffer.data(),buffer.size());CC_SHA256_Update(&hash,buffer.data(),CC_LONG(input.gcount()));if(!cancelled(result.bytes))return fail("Map import cancelled");}
      if(!input.eof())return fail("Map validation read failed");
      unsigned char digest[32];CC_SHA256_Final(digest,&hash);std::string hex;constexpr char digits[]="0123456789abcdef";for(auto b:digest){hex+=digits[b>>4];hex+=digits[b&15];}
      result.files.push_back({"Maps/Download/"+batch+"/"+relative.generic_string(),hex});
    }
    if(result.files.empty())return fail("No .w3m or .w3x maps found");
    if(!cancelled(result.bytes))return fail("Map import cancelled");
    using game_data_detail::FD;
    FD gameFD(open(game.c_str(),O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC));if(gameFD.get()<0)return fail("Import game resources first");
    if(mkdirat(gameFD.get(),"Maps",0700)&&errno!=EEXIST)return fail("Cannot create Maps folder");
    FD maps(openat(gameFD.get(),"Maps",O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC));if(maps.get()<0)return fail("Cannot access Maps folder");
    if(mkdirat(maps.get(),"Download",0700)&&errno!=EEXIST)return fail("Cannot create Download folder");
    FD downloads(openat(maps.get(),"Download",O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC));if(downloads.get()<0)return fail("Cannot access Download folder");
    if(renameatx_np(AT_FDCWD,payload.c_str(),downloads.get(),batch.c_str(),RENAME_EXCL))return fail("Cannot activate maps: space, existing import or filesystem error");
    fsync(downloads.get());return result;
  }catch(const fs::filesystem_error& e){return fail("Map filesystem error: "+e.code().message());}
}
}
