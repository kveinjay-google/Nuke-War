#include <cstdio>
#include <cstdlib>
#include <initializer_list>
#include <thread>
using namespace recomp;
using namespace recomp::hle;
static void check(bool value,const char* label) {
  std::printf("%s %s\n",value?"ok":"FAIL",label);std::fflush(stdout);
  if(!value)std::exit(1);
}
static uint32_t call(const char* name,std::initializer_list<uint32_t> args={}) {
  auto i=registry().find(name);if(i==registry().end())check(false,name);
  Ctx c{};std::copy(args.begin(),args.end(),c.args);const auto result=i->second(c);
  if(std::strcmp(name,"AcceptEx")==0)std::printf("AcceptEx result=%u error=%u\n",result,Rd32(CurrentThread()->teb+0x34));
  return result;
}
static uint32_t error(){return call("#111");}
static void ov(uint32_t at,uint32_t event=0) {
  std::memset(GPtr(at),0,20);Wr32(at+16,event);
}
static uint32_t dequeue(uint32_t port,uint32_t timeout=500) {
  return call("GetQueuedCompletionStatus",{port,0x7200,0x7204,0x7208,timeout});
}
static bool packet(uint32_t bytes,uint32_t key,uint32_t overlapped) {
  return Rd32(0x7200)==bytes&&Rd32(0x7204)==key&&Rd32(0x7208)==overlapped;
}
static uint32_t stream(){return call("#23",{2,1,6});}
static uint32_t option(uint32_t socket,uint32_t name) {
  Wr32(0x7410,4);
  check(call("#7",{socket,0xffff,name,0x7414,0x7410})==0,"query real socket option");
  return Rd32(0x7414);
}
static bool readable(uint32_t socket) {
  Wr32(0x7500,1);Wr32(0x7504,socket);Wr32(0x7600,1);Wr32(0x7604,0);
  return call("#18",{0,0x7500,0,0,0x7600})==1&&Rd32(0x7504)==socket;
}
int main() {
  const auto& dlls=KnownDlls();
  check(std::find(dlls.begin(),dlls.end(),"mswsock.dll")!=dlls.end(),"mswsock provided DLL is loadable");
  check(dlls[0]=="kernel32.dll"&&dlls[8]=="ddraw.dll"&&dlls[15]=="opengl32.dll",
        "existing pseudo module identities preserved");
  check(call("#115",{0x0101,0x4000})==0,"Winsock startup");
  const auto server=stream(),peer=stream(),client=stream();
  std::memset(GPtr(0x5000),0,16);Wr16(0x5000,2);Wr32(0x5004,0x0100007f);
  check(call("#2",{server,0x5000,16})==0&&call("#13",{server,4})==0,"real TCP listener");
  Wr32(0x5100,16);check(call("#6",{server,0x5000,0x5100})==0,"listener address");
  const auto port=call("CreateIoCompletionPort",{UINT32_MAX,0,0,0});
  check(call("CreateIoCompletionPort",{server,port,0x17,0})==port,"listener association");
  Wr32(0x7410,1);
  check(call("#21",{server,0xffff,8,0x7410,4})==0,"set real listener keepalive");
  check(call("#12",{peer,0x8004667e,0x7410})==0,"target nonblocking mode");
  ov(0x6000);Wr32(0x7100,0xdead);
  check(call("AcceptEx",{server,peer,0x6800,0,32,32,0x7100,0x6000})==0&&error()==997,"real AcceptEx pending");
  check(Rd32(0x6000)==0x103&&Rd32(0x6004)==0,"accept pending status");
  check(Rd32(0x7100)==0xdead,"pending accept preserves synchronous byte output");
  check(dequeue(port,0)==0&&error()==258,"accept never completes before connection");
  check(call("#4",{client,0x5000,16})==0,"real client connects");
  check(dequeue(port)==1&&packet(0,0x17,0x6000),"accept uses listener completion key");
  check(Rd32(0x6000)==0&&Rd32(0x6004)==0,"accept completion status");
  check((::fcntl(LanGet(server)->fd,F_GETFL,0)&O_NONBLOCK)==0,"accept restores blocking listener mode");
  call("GetAcceptExSockaddrs",{0x6800,0,32,32,0x7300,0x7304,0x7308,0x730c});
  const auto local=Rd32(0x7300),remote=Rd32(0x7308);
  check(local>=0x6800&&local+16<=0x6820&&remote>=0x6820&&remote+16<=0x6840&&
        Rd32(0x7304)==16&&Rd32(0x730c)==16,"accept address pointers and lengths");
  check(Rd16(local)==2&&Rd16(remote)==2&&Rd32(local+4)==0x0100007f&&Rd32(remote+4)==0x0100007f&&
        Rd16(local+2)==Rd16(0x5002),"real IPv4 local and remote addresses");
  Wr32(0x7740,16);
  check(call("#6",{client,0x7700,0x7740})==0&&Rd16(remote+2)==Rd16(0x7702)&&
        Rd16(remote+2)!=Rd16(local+2),"remote address uses actual peer port");
  Wr32(0x7400,server);
  check(option(peer,8)==0,"accept preserves target options before context update");
  check(call("#21",{peer,0xffff,0x700b,0x7400,4})==0,"update accept context");
  check(option(peer,8)==1,"accept context inherits real listener options");
  check((::fcntl(LanGet(peer)->fd,F_GETFL,0)&O_NONBLOCK)!=0,"accept preserves target nonblocking mode");
  PutStr(0x6900,"nuke-war");
  check(call("#19",{client,0x6900,8,0})==8&&readable(peer)&&call("#16",{peer,0x6a00,8,0})==8&&
        std::memcmp(GPtr(0x6a00),"nuke-war",8)==0,"accepted guest handle carries real data");
  check(dequeue(port,0)==0&&error()==258,"no duplicate accept completion");
  const auto eofPeer=stream(),eofClient=stream();ov(0x62c0);
  check(call("AcceptEx",{server,eofPeer,0x8100,4,32,32,0,0x62c0})==0&&error()==997,
        "initial receive accepts graceful EOF");
  check(call("#4",{eofClient,0x5000,16})==0&&call("#22",{eofClient,1})==0,
        "real client shutdown send");
  check(dequeue(port)==1&&packet(0,0x17,0x62c0),"accept EOF completes with zero actual bytes");
  // A receive length delays the accept completion until actual data arrives.
  const auto p2=stream(),c2=stream();ov(0x6040);
  check(call("AcceptEx",{server,p2,0x6b00,8,32,32,0x7100,0x6040})==0&&error()==997,"accept with initial data pending");
  check(call("#4",{c2,0x5000,16})==0,"second real connection");
  check(dequeue(port,10)==0&&error()==258,"receive length waits for actual data");
  check(call("#19",{c2,0x6900,3,0})==3,"send initial three bytes");
  check(dequeue(port)==1&&packet(3,0x17,0x6040)&&Rd32(0x6044)==3&&
        std::memcmp(GPtr(0x6b00),"nuk",3)==0,"accept initial data byte count and contents");
  call("GetAcceptExSockaddrs",{0x6b00,8,32,32,0x7300,0x7304,0x7308,0x730c});
  check(Rd32(0x7300)>=0x6b08&&Rd32(0x7308)>=0x6b28&&Rd16(Rd32(0x7300))==2,"address layout follows requested receive length");
  const auto p3=stream();ov(0x6080);
  const auto notListening=stream();
  check(call("AcceptEx",{notListening,p3,0x6c00,0,32,32,0x7100,0x6080})==0&&error()==10022,
        "accept requires real listening socket");
  check(call("AcceptEx",{server,p3,0x6c00,0,31,32,0x7100,0x6080})==0&&error()==10022,"short address block rejected");
  check(call("AcceptEx",{server,p3,0xfffffff0,0,32,32,0x7100,0x6080})==0&&error()==10014,"wrapped guest output rejected");
  check(call("AcceptEx",{server,p3,0x6c00,0,32,32,0x7100,0x6080})==0&&error()==997,"third accept pending");
  ov(0x60c0);
  check(call("AcceptEx",{server,p3,0x6d00,0,32,32,0x7100,0x60c0})==0&&error()==10022,"pending target cannot be reused");
  check(call("#3",{p3})==0,"close pending accept target");
  check(dequeue(port)==0&&error()==995&&packet(0,0x17,0x6080)&&Rd32(0x6080)==0xc0000120,"target close cancels accept exactly once");
  check(dequeue(port,0)==0&&error()==258,"canceled target has no duplicate packet");
  // The event low bit suppresses IOCP delivery, but never the actual accept.
  const auto event=NewHandle(std::make_shared<EventObject>(true,true));
  const auto eventPeer=stream(),eventClient=stream();ov(0x6200,event|1u);
  check(call("AcceptEx",{server,eventPeer,0x8000,0,32,32,0,0x6200})==0&&error()==997,
        "event-only completion suppression accept pending");
  check(!std::static_pointer_cast<EventObject>(GetHandle(event))->signalled,"pending accept resets event");
  check(call("#4",{eventClient,0x5000,16})==0,"event accept client connects");
  check(dequeue(port,20)==0&&error()==258,"accept event low bit suppresses IOCP packet");
  check(Rd32(0x6200)==0&&std::static_pointer_cast<EventObject>(GetHandle(event))->signalled,
        "accept event signaled on real connection");
  check(call("#19",{eventClient,0x6900,3,0})==3&&call("#16",{eventPeer,0x6a00,3,0})==3,
        "suppressed completion preserves real transport");
  // Invalidation after submission must fail safely, then permit target reuse.
  const auto invalidPeer=stream();ov(0x6240);
  check(call("AcceptEx",{server,invalidPeer,0x80000,0,32,32,0,0x6240})==0&&error()==997,
        "accept pending before guest output unmap");
  proc.mem.invalid_page=0x80000;
  check(dequeue(port)==0&&error()==998&&packet(0,0x17,0x6240),"unmapped accept address output fails completion");
  proc.mem.invalid_page=UINT32_MAX;
  ov(0x6280);
  check(call("AcceptEx",{server,invalidPeer,0x8040,0,32,32,0,0x6280})==0&&error()==997,
        "failed accept releases target pending lease");
  check(call("#3",{invalidPeer})==0&&dequeue(port)==0&&error()==995,"reused target closes without deadlock");
  for(unsigned i=0;i<8;++i){
    const auto raced=stream();ov(0x6300);
    check(call("AcceptEx",{server,raced,0x8200,0,32,32,0,0x6300})==0&&error()==997,
          "accept pending for close pump race");
    std::thread pump([&]{for(unsigned n=0;n<8;++n)PumpSocketCompletions(GetHandle(port).get());});
    check(call("#3",{raced})==0,"concurrent target close");pump.join();
    check(dequeue(port)==0&&error()==995&&packet(0,0x17,0x6300)&&
          dequeue(port,0)==0&&error()==258,"concurrent pump close yields one cancellation");
  }
  // Same safety cap as socket ReadFile, verified while global credit is free.
  std::vector<uint32_t> targets;
  for(unsigned i=0;i<65;++i){
    targets.push_back(stream());ov(0x9000+i*32);
    check(call("AcceptEx",{server,targets.back(),0xa000+i*64,0,32,32,0,0x9000+i*32})==0&&
          error()==(i<64?997:8),"accept pending queue capped at sixty-four");
  }
  check(call("#3",{server})==0,"close listener with bounded accepts");
  for(unsigned i=0;i<64;++i)
    check(dequeue(port)==0&&error()==995&&packet(0,0x17,0x9000+i*32),"bounded accepts cancel exactly once");
  check(dequeue(port,0)==0&&error()==258,"bounded accept queue drains exactly");
  check(lan_outstanding.load()==0,"accept operation credits fully released");
  // A fresh listener verifies ordinary one-operation close independently.
  const auto server2=stream();
  Wr16(0x5002,0);
  check(call("#2",{server2,0x5000,16})==0&&call("#13",{server2,2})==0&&
        call("CreateIoCompletionPort",{server2,port,0x17,0})==port,"fresh listener for close cancellation");
  const auto p4=stream();ov(0x6100);
  check(call("AcceptEx",{server2,p4,0x6e00,0,32,32,0x7100,0x6100})==0&&error()==997,"accept pending before listener close");
  check(call("#3",{server2})==0&&dequeue(port)==0&&error()==995&&packet(0,0x17,0x6100),"listener close cancels accept");
  check(call("#116")==0,"Winsock cleanup");
  check(!GetHandle(p4)&&!GetHandle(peer),"cleanup releases accepted socket handles");
  std::puts("PASS production AcceptEx real loopback and IOCP");
}
