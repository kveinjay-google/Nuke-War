#pragma once
#include <string>
#include <optional>
#include <fstream>
#include <filesystem>
#include <cstdio>
namespace refrozen::ios {
inline constexpr const char* defaultPlayerName="NukeHour";
// The campaign profile and the custom-game userlocal value are independent.
// Upgrade only missing/blank and known shipped defaults, never a custom name.
inline std::optional<std::string> playerRegistry(const std::string& input){
 const std::string section="[hkcu\\software\\blizzard entertainment\\warcraft iii\\string]";
 const std::string replacement="userlocal\t1\t4e756b65486f757200\n";
 std::string output;bool inside=false,found=false;
 for(size_t pos=0;pos<input.size();){
  auto end=input.find('\n',pos);end=end==std::string::npos?input.size():end+1;
  auto line=input.substr(pos,end-pos);auto content=line;
  while(!content.empty()&&(content.back()=='\n'||content.back()=='\r'))content.pop_back();
  if(!content.empty()&&content.front()=='[')inside=content==section;
  if(inside&&content.starts_with("userlocal\t")){
   found=true;
   auto value=content.substr(10);
   if(value=="1\t00"||value=="1\t"||value=="1\t576f726c644564697400"||value=="1\t776f726c646564697400"||value=="1\t4e756b6520486f757200")line=replacement;
  }
  output+=line;pos=end;
 }
 if(!found){if(!output.empty()&&output.back()!='\n')output+='\n';output+=section+'\n'+replacement;}
 if(output==input)return {};
 return output;
}
inline bool migratePlayerName(const std::filesystem::path& file){
 std::error_code error;
 auto status=std::filesystem::symlink_status(file,error);
 if(error||!std::filesystem::is_regular_file(status))return false;
 auto size=std::filesystem::file_size(file,error);if(error||size>4*1024*1024)return false;
 std::ifstream in(file,std::ios::binary);if(!in)return false;
 std::string input((std::istreambuf_iterator<char>(in)),{});if(in.bad())return false;
 auto output=playerRegistry(input);if(!output)return false;
 auto temp=file;temp+=".nukehour.tmp";
 // Startup runs before the runtime loads the registry or any guest threads.
 if(std::filesystem::exists(temp,error))return false;
 std::ofstream out(temp,std::ios::binary);out.write(output->data(),output->size());out.close();if(!out)return false;
 std::filesystem::rename(temp,file,error);
 if(error)return false;
 std::fprintf(stderr,"player-name: migrated legacy local-player default to NukeHour\n");return true;
}
}
