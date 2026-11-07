#pragma once
#import <Foundation/Foundation.h>
#include "runtime/hle/lan_peers.h"
#include <cstdlib>
inline NSString* const kRFLanPeersKey=@"NukeWar.LAN.IPv4Peers";
inline NSString* RFCanonicalLanPeers(id value) {
  if(![value isKindOfClass:NSString.class])return nil;
  NSString* text=(NSString*)value;
  if(text.length>1024||[text rangeOfString:[NSString stringWithCharacters:(unichar[]){0} length:1]].location!=NSNotFound)return nil;
  std::vector<uint32_t> peers;
  if(!recomp::hle::ParseLanPeers(text.UTF8String,peers))return nil;
  NSMutableArray<NSString*>* list=[NSMutableArray array];
  for(uint32_t peer:peers){in_addr address{peer};char buffer[INET_ADDRSTRLEN]{};if(!inet_ntop(AF_INET,&address,buffer,sizeof(buffer)))return nil;[list addObject:@(buffer)];}
  return [list componentsJoinedByString:@","];
}
inline NSString* RFStoredLanPeers(NSUserDefaults* defaults) {
  return RFCanonicalLanPeers([defaults objectForKey:kRFLanPeersKey])?:@"";
}
inline bool RFSaveLanPeers(NSUserDefaults* defaults,NSString* value) {
  NSString* canonical=RFCanonicalLanPeers(value);
  if(!canonical)return false;
  [defaults setObject:canonical forKey:kRFLanPeersKey];return true;
}
inline bool RFApplyLanPeers(NSUserDefaults* defaults) {
  NSString* peers=RFStoredLanPeers(defaults);
  if(peers.length)return ::setenv("REFROZEN_LAN_PEERS",peers.UTF8String,1)==0;
  return ::unsetenv("REFROZEN_LAN_PEERS")==0;
}
