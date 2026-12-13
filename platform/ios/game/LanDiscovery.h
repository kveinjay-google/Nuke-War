#pragma once
#import <Foundation/Foundation.h>
#include "runtime/hle/lan_peers.h"
#include <cstdio>

// Bonjour discovers endpoints only. The original guest still discovers rooms,
// validates versions/maps, joins and runs the complete network game protocol.
@interface RFLanDiscovery : NSObject <NSNetServiceBrowserDelegate, NSNetServiceDelegate>
@property(nonatomic,strong) NSNetService* advertisement;
@property(nonatomic,strong) NSNetServiceBrowser* browser;
@property(nonatomic,strong) NSMutableArray<NSNetService*>* services;
@property(nonatomic,strong) NSMutableDictionary<NSString*,NSString*>* addresses;
- (void)start;
- (void)stop;
@end
@implementation RFLanDiscovery
- (NSString*)key:(NSNetService*)service {
  return [NSString stringWithFormat:@"%@/%@/%@",service.domain,service.type,service.name];
}
- (void)refresh {
  NSMutableArray* peers=[NSMutableArray array];
  for(NSString* key in [[self.addresses allKeys] sortedArrayUsingSelector:@selector(compare:)]) {
    for(NSString* address in [self.addresses[key] componentsSeparatedByString:@","])
      if(address.length && ![peers containsObject:address] && peers.count<16) [peers addObject:address];
  }
  NSString* text=[peers componentsJoinedByString:@","];
  if(recomp::hle::SetDiscoveredLanPeers(text.UTF8String))
    std::fprintf(stderr,"lan-discovery: peers=%s\n",text.UTF8String);
}
- (void)start {
  NSAssert(NSThread.isMainThread,@"LAN discovery requires the main run loop");
  if(self.browser)return;
  self.services=[NSMutableArray array];self.addresses=[NSMutableDictionary dictionary];
  self.advertisement=[[NSNetService alloc] initWithDomain:@"local." type:@"_nukewar126._udp." name:NSUUID.UUID.UUIDString port:6112];
  self.advertisement.delegate=self;
  [self.advertisement publish]; // No ListenForConnections: the guest owns 6112.
  self.browser=[NSNetServiceBrowser new];self.browser.delegate=self;
  [self.browser searchForServicesOfType:@"_nukewar126._udp." inDomain:@"local."];
  std::fprintf(stderr,"lan-discovery: started Bonjour endpoint discovery\n");
}
- (void)stop {
  self.browser.delegate=nil;[self.browser stop];self.browser=nil;
  self.advertisement.delegate=nil;[self.advertisement stop];self.advertisement=nil;
  for(NSNetService* service in self.services){service.delegate=nil;[service stop];}
  [self.services removeAllObjects];[self.addresses removeAllObjects];[self refresh];
}
- (void)netServiceBrowser:(NSNetServiceBrowser*)browser didFindService:(NSNetService*)service moreComing:(BOOL)more {
  (void)browser;(void)more;
  if([service.name isEqualToString:self.advertisement.name] || self.services.count>=16)return;
  for(NSNetService* known in self.services)if([[self key:known] isEqualToString:[self key:service]])return;
  [self.services addObject:service];service.delegate=self;[service resolveWithTimeout:8];
}
- (void)netServiceBrowser:(NSNetServiceBrowser*)browser didRemoveService:(NSNetService*)service moreComing:(BOOL)more {
  (void)browser;(void)more;
  NSString* key=[self key:service];
  for(NSNetService* known in [self.services copy])if([[self key:known] isEqualToString:key]) {
    known.delegate=nil;[known stop];[self.services removeObject:known];
  }
  [self.addresses removeObjectForKey:key];[self refresh];
}
- (void)netServiceDidResolveAddress:(NSNetService*)service {
  if(![self.services containsObject:service])return;
  NSMutableArray* peers=[NSMutableArray array];
  for(NSData* data in service.addresses) {
    if(data.length<sizeof(sockaddr_in))continue;
    const sockaddr_in* address=(const sockaddr_in*)data.bytes;
    if(address->sin_family!=AF_INET || ntohs(address->sin_port)!=6112)continue;
    char text[INET_ADDRSTRLEN]{};
    if(!inet_ntop(AF_INET,&address->sin_addr,text,sizeof(text)))continue;
    std::vector<uint32_t> parsed;
    if(!recomp::hle::ParseLanPeers(text,parsed) || parsed.empty() || (ntohl(parsed.front())>>24)==127)continue;
    if(![peers containsObject:@(text)] && peers.count<16)[peers addObject:@(text)];
  }
  self.addresses[[self key:service]]=[peers componentsJoinedByString:@","];[self refresh];
}
- (void)netService:(NSNetService*)service didNotResolve:(NSDictionary<NSString*,NSNumber*>*)error {
  [self.addresses removeObjectForKey:[self key:service]];[self refresh];
  std::fprintf(stderr,"lan-discovery: resolve error=%ld\n",(long)[error[NSNetServicesErrorCode] integerValue]);
}
- (void)netService:(NSNetService*)service didNotPublish:(NSDictionary<NSString*,NSNumber*>*)error {
  (void)service;std::fprintf(stderr,"lan-discovery: publish error=%ld\n",(long)[error[NSNetServicesErrorCode] integerValue]);
}
- (void)netServiceBrowser:(NSNetServiceBrowser*)browser didNotSearch:(NSDictionary<NSString*,NSNumber*>*)error {
  (void)browser;std::fprintf(stderr,"lan-discovery: browse error=%ld\n",(long)[error[NSNetServicesErrorCode] integerValue]);
}
@end
