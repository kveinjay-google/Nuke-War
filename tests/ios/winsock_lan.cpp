#include <cstdio>
#include <cstdlib>
#include <initializer_list>
using namespace recomp::hle;
static void check(bool value,const char* label) {
  std::printf("%s %s\n",value?"ok":"FAIL",label);std::fflush(stdout);
  if(!value)std::exit(1);
}
static uint32_t call(const char* name,std::initializer_list<uint32_t> args={}) {
  auto i=registry().find(name);check(i!=registry().end(),name);
  recomp::Ctx c{};std::copy(args.begin(),args.end(),c.args);return i->second(c);
}
static void address(uint32_t at,uint16_t port=0) {
  std::memset(GPtr(at),0,16);Wr16(at,2);Wr16(at+2,__builtin_bswap16(port));
  Wr32(at+4,0x0100007f);
}
int main() {
  std::vector<uint32_t> peers;
  check(ParseLanPeers(" 127.0.0.1,127.0.0.1 ",peers)&&peers.size()==1,"peer parser deduplicates");
  for(const auto* invalid:{"0.0.0.0","224.0.0.1","255.255.255.255","host.local","1.2.3.4,"})
    check(!ParseLanPeers(invalid,peers),"invalid IPv4 peers rejected before network access");
  std::string many;
  for(unsigned i=1;i<=17;++i){if(i>1)many+=',';many+="192.168.1."+std::to_string(i);}
  check(!ParseLanPeers(many.c_str(),peers),"peer count bounded at sixteen");
  auto longInput=std::string(1025,' ');
  check(!ParseLanPeers(longInput.c_str(),peers),"peer text bounded at 1024 bytes");
  check(registry().count("#23"),"LAN socket handler registered");
  check(call("#23",{2,2,17})==UINT32_MAX && call("#111")==10093,"startup required");
  check(call("#115",{0x0101,0x4000})==0,"Winsock 1.1 startup");
  check(Rd16(0x4000)==0x0101&&Rd16(0x4002)==0x0202,"Windows WSADATA version layout");
  check(call("#57",{0x7000,256})==0,"host name query");
  char actual[256]{};check(::gethostname(actual,sizeof(actual))==0&&std::strcmp(actual,static_cast<char*>(GPtr(0x7000)))==0,"real host name rather than localhost");
  // Microsoft gethostbyname: NULL and an empty string both name the local
  // host. Verify the returned name and real IPv4 NICs independently.
  std::vector<uint32_t> localAddresses;
  ifaddrs* interfaces=nullptr;
  check(::getifaddrs(&interfaces)==0,"enumerate actual local interfaces");
  for(auto* i=interfaces;i;i=i->ifa_next) {
    if(i->ifa_addr && i->ifa_addr->sa_family==AF_INET &&
       (i->ifa_flags&IFF_UP) && !(i->ifa_flags&IFF_LOOPBACK))
      localAddresses.push_back(reinterpret_cast<sockaddr_in*>(i->ifa_addr)->sin_addr.s_addr);
  }
  ::freeifaddrs(interfaces);PutStr(0x7100,"");
  for(auto input:{0u,0x7100u}) {
    auto local=call("#52",{input});
    check(local && std::strcmp(static_cast<char*>(GPtr(Rd32(local))),actual)==0 &&
          Rd16(local+8)==2 && Rd16(local+10)==4,
          input ? "empty host lookup resolves local name" : "NULL host lookup resolves local name");
    auto first=Rd32(Rd32(local+12));
    check(first && (localAddresses.empty() ||
          std::find(localAddresses.begin(),localAddresses.end(),Rd32(first))!=localAddresses.end()),
          "local lookup returns an actual interface address");
  }
  PutStr(0x7100,"127.0.0.2");auto resolved=call("#52",{0x7100});
  check(resolved&&Rd32(Rd32(Rd32(resolved+12)))==0x0200007f,"numeric host address is not fabricated loopback");
  PutStr(0x7100,"invalid host with spaces");
  check(call("#52",{0x7100})==0&&call("#111")==11001,"invalid host returns HOST_NOT_FOUND");
  const uint32_t a=call("#23",{2,2,17}),b=call("#23",{2,2,17});
  check(a!=UINT32_MAX && b!=UINT32_MAX && a!=b,"real UDP socket creation");
  check(call("#115",{0x0101,0x4000})==0&&call("#116")==0,"startup references preserve first caller");
  address(0x5000);check(call("#2",{b,0x5000,16})==0,"UDP loopback bind");
  Wr32(0x5100,16);check(call("#6",{b,0x5000,0x5100})==0&&Rd16(0x5000)==2&&Rd16(0x5002)!=0,"Windows sockaddr ABI");
  Wr32(0x5200,1);check(call("#12",{b,0x8004667e,0x5200})==0,"FIONBIO enabled");
  check(call("#17",{b,0x6000,64,0,0,0})==UINT32_MAX&&call("#111")==10035,"empty nonblocking recv WSAEWOULDBLOCK");
  PutStr(0x5300,"LAN packet");
  check(call("#20",{a,0x5300,10,0,0x5000,16})==10,"UDP real sendto");
  Wr32(0x5400,1);Wr32(0x5404,b);Wr32(0x5500,1);Wr32(0x5504,0);
  check(call("#18",{0,0x5400,0,0,0x5500})==1&&Rd32(0x5400)==1&&Rd32(0x5404)==b,"Winsock fd_set readiness");
  Wr32(0x5100,16);check(call("#17",{b,0x6000,64,0,0x5600,0x5100})==10&&std::memcmp(GPtr(0x5300),GPtr(0x6000),10)==0&&Rd16(0x5600)==2,"UDP payload and source address");
  check(call("#20",{a,0x5300,10,0,0x5000,16})==10,"UDP truncation send");
  Wr32(0x5400,1);Wr32(0x5404,b);
  check(call("#18",{0,0x5400,0,0,0x5500})==1,"truncated datagram delivered");
  check(call("#17",{b,0x6000,3,0,0,0})==UINT32_MAX&&call("#111")==10040,"UDP truncation WSAEMSGSIZE");
  Wr32(0x5200,1);check(call("#21",{a,0xffff,0x20,0x5200,4})==0,"broadcast option translated");
  check(call("#20",{a,0x5300,UINT32_MAX,0,0x5000,16})==UINT32_MAX&&call("#111")==10022,"negative buffer size rejected");
  check(call("#20",{a,0xfffffffe,10,0,0x5000,16})==UINT32_MAX&&call("#111")==10014,"wrapped guest buffer rejected");
  Wr32(0x5400,65);check(call("#18",{0,0x5400,0,0,0x5500})==UINT32_MAX&&call("#111")==10022,"fd_set bounded before access");
  Wr32(0x5700,16);check(call("#5",{a,0x5800,0x5700})==UINT32_MAX&&call("#111")==10057,"unconnected peer name error");
  Wr32(0x5700,4);check(call("#7",{a,0xffff,0x20,0x5800,0x5700})==0&&Rd32(0x5800)==1&&Rd32(0x5700)==4,"broadcast option roundtrip");
  check(call("#21",{a,0xffff,0xffff,0x5200,4})==UINT32_MAX&&call("#111")==10042,"unsupported option is explicit error");
  check(call("#12",{b,0x4004667f,0x5200})==0&&Rd32(0x5200)==0,"FIONREAD empty after truncation");
  address(0x5900);Wr16(0x5902,Rd16(0x5002));Wr32(0x5904,0xffffffff);
  ::setenv("REFROZEN_LAN_PEERS","127.0.0.1",1);
  check(call("#20",{a,0x5300,10,0,0x5900,16})==10,"explicit peer discovery send");
  Wr32(0x5400,1);Wr32(0x5404,b);
  check(call("#18",{0,0x5400,0,0,0x5500})==1&&call("#17",{b,0x6000,64,0,0,0})==10&&std::memcmp(GPtr(0x5300),GPtr(0x6000),10)==0,"discovery delivered by real unicast");
  ::setenv("REFROZEN_LAN_PEERS","255.255.255.255",1);
  check(call("#20",{a,0x5300,10,0,0x5900,16})==UINT32_MAX&&call("#111")==10022,"manual peers reject broadcast");
  ::unsetenv("REFROZEN_LAN_PEERS");
  check(SetDiscoveredLanPeers("127.0.0.1"),"discovered peer accepted");
  check(!SetDiscoveredLanPeers("255.255.255.255"),"discovered broadcast rejected preserving peers");
  check(call("#20",{a,0x5300,10,0,0x5900,16})==10,"automatic discovery send");
  Wr32(0x5400,1);Wr32(0x5404,b);
  check(call("#18",{0,0x5400,0,0,0x5500})==1&&call("#17",{b,0x6000,64,0,0,0})==10&&std::memcmp(GPtr(0x5300),GPtr(0x6000),10)==0,"automatic discovery delivers original payload");
  check(SetDiscoveredLanPeers(""),"removed discovery clears targets");
  check(DiscoveredLanPeers().empty(),"no stale peer after stop");
  check(call("#3",{a})==0&&call("#3",{a})==UINT32_MAX&&call("#111")==10038,"socket closed once");
  const uint32_t server=call("#23",{2,1,6}),client=call("#23",{2,1,6});
  address(0x5000);check(call("#2",{server,0x5000,16})==0&&call("#13",{server,2})==0,"TCP bind listen");
  Wr32(0x5100,16);check(call("#6",{server,0x5000,0x5100})==0,"TCP assigned endpoint");
  // Microsoft select(): a nonblocking connect succeeds in writefds, but
  // failure is reported in exceptfds (unlike Darwin poll's POLLOUT|POLLERR).
  auto connecting=call("#23",{2,1,6});
  Wr32(0x5200,1);check(call("#12",{connecting,0x8004667e,0x5200})==0,"TCP nonblocking connect mode");
  auto started=call("#4",{connecting,0x5000,16});
  check(started==0||(started==UINT32_MAX&&call("#111")==10035),"nonblocking connect starts normally");
  for(auto p:{0x5400u,0x5800u}){Wr32(p,1);Wr32(p+4,connecting);}
  check(call("#18",{0,0,0x5400,0x5800,0x5500})==1&&Rd32(0x5400)==1&&Rd32(0x5800)==0,"successful connect is writable not exceptional");
  auto connectedPeer=call("#1",{server,0,0});check(connectedPeer!=UINT32_MAX,"nonblocking connection accepted");
  check(call("#3",{connecting})==0&&call("#3",{connectedPeer})==0,"nonblocking success cleanup");
  const auto refused=call("#23",{2,1,6}),reserved=call("#23",{2,1,6});
  address(0x5900);check(call("#2",{reserved,0x5900,16})==0,"reserve ephemeral endpoint");
  Wr32(0x5100,16);check(call("#6",{reserved,0x5900,0x5100})==0,"reserved endpoint address");
  check(call("#3",{reserved})==0,"release endpoint to obtain real loopback connection refusal");
  Wr32(0x5200,1);check(call("#12",{refused,0x8004667e,0x5200})==0,"failed connect nonblocking mode");
  check(call("#4",{refused,0x5900,16})==UINT32_MAX&&call("#111")==10035,"failed connect initially pending");
  for(auto p:{0x5400u,0x5800u,0x5a00u}){Wr32(p,1);Wr32(p+4,refused);}
  auto readiness=call("#18",{0,0x5a00,0x5400,0x5800,0x5500});
  std::printf("failed-connect select=%u read=%u write=%u except=%u\n",readiness,Rd32(0x5a00),Rd32(0x5400),Rd32(0x5800));
  check(readiness==1&&Rd32(0x5400)==0&&Rd32(0x5a00)==0&&Rd32(0x5800)==1,"failed connect is exceptional not readable or writable");
  Wr32(0x5100,4);check(call("#7",{refused,0xffff,0x1007,0x5200,0x5100})==0&&Rd32(0x5200)==10061,"select preserves failed connect SO_ERROR");
  check(call("#7",{refused,0xffff,0x1007,0x5200,0x5100})==0&&Rd32(0x5200)==0,"SO_ERROR is consumed by getsockopt");
  check(call("#3",{refused})==0,"failed connect cleanup");
  check(call("#4",{client,0x5000,16})==0,"TCP real connect");
  Wr32(0x5100,16);auto peer=call("#1",{server,0x5600,0x5100});check(peer!=UINT32_MAX,"TCP accept");
  check(call("#19",{client,0x5300,10,0})==10&&call("#16",{peer,0x6000,64,0})==10&&std::memcmp(GPtr(0x6000),GPtr(0x5300),10)==0,"TCP bidirectional transport");
  check(call("#19",{peer,0x5300,10,0})==10&&call("#16",{client,0x6000,64,0})==10,"TCP reverse response");
  check(call("#22",{client,1})==0&&call("#16",{peer,0x6000,64,0})==0,"TCP orderly EOF");
  check(call("#116")==0,"final WSACleanup");
  check(call("#3",{b})==UINT32_MAX&&call("#111")==10093,"cleanup releases socket table");
  check(call("#115",{0x0101,0x4000})==0&&call("#3",{b})==UINT32_MAX&&call("#111")==10038,"stale socket stays invalid after restart");
  check(call("#116")==0,"restart cleanup");
  std::puts("PASS production Winsock LAN transport");
}
