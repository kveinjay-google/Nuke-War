// Transport contract: exact exported MSG address and seven DWORD snapshot.
#include "runtime/hle/native_message_exports.h"
#include <cstdio>
#include <cstdlib>
using recomp::hle::NativeMessageExports;
static void check(bool ok,const char* name){if(!ok){std::fprintf(stderr,"FAIL %s\n",name);std::exit(1);}std::printf("ok %s\n",name);}
int main(){
 NativeMessageExports a,b;
 NativeMessageExports::Words words{7,0x201,1,0x008c0078,1234,120,140};
 const auto first=a.mint(),second=a.mint();
 check(first&&second&&first!=second,"distinct queued input identities");
 a.publish(0x1000,words,first);
 check(a.lookup(0x1000,words)==first,"export retains exact message identity");
 check(a.lookup(0x1000,words)==first,"repeated peek and dispatch retain identity");
 check(!a.lookup(0x2000,words),"copied MSG has no native export");
 check(!b.lookup(0x1000,words),"other guest queue has no export");
 for(unsigned i=0;i<7;++i){
  a.publish(0x1000,words,first);auto edited=words;edited[i]^=1;
  check(!a.lookup(0x1000,edited),"each changed MSG word fails closed");
  check(!a.lookup(0x1000,words),"observed mismatch retires export");
 }
 a.publish(0x1000,words,first);a.publish(0x1000,words,0);
 check(!a.lookup(0x1000,words),"unknown export overwrites native identity");
 a.publish(0x1000,words,first);a.publish(0x1000,words,second);
 check(a.lookup(0x1000,words)==second,"identical payload gets new message identity");
 a.publish(0,words,first);check(!a.lookup(0,words),"null export rejected");
 for(unsigned i=0;i<NativeMessageExports::capacity+1;++i)a.publish(0x4000+32*i,words,a.mint());
 check(!a.lookup(0x1000,words),"bounded export table evicts old identity");
 check(a.lookup(0x4000+32*NativeMessageExports::capacity,words)!=0,"latest bounded export survives");
 NativeMessageExports full;
 for(unsigned i=0;i<NativeMessageExports::capacity;++i)full.publish(0x8000+32*i,words,full.mint());
 for(unsigned i=0;i<NativeMessageExports::capacity;++i)check(full.lookup(0x8000+32*i,words)!=0,"all bounded slots usable");
 full.publish(0xa000,words,full.mint());
 check(!full.lookup(0x8000,words),"capacity overflow retires oldest export");
 return 0;
}
