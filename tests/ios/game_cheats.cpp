#include "GameCheatBridge.h"
#include "runtime/runtime.h"
#include <cassert>
#include <cstdio>
#include <map>
#include <stdexcept>
namespace recomp {
Thread thread{7};Thread* CurrentThread(){return &thread;}
std::map<uint32_t,uint32_t> memory;
uint32_t Rd32(uint32_t a){return memory.at(a);}
std::string buffer;unsigned commands=0;uint32_t network=0,replay=0,recognized=1;bool fault=false;
void PutStr(uint32_t a,const std::string& s){assert(a==0x1e00);buffer=s;}
uint32_t CallGuest(Ctx& c,uint32_t va,std::initializer_list<uint32_t> args){
 assert(args.size()==0);uint32_t result;
 if(va==0x6F53E670)result=network;
 else if(va==0x6F53F160)result=replay;
 else {assert(va==0x6F7B0FA0&&c.ecx==0x1e00&&c.edx==1);++commands;if(fault)throw std::runtime_error("guest fault");result=recognized;}
 c.eax=result;c.ecx=123;c.edx=987;c.esp-=12;return result;
}
}
void check(bool value,const char* label){if(!value){std::fprintf(stderr,"FAIL %s\n",label);std::abort();}}
int main(){using namespace refrozen::ios;using namespace recomp;
 const char* expected[]={"greedisgood 500","keysersoze 500","leafittome 500","warpten","iseedeadpeople","whosyourdaddy","thereisnospoon","pointbreak","strengthandhonor","itvexesme","whoisjohngalt","sharpandshiny","synergy","riseandshine","lightsout","daylightsavings 12","iocainepowder","thedudeabides","tenthleveltaurenchieftain","motherland human 1","allyourbasearebelongtous","somebodysetusupthebomb"};
 check(cheatCatalogue.size()==std::size(expected),"catalogue size");
 check(std::string_view(cheatCatalogue[5].zh)=="无敌"&&std::string_view(cheatCatalogue[5].en)=="Invincibility","invincibility has a clear bilingual action");
 check(std::string_view(cheatCatalogue[3].zh)=="快速生产与建造"&&std::string_view(cheatCatalogue[3].en)=="Fast production & construction","production and construction share one original toggle");
 check(cheatQuickActions==std::array<size_t,6>{5,3,7,0,4,6},"invincibility and production lead quick actions");
 std::array<unsigned,22> occurrences{};
 for(auto i:cheatQuickActions){check(i<19,"quick actions exclude destructive commands");++occurrences[i];}
 for(size_t i=0;i<19;++i)if(!isQuickCheat(i))++occurrences[i];
 for(size_t i=0;i<19;++i)check(occurrences[i]==1,"each safe cheat appears exactly once");
 for(size_t i=0;i<std::size(expected);++i){auto s=buildCheat(i,cheatCatalogue[i].argument==CheatArgument::Amount?"500":cheatCatalogue[i].argument==CheatArgument::Hour?"12":"1",0);check(s&&*s==expected[i],"original command spelling and parameters");check(cheatCatalogue[i].zh[0]&&cheatCatalogue[i].en[0],"bilingual labels");}
 check(!buildCheat(999,"1",0),"closed whitelist");
 for(auto s:{"-1","1000001","1;warpten","1\nwarpten","1.5","","4294967296"," 1"})check(!buildCheat(0,s,0),"bounded decimal parameter");
 check(buildCheat(0,"1000000",0).has_value(),"maximum resource amount");
 check(buildCheat(15,"0",0).has_value()&&buildCheat(15,"24",0).has_value()&&!buildCheat(15,"25",0),"time range");
 check(buildCheat(19,"12",3)=="motherland nightelf 12"&&!buildCheat(19,"0",0)&&!buildCheat(19,"1",4),"campaign parameters");
 check(cheatCatalogue[19].destructive&&cheatCatalogue[20].destructive&&cheatCatalogue[21].destructive,"destructive classification");
 memory={{0x6FAB4F80,0x1000},{0x13c8,1},{0x13fc,2},{0x6FAB65F4,0x3000}};Ctx c{};c.esp=0x2000;c.eax=42;c.ecx=33;c.edx=44;
 const auto saved=c;auto unchanged=[&]{check(c.esp==saved.esp&&c.eax==saved.eax&&c.ecx==saved.ecx&&c.edx==saved.edx,"complete context restored");};
 PumpGameCheats(c);unchanged();auto snap=gameCheats.snapshot();check(snap.availability==CheatAvailability::Ready,"offline map available");
 check(gameCheats.submit(snap.epoch,0,"900",0),"valid request queued");check(!gameCheats.submit(snap.epoch,1,"1",0),"bounded queue");
 thread.tid=8;PumpGameCheats(c);check(commands==0&&gameCheats.snapshot().epoch==snap.epoch,"owner thread guard");thread.tid=7;PumpGameCheats(c);unchanged();check(commands==1&&buffer=="greedisgood 900"&&gameCheats.snapshot().result==CheatResult::Accepted,"original parser acknowledgement");
 check(gameCheats.submit(snap.epoch,5,"",0),"invincibility queued");PumpGameCheats(c);unchanged();check(buffer=="whosyourdaddy"&&commands==2,"invincibility reaches original dispatcher");
 check(gameCheats.submit(snap.epoch,3,"",0),"toggle queued");network=1;PumpGameCheats(c);unchanged();check(commands==2&&gameCheats.snapshot().availability==CheatAvailability::Network,"network guard at execution");
 check(!gameCheats.submit(snap.epoch,3,"",0),"stale epoch guard");network=0;replay=1;PumpGameCheats(c);check(commands==2&&gameCheats.snapshot().availability==CheatAvailability::Replay,"replay guard");
 replay=0;PumpGameCheats(c);snap=gameCheats.snapshot();check(gameCheats.submit(snap.epoch,3,"",0),"new session queued");memory[0x6FAB65F4]=0x4000;PumpGameCheats(c);check(commands==2,"map transition discards pending");
 check(!gameCheats.submit(snap.epoch,3,"",0),"old map epoch rejected while ready");
 snap=gameCheats.snapshot();recognized=0;check(gameCheats.submit(snap.epoch,18,"",0),"music queued");PumpGameCheats(c);check(commands==3&&gameCheats.snapshot().result==CheatResult::Unrecognized,"guest rejection not success");
 snap=gameCheats.snapshot();fault=true;check(gameCheats.submit(snap.epoch,3,"",0),"fault queued");try{PumpGameCheats(c);check(false,"exception propagated");}catch(const std::runtime_error&){}unchanged();check(gameCheats.snapshot().result==CheatResult::Failed,"exception acknowledgement");fault=false;
 ResetGameCheats();check(!gameCheats.submit(snap.epoch,3,"",0),"reset invalidates requests");
 thread.tid=9;PumpGameCheats(c);check(gameCheats.snapshot().availability==CheatAvailability::Ready,"process reset releases old owner");
 memory[0x13fc]=0;PumpGameCheats(c);check(gameCheats.snapshot().availability==CheatAvailability::NotMap,"loading HUD rejected");
 std::puts("PASS actual cheat bridge: whitelist, arguments, session, owner, offline, replay, original parser, context, exception");
}
