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
  Ctx c{};std::copy(args.begin(),args.end(),c.args);return i->second(c);
}
static void address(uint32_t at) {
  std::memset(GPtr(at),0,16);Wr16(at,2);Wr32(at+4,0x0100007f);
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
int main() {
  check(call("#115",{0x0101,0x4000})==0,"Winsock startup");
  const uint32_t server=call("#23",{2,1,6}),client=call("#23",{2,1,6});
  address(0x5000);
  check(call("#2",{server,0x5000,16})==0&&call("#13",{server,2})==0,"real TCP listener");
  const auto port=call("CreateIoCompletionPort",{UINT32_MAX,0,0,0});
  check(port!=0,"real completion port");
  check(call("CreateIoCompletionPort",{server,port,0x17,0})==port,"listener socket associated with IOCP");
  check(GetHandle(server)&&GetHandle(server)!=GetHandle(port),"socket and kernel objects share unique handles");
  check(call("CreateIoCompletionPort",{server,port,0x88,0})==0&&error()==87,"duplicate socket association rejected");
  Wr32(0x5100,16);check(call("#6",{server,0x5000,0x5100})==0,"listener address");
  check(call("#4",{client,0x5000,16})==0,"real TCP connect");
  const auto peer=call("#1",{server,0,0});check(peer!=UINT32_MAX,"real TCP accepted peer");
  check(call("CreateIoCompletionPort",{peer,port,0x55,0})==port,"accepted socket association");
  check(call("CreateIoCompletionPort",{client,port,0x66,0})==port,"client socket association");
  PutStr(0x6900,"war3-lan");ov(0x6020);
  check(call("WriteFile",{client,0x6900,8,0,0x6020})==0 && error()==997,"submit asynchronous write before dequeue");
  pollfd remoteReady{LanGet(peer)->fd,POLLIN,0};
  check(::poll(&remoteReady,1,100)==1 && (remoteReady.revents&POLLIN),
        "overlapped write reaches real peer before IOCP dequeue");
  check(call("#16",{peer,0x6800,16,0})==8 && std::memcmp(GPtr(0x6800),"war3-lan",8)==0,
        "remote application receives submitted write without sender dequeue");
  check(dequeue(port)==1 && packet(8,0x66,0x6020),"submitted write completion dequeued once");
  ov(0x6000);Wr32(0x7100,0xdead);
  check(call("ReadFile",{peer,0x6800,16,0x7100,0x6000})==0&&error()==997,"empty overlapped socket read is pending");
  check(Rd32(0x6000)==0x103&&Rd32(0x7100)==0,"pending status and no synchronous bytes");
  check(dequeue(port,0)==0&&error()==258&&Rd32(0x7208)==0,"pending socket does not invent completion");
  PutStr(0x6900,"war3-lan");ov(0x6040);
  check(call("WriteFile",{client,0x6900,8,0x7100,0x6040})==0&&error()==997,"overlapped socket write is pending");
  // Completion order between independent sockets is unspecified.
  bool read=false,write=false;
  for(int i=0;i<2;++i){check(dequeue(port)==1,"real socket completion dequeued");
    read|=packet(8,0x55,0x6000);write|=packet(8,0x66,0x6040);}
  check(read&&write&&std::memcmp(GPtr(0x6800),"war3-lan",8)==0,"completion keys bytes pointers and actual payload");
  check(Rd32(0x6000)==0&&Rd32(0x6004)==8&&Rd32(0x6040)==0&&Rd32(0x6044)==8,"socket OVERLAPPED success status");
  check(dequeue(port,0)==0&&error()==258,"no duplicate completion");
  const auto event=NewHandle(std::make_shared<EventObject>(true,true));ov(0x6080,event|1u);
  check(call("ReadFile",{peer,0x6800,1,0,0x6080})==0&&error()==997,"low-bit event read pending");
  check(!std::static_pointer_cast<EventObject>(GetHandle(event))->signalled,"pending read resets previously signaled event");
  check(call("#19",{client,0x6900,1,0})==1,"send real low-bit event data");
  check(WaitObjects({std::static_pointer_cast<EventObject>(GetHandle(event))},false,500)==0,
        "event wait progresses suppressed socket completion without IOCP dequeue");
  check(dequeue(port,20)==0&&error()==258,"event low bit suppresses completion packet");
  check(Rd32(0x6080)==0&&Rd32(0x6084)==1&&std::static_pointer_cast<EventObject>(GetHandle(event))->signalled,"event still signaled for suppressed packet");
  // The host safety contract bounds outstanding operation/packet ownership,
  // including completed packets not yet consumed, not just the pending deque.
  std::vector<uint32_t> bounded;
  for(unsigned i=0;i<17;++i){
    auto h=call("#23",{2,2,17});check(h!=UINT32_MAX,"bounded UDP socket created");
    check(call("CreateIoCompletionPort",{h,port,0x99,0})==port,"bounded socket association");
    bounded.push_back(h);
  }
  for(unsigned i=0;i<1024;++i){
    const uint32_t at=0x10000+i*32;ov(at);
    check(call("ReadFile",{bounded[i/64],0x6800,1,0,at})==0&&error()==997,"bounded pending operation admitted");
    // Exercise the per-socket cap while global credit remains available;
    // otherwise the global cap can mask a broken socket-local boundary.
    if(i==63){
      ov(0xa0000);
      check(call("ReadFile",{bounded[0],0x6800,1,0,0xa0000})==0&&error()==8,
            "per-socket pending queue capped at sixty-four");
    }
  }
  ov(0xa0000);
  check(call("ReadFile",{bounded[0],0x6800,1,0,0xa0000})==0&&error()==8,"per-socket pending queue capped at sixty-four");
  check(call("ReadFile",{bounded[16],0x6800,1,0,0xa0000})==0&&error()==8,"total outstanding operations capped at1024");
  for(auto h:bounded)check(call("#3",{h})==0,"bounded pending socket closed");
  check(call("ReadFile",{peer,0x6800,1,0,0xa0000})==0&&error()==8,"queued completions retain bounded credits");
  for(unsigned i=0;i<1024;++i)
    check(dequeue(port)==0&&error()==995&&Rd32(0x7204)==0x99,"each canceled operation drains once");
  ov(0x60a0);
  check(call("WriteFile",{client,0,0,0,0x60a0})==0&&error()==997,"zero-byte write admitted after queue drain");
  check(dequeue(port)==1&&packet(0,0x66,0x60a0),"zero-byte completion releases bounded credit");
  ov(0x60c0);
  check(call("ReadFile",{peer,0x6800,16,0,0x60c0})==0&&error()==997,"read pending before socket close");
  check(call("#3",{peer})==0,"close accepted socket");
  check(dequeue(port)==0&&error()==995&&packet(0,0x55,0x60c0),"close reports canceled IOCP operation");
  check(Rd32(0x60c0)==0xc0000120&&Rd32(0x60c4)==0&&!GetHandle(peer),"cancel status and shared handle release");
  check(dequeue(port,0)==0&&error()==258,"canceled operation queued exactly once");
  ov(0x6100);
  check(call("ReadFile",{client,0xfffffffe,8,0,0x6100})==0&&error()==998,"invalid async guest buffer rejected");
  // Existing file path still uses real pread/pwrite and unchanged file offsets.
  auto file=std::make_shared<FileObject>();file->fd=::open("build/winsock-iocp-tests/file.bin",O_RDWR|O_CREAT|O_TRUNC,0600);file->overlapped=true;
  check(file->fd>=0,"regression file opened");const auto fh=NewHandle(file);
  check(call("CreateIoCompletionPort",{fh,port,0x77,0})==port,"existing file IOCP association");
  ov(0x6140);Wr32(0x6148,4);
  check(call("WriteFile",{fh,0x6900,8,0x7100,0x6140})==0&&error()==997,"existing overlapped file write");
  check(dequeue(port)==1&&packet(8,0x77,0x6140),"existing file completion preserved");
  ov(0x6180);Wr32(0x6188,4);
  check(call("ReadFile",{fh,0x6800,8,0x7100,0x6180})==0&&error()==997&&dequeue(port)==1&&packet(8,0x77,0x6180)&&std::memcmp(GPtr(0x6800),"war3-lan",8)==0,"existing overlapped file read at offset");
  CloseHandleValue(fh);
  // Microsoft socket ReadFile uses Winsock receive semantics: a truncated
  // datagram fails with WSAEMSGSIZE, rather than silently succeeding.
  const auto udpSender=call("#23",{2,2,17}),udpReceiver=call("#23",{2,2,17});
  address(0x5200);check(call("#2",{udpReceiver,0x5200,16})==0,"UDP file read listener");
  Wr32(0x5100,16);check(call("#6",{udpReceiver,0x5200,0x5100})==0,"UDP file read endpoint");
  check(call("#20",{udpSender,0x6900,8,0,0x5200,16})==8,"send oversized synchronous UDP file packet");
  check(call("ReadFile",{udpReceiver,0x6800,3,0x7100,0})==0 && error()==10040,
        "synchronous UDP ReadFile reports WSAEMSGSIZE");
  check(std::memcmp(GPtr(0x6800),"war",3)==0,"truncated synchronous UDP prefix preserved");
  check(call("CreateIoCompletionPort",{udpReceiver,port,0xa5,0})==port,"UDP file completion association");
  ov(0x61c0);
  check(call("ReadFile",{udpReceiver,0x6800,3,0,0x61c0})==0 && error()==997,"pending UDP file read");
  check(call("#20",{udpSender,0x6900,8,0,0x5200,16})==8,"send oversized asynchronous UDP file packet");
  check(dequeue(port)==0 && error()==10040 && Rd32(0x7204)==0xa5 && Rd32(0x7208)==0x61c0,
        "overlapped UDP ReadFile reports WSAEMSGSIZE");
  check(std::memcmp(GPtr(0x6800),"war",3)==0,"truncated asynchronous UDP prefix preserved");
  check(dequeue(port,0)==0 && error()==258,"truncated UDP read completes once");
  ov(0x6200);check(call("ReadFile",{udpReceiver,0x6800,3,0,0x6200})==0 && error()==997,"UDP pending behind application packet");
  check(call("PostQueuedCompletionStatus",{port,7,0xface,0x1234})==1,"post application work before network arrival");
  check(call("#20",{udpSender,0x6900,3,0,0x5200,16})==3,"send UDP while work packet already queued");
  pollfd queuedReady{LanGet(udpReceiver)->fd,POLLIN,0};
  check(::poll(&queuedReady,1,100)==1 && (queuedReady.revents&POLLIN),
        "UDP is independently readable before dequeuing application work");
  check(dequeue(port)==1 && packet(7,0xface,0x1234),"IOCP preserves application packet FIFO order");
  check(Rd32(0x6200)==0 && Rd32(0x6204)==3 && std::memcmp(GPtr(0x6800),"war",3)==0,
        "queued application packets cannot starve network progress");
  check(dequeue(port)==1 && packet(3,0xa5,0x6200),"network completion follows queued application packet");
  Wr32(0x5100,0);check(call("#12",{udpReceiver,0x4004667f,0x5100})==0 && Rd32(0x5100)==0,"truncated UDP remainder discarded");
  check(call("#3",{udpSender})==0 && call("#3",{udpReceiver})==0,"UDP file sockets cleanup");
  // A legal blocking accept on another socket must not block this port's
  // finite GQCS wait. No concurrent closesocket on that listener is issued.
  const auto idle=call("#23",{2,1,6});address(0x5200);
  check(call("#2",{idle,0x5200,16})==0 && call("#13",{idle,1})==0,"idle listener for independent accept");
  Wr32(0x5100,16);check(call("#6",{idle,0x5200,0x5100})==0,"idle listener endpoint");
  std::atomic<bool> entered=false;
  uint32_t accepted=UINT32_MAX;
  std::thread acceptor([&]{entered=true;accepted=call("#1",{idle,0,0});});
  while(!entered.load())std::this_thread::yield();
  std::mutex deadlineMutex;std::condition_variable deadlineChanged;bool completed=false;
  std::thread watchdog([&]{
    std::unique_lock<std::mutex> lock(deadlineMutex);
    if(!deadlineChanged.wait_for(lock,std::chrono::seconds(2),[&]{return completed;}))
      check(false,"blocking accept cannot stall unrelated IOCP wait");
  });
  for(int i=0;i<20;++i) {
    check(dequeue(port,0)==0 && error()==258,"finite IOCP poll during independent accept");
    std::this_thread::sleep_for(std::chrono::milliseconds(5));
  }
  {std::lock_guard<std::mutex> lock(deadlineMutex);completed=true;}
  deadlineChanged.notify_one();watchdog.join();
  const int hostClient=::socket(AF_INET,SOCK_STREAM,0);
  sockaddr_in destination{};destination.sin_family=AF_INET;
  destination.sin_addr.s_addr=htonl(INADDR_LOOPBACK);destination.sin_port=Rd16(0x5202);
  check(hostClient>=0 && ::connect(hostClient,reinterpret_cast<sockaddr*>(&destination),sizeof(destination))==0,"wake independent blocking accept with a real connection");
  acceptor.join();
  check(accepted!=UINT32_MAX,"blocking accept returns real connected socket");
  ::close(hostClient);check(call("#3",{accepted})==0 && call("#3",{idle})==0,"independent accept cleanup");
  check(call("#116")==0,"Winsock cleanup");
  check(!GetHandle(client)&&!GetHandle(server),"cleanup releases unified socket handles");
  std::puts("PASS production Winsock file IOCP integration");
}
