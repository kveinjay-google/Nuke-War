#pragma once
#include "GameDataValidation.h"
#include <sys/stdio.h>

namespace refrozen::ios {
enum class GameImportError { None,Name,Parent,Validation,Active,Commit };
struct GameImportResult {
  GameImportError error=GameImportError::None;
  GameDataCheck validation;
  int systemError=0;
  bool previousRetained=false;
  explicit operator bool() const {return error==GameImportError::None;}
};
// Run only before guest startup. Candidate is a completed, private preparation
// directory, with no concurrent writer. Parents must be on the same filesystem.
// Success consumes candidate on first install; replacement atomically swaps it
// with active, retaining ALL old data under the candidate name. No deletion.
// Failure never deliberately renames/removes active. No non-atomic fallback.
inline GameImportResult ActivateGameData(const std::string& parent,
    const std::string& candidate,const std::string& active,
    const std::map<std::string,std::string>& hashes,const std::string& activeParent=""){
  auto leaf=[](const std::string& s){return !s.empty()&&s!="."&&s!=".."&&
    s.find('/')==std::string::npos&&s.find('\0')==std::string::npos;};
  if(!leaf(candidate)||!leaf(active)||candidate==active)
    return {GameImportError::Name,{},EINVAL,false};
  if(parent.empty()||parent.find('\0')!=std::string::npos||activeParent.find('\0')!=std::string::npos)
    return {GameImportError::Parent,{},EINVAL,false};
  game_data_detail::FD directory(open(parent.c_str(),O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC));
  if(directory.get()<0)return {GameImportError::Parent,{},errno,false};
  game_data_detail::FD destination(activeParent.empty()?dup(directory.get()):
    open(activeParent.c_str(),O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC));
  if(destination.get()<0)return {GameImportError::Parent,{},errno,false};
  struct stat before{},after{};
  if(fstatat(directory.get(),candidate.c_str(),&before,AT_SYMLINK_NOFOLLOW)!=0||!S_ISDIR(before.st_mode))
    return {GameImportError::Validation,{GameDataError::Folder,{},0},0,false};
  auto checked=ValidateGameData(candidate,hashes,directory.get());
  if(!checked)return {GameImportError::Validation,checked,checked.systemError,false};
  if(fstatat(directory.get(),candidate.c_str(),&after,AT_SYMLINK_NOFOLLOW)!=0||
     !S_ISDIR(after.st_mode)||before.st_dev!=after.st_dev||before.st_ino!=after.st_ino)
    return {GameImportError::Validation,{GameDataError::Folder,{},ESTALE},ESTALE,false};
  bool exists=false;struct stat old{};
  if(fstatat(destination.get(),active.c_str(),&old,AT_SYMLINK_NOFOLLOW)==0){
    if(!S_ISDIR(old.st_mode))return {GameImportError::Active,{},ENOTDIR,false};
    exists=true;
  }else if(errno!=ENOENT)return {GameImportError::Active,{},errno,false};
  unsigned flags=exists?RENAME_SWAP:RENAME_EXCL;
  if(renameatx_np(directory.get(),candidate.c_str(),destination.get(),active.c_str(),flags)!=0)
    return {GameImportError::Commit,{},errno,false};
  return {GameImportError::None,{},0,exists};
}
}
