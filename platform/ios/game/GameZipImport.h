#pragma once
// Bounded ZIP32 reader. Central directory sizes support streaming writers/data
// descriptors. No archive-controlled paths are passed to an extraction library.
#include "GameDataFiles.h"
#include <filesystem>
#include <fstream>
#include <functional>
#include <set>
#include <array>
#include <vector>
#include <algorithm>
#include <zlib.h>
#include <sys/statvfs.h>
namespace refrozen::ios {
struct ZipImportResult {std::string error;uint64_t bytes=0;explicit operator bool()const{return error.empty();}};
inline ZipImportResult ExtractGameZip(const std::string& path,const std::string& destination,uint64_t limit,const std::function<bool(uint64_t)>& progress={},bool gameFilesOnly=false,bool mapsOnly=false,bool campaignsOnly=false){
 namespace fs=std::filesystem;ZipImportResult r;
 auto fail=[&](const char* e){r.error=e;return r;};
 try {
 std::ifstream in(path,std::ios::binary|std::ios::ate);if(!in)return fail("Cannot open ZIP");
 auto end=in.tellg();if(end<22)return fail("Truncated ZIP");uint64_t size=uint64_t(end);
 auto read=[&](uint64_t at,void* p,size_t n){if(at>size||n>size-at)return false;in.clear();in.seekg(at);return bool(in.read((char*)p,n));};
 auto u16=[](const unsigned char*p){return uint32_t(p[0])|(uint32_t(p[1])<<8);};
 auto u32=[](const unsigned char*p){return uint32_t(p[0])|(uint32_t(p[1])<<8)|(uint32_t(p[2])<<16)|(uint32_t(p[3])<<24);};
 std::vector<unsigned char> tail(std::min<uint64_t>(size,65557));if(!read(size-tail.size(),tail.data(),tail.size()))return fail("ZIP read failed");
 int64_t e=-1;for(int64_t i=tail.size()-22;i>=0;--i)if(u32(&tail[i])==0x06054b50&&i+22+u16(&tail[i+20])==int64_t(tail.size())){e=i;break;}
 if(e<0)return fail("Missing ZIP directory");auto* p=&tail[e];
 uint32_t count=u16(p+10),dirSize=u32(p+12),dir=u32(p+16);
 if(u16(p+4)||u16(p+6)||u16(p+8)!=count||count==65535||dir==UINT32_MAX||dirSize==UINT32_MAX)return fail("ZIP64 and split archives are unsupported");
 if(!count||count>20000||uint64_t(dir)+dirSize!=size-tail.size()+e)return fail("Invalid ZIP directory bounds");
 struct Item{std::string name,output;uint32_t packed,plain,crc,offset;uint16_t method,flags;bool directory;};std::vector<Item> items;std::set<std::string> names;uint64_t total=0,pos=dir;
 for(uint32_t i=0;i<count;++i){
  std::array<unsigned char,46> h{};if(!read(pos,h.data(),h.size())||u32(h.data())!=0x02014b50)return fail("Invalid ZIP entry");
  auto* q=h.data();uint32_t n=u16(q+28),extra=u16(q+30),comment=u16(q+32);if(!n||n>1024||pos+46+n+extra+comment>uint64_t(dir)+dirSize)return fail("Invalid ZIP name");
  std::string name(n,'\0');if(!read(pos+46,name.data(),n))return fail("ZIP name read failed");pos+=46+n+extra+comment;
  bool directory=name.back()=='/';if(directory)name.pop_back();
  if(name.empty()||name.front()=='/'||name.find('\\')!=name.npos||name.find(':')!=name.npos||name.find('\0')!=name.npos||name.find("//")!=name.npos)return fail("Unsafe ZIP path");
  for(const auto& part:fs::path(name))if(part==".."||part=="."||part.empty())return fail("Unsafe ZIP path");
  std::string folded=name;std::transform(folded.begin(),folded.end(),folded.begin(),[](unsigned char c){return c>='A'&&c<='Z'?c+32:c;});if(!names.insert(folded).second)return fail("Duplicate ZIP path");
  uint32_t mode=u32(q+38)>>16,flags=u16(q+8),method=u16(q+10),plain=u32(q+24),packed=u32(q+20);
  if((mode&0170000)==0120000||((mode&0170000)&&((mode&0170000)!=0100000)&&((mode&0170000)!=0040000)))return fail("ZIP links and special files are unsupported");
  if((flags&~uint32_t(0x808|6))||(method!=0&&method!=8)||plain==UINT32_MAX||packed==UINT32_MAX||u16(q+34))return fail("Unsupported ZIP encoding or encryption");
  if(directory&&(plain||packed))return fail("Invalid ZIP directory payload");
  items.push_back({name,name,packed,plain,u32(q+16),u32(q+42),uint16_t(method),uint16_t(flags),directory});
 }
 if(pos!=uint64_t(dir)+dirSize)return fail("ZIP directory size mismatch");
 // Validate archive paths/encodings for every entry above, but only inflate
 // runtime inputs and maps. Excluded files consume no staging/output budget.
 if(gameFilesOnly){
  auto fold=[](std::string value){for(char& c:value)if(c>='A'&&c<='Z')c+=32;return value;};
  auto visible=[](const std::string& name){for(const auto& c:fs::path(name))if(c.string().starts_with(".")||c=="__MACOSX")return false;return true;};
  std::string root;size_t depth=SIZE_MAX;bool found=false,ambiguous=false;
  for(const auto& item:items){
   if(item.directory||!visible(item.name)||fold(fs::path(item.name).filename().string())!="war3.exe")continue;
   auto parent=fs::path(item.name).parent_path();size_t d=std::distance(parent.begin(),parent.end());
   if(d<depth){root=parent.empty()?"":parent.generic_string()+"/";depth=d;found=true;ambiguous=false;}
   else if(d==depth)ambiguous=true;
  }
  if(!found)return fail("Missing game root (war3.exe)");
  if(ambiguous)return fail("Multiple game roots; select one installation");
  std::vector<Item> selected;
  for(auto item:items){
   if(item.directory||!visible(item.name)||!item.name.starts_with(root))continue;
   std::string relative=item.name.substr(root.size()),lower=fold(relative);bool core=false;
   for(const char* required:kRequiredGameInputs)if(lower==fold(required)){
    item.output=root+required;core=true;break;
   }
   if(!core){
    auto extension=fold(fs::path(relative).extension().string());
    if(!lower.starts_with("maps/")||(extension!=".w3m"&&extension!=".w3x"))continue;
    item.output=root+"Maps/"+relative.substr(5);
   }
   selected.push_back(std::move(item));
  }
  items=std::move(selected);
 }
 if(mapsOnly||campaignsOnly){
  std::vector<Item> selected;
  for(const auto& item:items){
   if(item.directory)continue;
   bool hidden=false;for(const auto& part:fs::path(item.name))if(part.string().starts_with(".")||part=="__MACOSX")hidden=true;
   auto extension=fs::path(item.name).extension().string();for(char& c:extension)if(c>='A'&&c<='Z')c+=32;
   if(!hidden&&(campaignsOnly?extension==".w3n":(extension==".w3m"||extension==".w3x")))selected.push_back(item);
  }
  if(selected.empty())return fail(campaignsOnly?"No .w3n campaigns found":"No .w3m or .w3x maps found");
  if(selected.size()>512)return fail("Too many maps in one import");
  items=std::move(selected);
 }
 for(const auto& item:items){if(item.plain>limit-total)return fail("ZIP exceeds import size limit");total+=item.plain;}
 std::error_code ec;if(!fs::create_directory(destination,ec))return fail("ZIP destination must be new");
 struct statvfs disk{};if(statvfs(destination.c_str(),&disk)||uint64_t(disk.f_bavail)*disk.f_frsize<total+512*1024*1024ULL)return fail("Insufficient space for ZIP extraction");
 std::array<unsigned char,65536> input{},output{};
 for(const auto& item:items){
  if(progress&&!progress(r.bytes))return fail("ZIP import cancelled");
  std::array<unsigned char,30> h{};if(!read(item.offset,h.data(),h.size())||u32(h.data())!=0x04034b50||u16(h.data()+8)!=item.method||u16(h.data()+6)!=item.flags)return fail("ZIP local header mismatch");
  uint32_t localName=u16(h.data()+26);std::string name(localName,'\0');if(!read(uint64_t(item.offset)+30,name.data(),localName)||name!=(item.name+(item.directory?"/":"")))return fail("ZIP local name mismatch");
  uint64_t at=uint64_t(item.offset)+30+localName+u16(h.data()+28);if(at>dir||item.packed>dir-at)return fail("ZIP data bounds invalid");
  auto target=fs::path(destination)/item.output;if(item.directory){fs::create_directories(target);continue;}fs::create_directories(target.parent_path());
  if(fs::exists(target))return fail("ZIP output path already exists");
  std::ofstream out(target,std::ios::binary);if(!out)return fail("Cannot create extracted file");
  z_stream z{};bool compressed=item.method==8;if(compressed&&inflateInit2(&z,-MAX_WBITS)!=Z_OK)return fail("Cannot initialize ZIP decoder");
  struct Cleanup{z_stream* z;bool active;~Cleanup(){if(active)inflateEnd(z);}}cleanup{&z,compressed};
  uint64_t written=0,remaining=item.packed;uLong crc=crc32(0,nullptr,0);int status=Z_OK;
  while(remaining){size_t n=std::min<uint64_t>(remaining,input.size());if(!read(at,input.data(),n))return fail("ZIP payload truncated");at+=n;remaining-=n;
   z.next_in=input.data();z.avail_in=unsigned(n);
   do{size_t produced=n;if(compressed){z.next_out=output.data();z.avail_out=output.size();status=inflate(&z,Z_NO_FLUSH);produced=output.size()-z.avail_out;if(status==Z_BUF_ERROR&&!z.avail_in&&!produced)break;if(status!=Z_OK&&status!=Z_STREAM_END)return fail("ZIP deflate invalid");}
    auto* bytes=compressed?output.data():input.data();if(produced>item.plain-written)return fail("ZIP expanded size mismatch");out.write((char*)bytes,produced);if(!out)return fail("ZIP output write failed");crc=crc32(crc,bytes,unsigned(produced));written+=produced;r.bytes+=produced;
    if(progress&&!progress(r.bytes))return fail("ZIP import cancelled");
   }while(compressed&&status!=Z_STREAM_END&&(z.avail_in||z.avail_out==0));
   if(compressed&&status==Z_STREAM_END&&(remaining||z.avail_in))return fail("ZIP trailing compressed data");
  }
  out.close();if(!out)return fail("ZIP output flush failed");
  if(written!=item.plain||crc!=item.crc||(compressed&&status!=Z_STREAM_END))return fail("ZIP checksum or size mismatch");
 }
 }catch(const std::exception&){return fail("ZIP filesystem operation failed");}
 return r;
}
}
