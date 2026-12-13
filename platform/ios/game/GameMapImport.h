#pragma once
#include "GameZipImport.h"
#include "GameDataMaps.h"
#include "GameMapCompatibility.h"
namespace refrozen::ios {
struct StandaloneMapsResult {
  std::string error;
  uint64_t bytes=0;
  size_t duplicates=0;
  size_t normalized=0;
  MapIssue issue=MapIssue::None;
  std::string issueFile;
  std::vector<ImportedMap> files;
  explicit operator bool()const{return error.empty();}
};
namespace game_maps_detail {
inline std::string StandaloneMapHash(int fd,const std::function<bool()>& keepGoing) {
  CC_SHA256_CTX hash;
  CC_SHA256_Init(&hash);
  std::array<unsigned char,65536> buffer;
  while(keepGoing()){
    ssize_t count=read(fd,buffer.data(),buffer.size());
    if(count<0){if(errno==EINTR)continue;return {};}
    if(count==0){
      unsigned char digest[CC_SHA256_DIGEST_LENGTH];
      CC_SHA256_Final(digest,&hash);
      std::string hex;
      constexpr char digits[]="0123456789abcdef";
      for(auto byte:digest){hex+=digits[byte>>4];hex+=digits[byte&15];}
      return hex;
    }
    CC_SHA256_Update(&hash,buffer.data(),static_cast<CC_LONG>(count));
  }
  return {};
}
inline std::string StandaloneMapName(const std::filesystem::path& original,
    const std::string& hash,unsigned suffix) {
  const std::string tail=suffix==1?"":"-"+std::to_string(suffix);
  std::string extension=original.extension().string();
  const std::string name=original.stem().string()+tail+extension;
  // Publication policy, not a claim about a particular guest buffer: keep the
  // basename within the tested 32-byte hash-name envelope, including suffixes.
  // Internal map/campaign titles and bytes are unaffected. Keep Android in sync.
  const bool ascii=name.find_first_not_of("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-")==std::string::npos;
  if(ascii&&name.size()<=32)return name;
  for(char& c:extension)if(c>='A'&&c<='Z')c+=32;
  return "map-"+hash.substr(0,24-tail.size())+tail+extension;
}
}
// Pre-launch serial worker only. Validate all inputs before publishing any map.
inline StandaloneMapsResult ImportStandaloneMaps(const std::string& source,const std::string& privateParent,
    const std::string& game,const std::string& batch,uint64_t limit,
    const std::function<bool(uint64_t)>& progress={},bool campaigns=false) {
  const std::string prefix=campaigns?"Campaigns/":"Maps/Download/";
  auto accepted=[&](const std::string& path){auto ext=std::filesystem::path(path).extension().string();for(char& c:ext)if(c>='A'&&c<='Z')c+=32;return campaigns?ext==".w3n":game_maps_detail::MapExtension(path);};
  namespace fs=std::filesystem;StandaloneMapsResult result;
  auto fail=[&](const std::string& message){result.error=message;result.files.clear();result.duplicates=0;result.normalized=0;return result;};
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
      auto extracted=ExtractGameZip(source,payload.string(),limit,cancelled,false,!campaigns,campaigns);
      if(!extracted)return fail(extracted.error);result.bytes=extracted.bytes;
    }else{
      if(!accepted(source))return fail(campaigns?"Choose a .w3n or ZIP file":"Choose a .w3m, .w3x or ZIP file");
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
    using game_data_detail::FD;
    struct StagedMap {fs::path path;std::string hash;off_t size;};
    std::vector<StagedMap> staged;
    unsigned entries=0;
    auto keepGoing=[&]{return cancelled(result.bytes);};
    for(const auto& file:fs::recursive_directory_iterator(payload)){
      if(++entries>4096)return fail("Too many map entries");
      if(!keepGoing())return fail("Map import cancelled");
      auto relative=fs::relative(file.path(),payload);
      if(std::distance(relative.begin(),relative.end())>8)return fail("Map folder nesting too deep");
      if(file.is_directory())continue;
      if(!fs::is_regular_file(file.symlink_status())||!accepted(file.path().string()))return fail("Invalid map entry");
      if(staged.size()>=512)return fail("Too many maps in one import");
      bool normalized=false;
      result.issue=game_maps_detail::ProcessStandaloneMap(file.path(),work/"normalized.tmp",keepGoing,normalized);
      if(result.issue!=MapIssue::None){
        result.issueFile=file.path().filename().string();
        switch(result.issue){
          case MapIssue::Envelope: return fail("Invalid, incomplete or unsupported Warcraft III map container");
          case MapIssue::NewMapInfo: return fail("Map uses a newer map information format");
          case MapIssue::NewTerrain: return fail("Map uses a newer terrain format");
          case MapIssue::LuaOnly: return fail("Map requires Lua, which Warcraft III 1.26a does not support");
          case MapIssue::Staging: return fail("Cannot write normalized map");
          case MapIssue::Cancelled: return fail("Map import cancelled");
          case MapIssue::None: break;
        }
      }
      if(campaigns){
        // Campaign metadata must be present and readable; a renamed map is not a campaign.
        // Reject unbounded/protected table layouts before StormLib allocates tables.
        std::ifstream campaign(file.path(),std::ios::binary|std::ios::ate);
        auto length=campaign.tellg();std::array<unsigned char,32> header{};
        campaign.seekg(0);campaign.read(reinterpret_cast<char*>(header.data()),header.size());
        uint64_t offset=std::memcmp(header.data(),"HM3W",4)==0?512:0;
        if(offset){campaign.seekg(offset);campaign.read(reinterpret_cast<char*>(header.data()),header.size());}
        uint32_t size=game_maps_detail::MapU32(header.data()+8),hash=game_maps_detail::MapU32(header.data()+16),blocks=game_maps_detail::MapU32(header.data()+20),nh=game_maps_detail::MapU32(header.data()+24),nb=game_maps_detail::MapU32(header.data()+28);
        if(!campaign||length<0||std::memcmp(header.data(),"MPQ\x1a",4)||header[12]||header[13]||header[14]==0||header[14]>7||header[15]||
           size>uint64_t(length)-offset||!nh||nh>65536||(nh&(nh-1))||nb>65536||hash>size||blocks>size||uint64_t(nh)*16>size-hash||uint64_t(nb)*16>size-blocks)
          return fail("Invalid or unsupported classic campaign archive tables");
        struct Archive {HANDLE h=nullptr;~Archive(){if(h)SFileCloseArchive(h);}} archive;
        struct Member {HANDLE h=nullptr;~Member(){if(h)SFileCloseFile(h);}} member;
        unsigned char version[4]{};DWORD read=0;
        if(!SFileOpenArchive(file.path().c_str(),0,MPQ_OPEN_READ_ONLY|MPQ_OPEN_NO_LISTFILE|MPQ_OPEN_NO_ATTRIBUTES,&archive.h)||
           !SFileOpenFileEx(archive.h,"war3campaign.w3f",SFILE_OPEN_FROM_MPQ,&member.h)||
           SFileGetFileSize(member.h,nullptr)>1024*1024||
           !SFileReadFile(member.h,version,4,&read,nullptr)||read!=4||game_maps_detail::MapU32(version)!=1)
          return fail("Invalid campaign metadata or unsupported campaign version (requires classic 1.26a)");
      }
      if(normalized)++result.normalized;
      FD input(open(file.path().c_str(),O_RDONLY|O_NOFOLLOW|O_NONBLOCK|O_CLOEXEC));
      struct stat status{};
      if(input.get()<0||fstat(input.get(),&status)||!S_ISREG(status.st_mode))return fail("Cannot read staged map");
      auto hash=game_maps_detail::StandaloneMapHash(input.get(),keepGoing);
      if(hash.empty())return fail(keepGoing()?"Map validation read failed":"Map import cancelled");
      staged.push_back({file.path(),std::move(hash),status.st_size});
    }
    if(staged.empty())return fail(campaigns?"No .w3n campaigns found":"No .w3m or .w3x maps found");
    std::sort(staged.begin(),staged.end(),[](const auto& left,const auto& right){return left.path<right.path;});
    if(!keepGoing())return fail("Map import cancelled");
    FD gameFD(open(game.c_str(),O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC));if(gameFD.get()<0)return fail("Import game resources first");
    if(mkdirat(gameFD.get(),campaigns?"Campaigns":"Maps",0700)&&errno!=EEXIST)return fail("Cannot create content folder");
    FD maps(openat(gameFD.get(),campaigns?"Campaigns":"Maps",O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC));if(maps.get()<0)return fail("Cannot access content folder");
    if(!campaigns&&mkdirat(maps.get(),"Download",0700)&&errno!=EEXIST)return fail("Cannot create Download folder");
    FD downloads(campaigns?dup(maps.get()):openat(maps.get(),"Download",O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC));if(downloads.get()<0)return fail("Cannot access import folder");
    // Each file is published exclusively. Roll back this import's additions on
    // an ordinary error or cancellation, leaving pre-existing maps in place.
    struct Publication {
      int directory;
      std::vector<std::string> names;
      bool complete=false;
      ~Publication(){
        if(complete)return;
        for(const auto& name:names)unlinkat(directory,name.c_str(),0);
        if(!names.empty())fsync(directory);
      }
    } publication{downloads.get(),{}};
    publication.names.reserve(staged.size());
    result.files.reserve(staged.size());
    for(const auto& map:staged){
      bool resolved=false;
      for(unsigned suffix=1;suffix<=4096;++suffix){
        if(!keepGoing())return fail("Map import cancelled");
        auto name=game_maps_detail::StandaloneMapName(map.path.filename(),map.hash,suffix);
        ImportedMap receipt{prefix+name,map.hash};
        if(renameatx_np(AT_FDCWD,map.path.c_str(),downloads.get(),name.c_str(),RENAME_EXCL)==0){
          publication.names.push_back(std::move(name));
          result.files.push_back(std::move(receipt));
          resolved=true;
          break;
        }
        if(errno!=EEXIST)return fail("Cannot activate map: space or filesystem error");
        FD existing(openat(downloads.get(),name.c_str(),O_RDONLY|O_NOFOLLOW|O_NONBLOCK|O_CLOEXEC));
        struct stat status{};
        if(existing.get()>=0&&fstat(existing.get(),&status)==0&&S_ISREG(status.st_mode)&&
           status.st_size==map.size&&game_maps_detail::StandaloneMapHash(existing.get(),keepGoing)==map.hash){
          ++result.duplicates;
          resolved=true;
          break;
        }
      }
      if(!resolved)return fail("Too many maps with the same filename");
    }
    if(!keepGoing())return fail("Map import cancelled");
    if(fsync(downloads.get()))return fail("Cannot save imported maps");
    publication.complete=true;
    return result;
  }catch(const fs::filesystem_error& e){return fail("Map filesystem error: "+e.code().message());}
}
}
