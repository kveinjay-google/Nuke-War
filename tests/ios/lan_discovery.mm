#import "LanDiscovery.h"
#include <cassert>
@interface RFTestService : NSNetService
@property(nonatomic,strong) NSArray<NSData*>* testAddresses;
@end
@implementation RFTestService
- (NSArray<NSData*>*)addresses{return self.testAddresses;}
- (void)resolveWithTimeout:(NSTimeInterval)timeout{(void)timeout;}
@end
static RFTestService* service(NSString* name, const char* ip) {
  RFTestService* s=[[RFTestService alloc]initWithDomain:@"local." type:@"_nukewar126._udp." name:name port:6112];
  sockaddr_in a{};a.sin_family=AF_INET;a.sin_port=htons(6112);inet_pton(AF_INET,ip,&a.sin_addr);
  s.testAddresses=@[[NSData dataWithBytes:&a length:sizeof(a)]];return s;
}
int main(){@autoreleasepool {
  RFLanDiscovery* d=[RFLanDiscovery new];
  d.services=[NSMutableArray array];d.addresses=[NSMutableDictionary dictionary];
  d.browser=[NSNetServiceBrowser new];
  d.advertisement=service(@"self","192.0.2.1");
  auto add=[&](NSNetService* s){[d netServiceBrowser:d.browser didFindService:s moreComing:NO];[d netServiceDidResolveAddress:s];};
  add(d.advertisement);assert(d.services.count==0);
  RFTestService* a=service(@"air","192.0.2.2");add(a);add(a);
  assert(d.services.count==1);assert(recomp::hle::DiscoveredLanPeers().size()==1);
  RFTestService* b=service(@"duo","192.0.2.2");add(b);
  assert(recomp::hle::DiscoveredLanPeers().size()==1);
  add(service(@"loopback","127.0.0.1"));assert(recomp::hle::DiscoveredLanPeers().size()==1);
  [d netServiceBrowser:d.browser didRemoveService:a moreComing:NO];assert(recomp::hle::DiscoveredLanPeers().size()==1);
  [d netServiceBrowser:d.browser didRemoveService:b moreComing:NO];assert(recomp::hle::DiscoveredLanPeers().empty());
  add(a);[d netService:a didNotResolve:@{NSNetServicesErrorCode:@(-72007)}];assert(recomp::hle::DiscoveredLanPeers().empty());
  add(b);[d stop];assert(recomp::hle::DiscoveredLanPeers().empty());assert(d.services.count==0);
  // A late asynchronous resolution after stop must not restore a stale peer.
  [d netServiceDidResolveAddress:b];assert(recomp::hle::DiscoveredLanPeers().empty());
  puts("Bonjour adapter callback lifecycle PASS");
}}
