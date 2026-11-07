#pragma once
#include "GameDataPrepare.h"
#include "GameDataMaps.h"
#include "GameDataImport.h"
#include <sys/statvfs.h>

namespace refrozen::ios {
enum class GameTransactionError { None,Prepare,Maps,Capacity,Cancelled,Activation };
struct GameTransactionResult {
  GameTransactionError error=GameTransactionError::None;
  GamePrepareResult preparation;
  GameMapsResult maps;
  GameImportResult activation;
  int systemError=0;
  explicit operator bool() const{return error==GameTransactionError::None;}
};
// Pre-start, serial worker only. Private parent must be App-owned. Failure
// retains candidate for diagnosis; only success may change Documents/Game.
// Reserve is an initial statvfs estimate, not a promise against competing writes.
inline GameTransactionResult ImportGameData(const std::string& source,
    const std::string& privateParent,const std::string& candidate,
    const std::string& documents,const std::map<std::string,std::string>& hashes,
    uint64_t maxBytes,uint64_t reserveBytes,
    const std::function<bool(uint64_t)>& progress={}){
  GameTransactionResult result;
  struct statvfs space{};
  if(privateParent.find('\0')!=std::string::npos){result.error=GameTransactionError::Capacity;result.systemError=EINVAL;return result;}
  if(statvfs(privateParent.c_str(),&space)!=0){
    result.error=GameTransactionError::Capacity;result.systemError=errno;return result;
  }
  const uint64_t unit=space.f_frsize?space.f_frsize:space.f_bsize;
  const uint64_t blocks=space.f_bavail;
  const uint64_t available=unit&&blocks>UINT64_MAX/unit?UINT64_MAX:blocks*unit;
  if(available<=reserveBytes){result.error=GameTransactionError::Capacity;result.systemError=ENOSPC;return result;}
  const uint64_t budget=std::min(maxBytes,available-reserveBytes);
  result.preparation=PrepareGameData(source,privateParent,candidate,hashes,budget,progress);
  if(!result.preparation){
    result.error=result.preparation.error==GamePrepareError::Cancelled?GameTransactionError::Cancelled:GameTransactionError::Prepare;
    result.systemError=result.preparation.systemError;return result;
  }
  const uint64_t coreBytes=result.preparation.copied;
  result.maps=PrepareGameMaps(source,privateParent+"/"+candidate,budget-coreBytes,
    [&](uint64_t bytes){return !progress||progress(coreBytes+bytes);});
  if(!result.maps){
    result.error=result.maps.error==GameMapsError::Cancelled?GameTransactionError::Cancelled:GameTransactionError::Maps;
    result.systemError=result.maps.systemError;return result;
  }
  // Last cancellable boundary. Once atomic commit starts it must finish and its
  // actual result must be reported even if a later cancellation arrives.
  if(progress&&!progress(coreBytes+result.maps.copied)){result.error=GameTransactionError::Cancelled;return result;}
  result.activation=ActivateGameData(privateParent,candidate,"Game",hashes,documents);
  if(!result.activation){result.error=GameTransactionError::Activation;result.systemError=result.activation.systemError;}
  return result;
}
}
