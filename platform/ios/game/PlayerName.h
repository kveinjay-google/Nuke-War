#pragma once
#include <string>
#include <string_view>
#include <algorithm>
#include <optional>
#include <fstream>
#include <filesystem>
#include <cstdio>
namespace refrozen::ios {
inline constexpr const char* defaultPlayerName="Nuke Hour";
// The campaign profile and the custom-game userlocal value are independent.
// Upgrade only missing/blank and known shipped defaults, never a custom name.
inline std::optional<std::string> playerRegistry(const std::string& input){
 const std::string section="[hkcu\\software\\blizzard entertainment\\warcraft iii\\string]";
 std::string replacement="userlocal\t1\t";
 constexpr char hex[]="0123456789abcdef";
 for(unsigned char byte:std::string_view(defaultPlayerName)){
  replacement+=hex[byte>>4];
  replacement+=hex[byte&15];
 }
 replacement+="00\n";
 std::string output;bool inside=false,found=false;
 for(size_t pos=0;pos<input.size();){
  auto end=input.find('\n',pos);end=end==std::string::npos?input.size():end+1;
  auto line=input.substr(pos,end-pos);auto content=line;
  while(!content.empty()&&(content.back()=='\n'||content.back()=='\r'))content.pop_back();
  if(!content.empty()&&content.front()=='[')inside=content==section;
  if(inside&&content.starts_with("userlocal\t")){
   found=true;
   auto value=content.substr(10);
   if(value=="1\t00"||value=="1\t"||value=="1\t576f726c644564697400"||value=="1\t776f726c646564697400"||value=="1\t4e756b65486f757200")line=replacement;
  }
  output+=line;pos=end;
 }
 if(!found){if(!output.empty()&&output.back()!='\n')output+='\n';output+=section+'\n'+replacement;}
 if(output==input)return {};
 return output;
}
// Campaigns.w3p is an INI file. Preserve the other values and line endings.
inline std::optional<std::string> campaignPlayerName(const std::string& input){
 std::string output;
 bool campaign=false;
 std::string_view remaining(input);
 while(!remaining.empty()){
  const auto end=remaining.find('\n');
  auto line=remaining.substr(0,end==std::string_view::npos?remaining.size():end+1);
  remaining.remove_prefix(line.size());
  auto content=line;
  while(!content.empty()&&(content.back()=='\r'||content.back()=='\n'))content.remove_suffix(1);
  if(content.starts_with('['))campaign=content=="[Campaign1]";
  constexpr std::string_view prefix="PlayerName=";
  if(campaign&&content.starts_with(prefix)){
   const auto name=content.substr(prefix.size());
   if(name=="WorldEdit"||name=="worldedit"||name=="NukeHour"){
    output+=prefix;
    output+=defaultPlayerName;
    output+=line.substr(content.size());
    continue;
   }
  }
  output+=line;
 }
 if(output==input)return {};
 return output;
}

inline bool updatePlayerNameFile(const std::filesystem::path& file,
    std::optional<std::string> (*rewrite)(const std::string&)){
 std::error_code error;
 auto status=std::filesystem::symlink_status(file,error);
 if(error||!std::filesystem::is_regular_file(status))return false;
 auto size=std::filesystem::file_size(file,error);if(error||size>4*1024*1024)return false;
 std::ifstream in(file,std::ios::binary);if(!in)return false;
 std::string input((std::istreambuf_iterator<char>(in)),{});if(in.bad())return false;
 auto output=rewrite(input);if(!output)return false;
 auto temp=file;temp+=".nukehour.tmp";
 // An exclusive create also rejects a stale file or dangling symlink.
 auto* out=std::fopen(temp.c_str(),"wbx");
 if(!out)return false;
 const bool written=std::fwrite(output->data(),1,output->size(),out)==output->size();
 if(std::fclose(out)!=0||!written)return false;
 std::filesystem::rename(temp,file,error);
 return !error;
}

inline bool migratePlayerName(const std::filesystem::path& file){
 if(!updatePlayerNameFile(file,playerRegistry))return false;
 std::fprintf(stderr,"player-name: migrated legacy local-player default to %s\n",defaultPlayerName);
 return true;
}

inline void migrateCampaignPlayerNames(const std::filesystem::path& installOverlay){
 namespace fs=std::filesystem;
 std::error_code error;
 if(!fs::is_directory(fs::symlink_status(installOverlay,error)))return;
 const auto saves=installOverlay/"Save";
 if(!fs::is_directory(fs::symlink_status(saves,error)))return;
 for(fs::directory_iterator it(saves,error),end;!error&&it!=end;it.increment(error)){
  const auto name=it->path().filename().string();
  constexpr std::string_view prefix="Profile";
  if(!name.starts_with(prefix)||name.size()==prefix.size()||
     !std::all_of(name.begin()+prefix.size(),name.end(),[](char ch){return ch>='0'&&ch<='9';}))continue;
  std::error_code statusError;
  if(!fs::is_directory(it->symlink_status(statusError)))continue;
  if(updatePlayerNameFile(it->path()/"Campaigns.w3p",campaignPlayerName))
   std::fprintf(stderr,"player-name: migrated legacy campaign default to %s\n",defaultPlayerName);
 }
}
}
