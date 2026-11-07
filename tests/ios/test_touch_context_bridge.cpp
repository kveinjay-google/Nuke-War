#include "runtime/runtime.h"
#include "runtime/hle/native_touch_dispatch.h"
#include <map>
#include <stdexcept>
#include <cstdio>
#include <cstdlib>
namespace recomp {
std::map<uint32_t,uint32_t> mem;unsigned reads=0;
unsigned clears=0;bool rawDone=false,clearFault=false;
uint32_t CallGuest(Ctx& c,uint32_t va,std::initializer_list<uint32_t> args){
 if(va!=0x6F3BBAA0||args.size()||!rawDone)std::abort();
 ++clears;c.eax=500;c.ecx=123;c.esp-=100;
 if(clearFault)throw std::runtime_error("clear");return 0;
}
uint32_t Rd32(uint32_t a){++reads;return mem.at(a);}void Wr32(uint32_t a,uint32_t v){mem[a]=v;}
bool EvalGuestExpr(const char* e,uint32_t* v){unsigned a;if(std::sscanf(e,"[0x%x]",&a)!=1||!mem.count(a))return false;*v=Rd32(a);return true;}
namespace hle {thread_local uint64_t token;uint64_t CurrentNativeTouchToken(){return token;}uint64_t ExchangeNativeTouchToken(uint64_t v){auto p=token;token=v;return p;}}
namespace gen {
void f_6F3983E0(Ctx&);void f_6F397900(Ctx&);

bool packet=false,packetFault=false,changeSelection=false,nestedPacket=false;
unsigned queueCalls=0;uint32_t opcode=0x12,order=0xd0003,queueFlags=0;bool staleTarget=false;
void queued(Ctx& c){++queueCalls;if(packetFault)throw std::runtime_error("queue");c.eax=654;c.esp+=4;}
void f_6F2C9890_lifted(Ctx& c){queued(c);}void f_6F2C9950_lifted(Ctx& c){queued(c);}void f_6F2C9AD0_lifted(Ctx& c){queued(c);}
// Baseline fallback: the new strong production wrappers replace these.
__attribute__((weak,noinline)) void f_6F2C9890(Ctx& c){f_6F2C9890_lifted(c);}
__attribute__((weak,noinline)) void f_6F2C9950(Ctx& c){f_6F2C9950_lifted(c);}
__attribute__((weak,noinline)) void f_6F2C9AD0(Ctx& c){f_6F2C9AD0_lifted(c);}
bool throwing=false,reenter=false,treePick=false;unsigned right=0,left=0,lastPick=0;uint32_t lastFilter=0;uint32_t picked=0x5000;
void f_6F397900_lifted(Ctx& c){lastFilter=mem[0x8004];mem[0x800c]=picked;c.eax=!picked || (treePick && mem[0x8004]!=0x212)?2:1;lastPick=c.eax;c.esp+=24;}
void f_6F3983E0_lifted(Ctx& c){
 rawDone=false;
 auto event=Rd32(c.esp+4);auto source=c;
 c.ebx=0;c.esp=0x7000;mem[c.esp]=0x6F39864B;mem[c.esp+12]=0x8000;mem[0x8000]=3;mem[0x8004]=0x236;f_6F397900(c);
 if(Rd32(event+0x14)==4 && c.ebx==1)++right;else ++left;
 if(reenter){reenter=false;c.esp=0x7000;f_6F397900(c);}
 if(packet){c.ecx=0xf000;mem[0xf014]=opcode;mem[0xf018]=queueFlags;mem[0xf01c]=order;
   mem[0xf030]=mem[picked+0xc];mem[0xf034]=mem[picked+0x10]+(staleTarget?1:0);
   if(nestedPacket){nestedPacket=false;packet=false;auto saved=c;c.esp=0x2000;f_6F3983E0(c);c=saved;packet=true;}
   if(opcode==0x11)f_6F2C9890(c);else if(opcode==0x12)f_6F2C9950(c);else if(opcode==0x14)f_6F2C9AD0(c);
 }
 if(changeSelection)mem[0x4008]=0x6100;
 if(throwing)throw std::runtime_error("original");c=source;c.eax=99;c.esp+=8;
 rawDone=true;
}
}}
void check(bool b,const char* n){if(!b){std::printf("FAIL %s\n",n);std::exit(1);}std::printf("ok %s\n",n);}
int main(){using namespace recomp;setenv("REFROZEN_TRACE_TOUCH_TARGET","1",1);
 mem={{0x2004,0x2100},{0x2114,1},{0x2124,0},{0x2128,0},
 {0x6FAB4F80,0xd000},{0xd1b4,0xe000},{0xd214,0xe000},
 {0xc008,0x1a0064},{0xc028,1},{0xc030,0x5000},
 {0x6FAB65F4,0x1000},{0x1028,0},{0x1058,0x2200},{0x2234,0x3000},
 {0x3010,1},{0x300c,0x4000},{0x4008,0x6000},{0x4004,0},
 {0x6000,0x6F931934},{0x6058,0},{0x605c,0},{0x6248,0x10},
 {0x5000,0x6F931934},{0x505c,0x20000},{0x5030,0x6e676f6c},
 {0x5100,0x6F931934},{0x515c,0x20000}};
 auto run=[](uint64_t t){Ctx c{};c.esp=0x2000;c.ecx=0xe000;hle::NativeTouchCallbackScope scope(t);gen::f_6F3983E0(c);return c;};
 auto c=run(1);check(gen::right==1&&gen::left==0&&c.eax==99&&c.esp==0x2008,"single original right call and return ABI");
 check(mem[0x2114]==1,"event restored on return");
 run(0);check(gen::left==1&&gen::right==1,"untagged physical left unaffected");
 gen::picked=0x5100;mem[0x5130]=0x68706561;mem[0x515c]=0;mem[0x5158]=0;run(2);check(gen::left==2,"fresh friendly target rejected");gen::picked=0x5000;
 mem[0x4004]=0xffffffff;run(3);check(gen::right==2,"signed list sentinel");mem[0x4004]=0;
 gen::throwing=true;bool caught=false;try{run(4);}catch(const std::runtime_error&){caught=true;}gen::throwing=false;
 check(caught&&mem[0x2114]==1&&!hle::CurrentNativeTouchToken(),"original exception propagates restores event and source");
 gen::treePick=true;mem[0x5000]=0x6F92EAF4;run(6);check(gen::right==4&&gen::lastPick==1,"native worker tree picker includes destructibles");check(mem[0x8004]==0x236,"picker flags restored");gen::treePick=false;mem[0x5000]=0x6F931934;
 mem[0xd1b4]=0xe100;run(5);check(gen::left==3,"modal target dispatch preserved");
 // Original IsUnitAlly relation layout, independent of resource/worker flags.
 // Exercise the production event wrapper with an owned nonworker selection.
 mem[0xd1b4]=0xe000;mem[0x6248]=0;mem[0x505c]=0;mem[0x5058]=1;
 mem[0x2238]=0x9000;mem[0x9040]=0;mem[0x9044]=7;
 mem[0x6FAB7788]=0xa000;mem[0xa01c]=1;mem[0xa00c]=0xb000;
 mem[0xb000]=0xfffffffe;mem[0xb004]=0xc000;mem[0xc018]=7;mem[0xc078]=1;
 auto rightBefore=gen::right,leftBefore=gen::left;
 c=run(7);
 check(gen::right==rightBefore+1&&gen::left==leftBefore&&c.eax==99&&c.esp==0x2008,
       "owned nonworker enemy tap uses original right ABI");
 check(mem[0x2114]==1&&mem[0x8004]==0x236&&!hle::CurrentNativeTouchToken(),
       "enemy routing restores event picker and provenance");
 // Picker result 2 is terrain (original 398654/398657 -> 398660).
 // A selected owned hero must command ground; a physical click and a target
 // mode must continue through the original left path.
 gen::picked=0;auto groundRight=gen::right,groundLeft=gen::left;
 c=run(9);check(gen::right==groundRight+1&&gen::left==groundLeft&&c.eax==99,
               "owned hero ground tap dispatches original right move");
 check(mem[0x2114]==1,"ground event restored");
 run(0);check(gen::left==groundLeft+1,"physical ground click remains left");
 mem[0xd1b4]=0xe100;run(10);check(gen::left==groundLeft+2,"ground spell target remains left");mem[0xd1b4]=0xe000;
 mem[0x6058]=2;run(11);check(gen::left==groundLeft+3,"unowned hero ground never orders");mem[0x6058]=0;
 gen::picked=0x5000;rightBefore=gen::right;leftBefore=gen::left;
 mem[0xc078]=3;run(8);
 check(gen::left==leftBefore+1&&gen::right==rightBefore,
       "allied nonworker target retains original left selection");
 // Worker right-click on an own structure must reach original repair/build
 // qualification. A hero, physical mouse and spell mode still select/target.
 mem[0x6248]=0x10;mem[0x5058]=0;mem[0x505c]=0x10000;
 auto buildRight=gen::right,buildLeft=gen::left;
 run(12);check(gen::right==buildRight+1&&gen::left==buildLeft,"worker building tap dispatches original assist command");
 run(0);check(gen::left==buildLeft+1,"physical building click remains selection");
 mem[0xd1b4]=0xe100;run(13);check(gen::left==buildLeft+2,"building spell target remains left");mem[0xd1b4]=0xe000;
 mem[0x6248]=0;run(14);check(gen::left==buildLeft+3,"hero own building remains selection");
 mem[0x5058]=1;mem[0x505c]=0;leftBefore=gen::left;
 mem[0xc078]=1;run(0);
 check(gen::left==leftBefore+1&&gen::right==buildRight+1,
       "physical enemy left click never becomes touch command");
 // Selected production buildings must use resource-aware original right pick.
 mem[0x605c]=0x10000;mem[0x6248]=0;mem[0x505c]=0x20000;mem[0x5058]=15;
 auto rallyRight=gen::right,rallyLeft=gen::left;
 run(50);check(gen::right==rallyRight+1&&gen::left==rallyLeft,"structure mine rally reaches original command");
 gen::treePick=true;mem[0x5000]=0x6F92EAF4;run(51);
 check(gen::right==rallyRight+2&&gen::lastPick==1,"structure tree rally retains destructible target");
 check(mem[0x8004]==0x236&&mem[0x2114]==1,"rally picker and event restored");
 run(0);check(gen::left==rallyLeft+1,"physical rally left retains selection");
 mem[0xd1b4]=0xe100;run(52);check(gen::left==rallyLeft+2,"rally spell targeting retains left");mem[0xd1b4]=0xe000;
 mem[0x605c]=0;gen::treePick=false;mem[0x5000]=0x6F931934;
 // Original packet layouts: 2CBA00/2CBAD0/2CBC10/2CBE20.
 mem[0xe000]=0x6f9409a8;mem[0xe100]=0x6f941748;mem[0xe10c]=0xe200;mem[0xe370]=0x68666172;
 mem[0x600c]=10;mem[0x6010]=11;mem[0x500c]=20;mem[0x5010]=21;
 mem[0x6248]=0x10;mem[0x505c]=0x20000;mem[0x5058]=15;gen::packet=true;
 auto base=clears;c=run(20);check(clears==base+1,"accepted native worker gather deselects after raw dispatch");
 check(c.eax==99&&c.esp==0x2008&&c.ecx==0xe000,"auto deselect restores interrupted context");
 check(gen::queueCalls==1,"original packet implementation always executes");
 gen::packet=false;run(21);check(clears==base+1,"rejected worker task preserves selection");gen::packet=true;
 run(0);check(clears==base+1,"physical worker orders preserve selection");
 gen::queueFlags=1;run(22);check(clears==base+1,"queued worker orders preserve selection");gen::queueFlags=0;
 gen::order=0xd000f;run(23);check(clears==base+1,"worker movement and attacks preserve selection");gen::order=0xd0003;
 mem[0x6248]=0;run(24);check(clears==base+1,"hero task preserves selection");mem[0x6248]=0x10;
 mem[0x4004]=0x4100;mem[0x4104]=0;mem[0x4108]=0x6100;mem[0x3010]=2;mem[0x6100]=0x6f931934;mem[0x6158]=0;mem[0x6348]=0;
 run(25);check(clears==base+1,"mixed worker hero group preserves selection");mem[0x4004]=0;mem[0x3010]=1;
 gen::changeSelection=true;run(26);check(clears==base+1,"changed selection is never cleared");gen::changeSelection=false;mem[0x4008]=0x6000;
 gen::packetFault=true;try{run(27);check(false,"packet fault propagates");}catch(const std::runtime_error&){}gen::packetFault=false;
 check(clears==base+1&&mem[0x2114]==1,"failed packet never deselects");
 gen::throwing=true;try{run(28);}catch(const std::runtime_error&){}gen::throwing=false;check(clears==base+1,"raw unwind never deselects");
 mem[0xd1b4]=0xe100;gen::order=0x68666172;gen::opcode=0x11;gen::picked=0;
 run(29);check(clears==base+2,"accepted build placement deselects workers");
 gen::packet=false;run(30);check(clears==base+2,"unplaced building retains builder");gen::packet=true;
 gen::queueFlags=1;run(31);check(clears==base+2,"shift build retains builder");gen::queueFlags=0;
 mem[0xd1b4]=0xe000;gen::picked=0x5000;gen::order=0xd0003;gen::opcode=0x14;
 run(32);check(clears==base+3,"complex resource packet deselects workers");
 gen::nestedPacket=true;run(33);check(clears==base+4,"nested raw scopes restore accepted task owner");
 auto extra=clears;
 gen::staleTarget=true;run(35);check(clears==extra,"stale target packet preserves selection");gen::staleTarget=false;
 mem[0x505c]=0x10000;mem[0x5058]=0;gen::order=0xd0038;
 run(36);check(clears==extra+1,"accepted repair or assist deselects workers");
 mem[0x5058]=1;run(37);check(clears==extra+1,"enemy structure never treated as worker task");
 mem[0x505c]=0x20000;gen::order=0xd0032;
 run(38);check(clears==extra+2,"explicit original harvest order deselects workers");
 gen::order=0xd0003;mem[0x5000]=0x6F92EAF4;
 run(39);check(clears==extra+3,"accepted native tree task deselects workers");mem[0x5000]=0x6F931934;
 mem[0x4004]=0x4100;mem[0x3010]=2;mem[0x6348]=0x10;mem[0x610c]=30;mem[0x6110]=31;
 run(40);check(clears==extra+4,"pure multiple worker group deselects");
 mem[0x4004]=0;mem[0x3010]=1;
 clearFault=true;try{run(34);check(false,"clear fault propagates");}catch(const std::runtime_error&){}clearFault=false;
 check(mem[0x2114]==1&&!hle::CurrentNativeTouchToken(),"clear exception restores raw and native scopes");
 // A native hero item tap must reach the same original right handler as a
 // mouse right click. Inventory/ability acceptance stays in the lifted game.
 gen::packet=false;gen::picked=0x5000;mem[0x5000]=0x6F9320B4;mem[0x6248]=0;
 mem[0x605c]=0;mem[0x6058]=0;mem[0x3010]=1;mem[0x4004]=0;
 auto itemRight=gen::right,itemLeft=gen::left;
 c=run(60);check(gen::right==itemRight+1&&gen::left==itemLeft&&c.eax==99&&c.esp==0x2008,
   "hero item tap reaches original right pickup ABI");
 check(mem[0x2114]==1&&mem[0x8004]==0x236&&mem[0x4008]==0x6000,
   "item pickup restores event flags and keeps hero selected");
 check(gen::lastFilter==0x212,"hero command picker matches original right filters");
 run(0);check(gen::left==itemLeft+1,"physical item left click retains original selection");
 mem[0xd1b4]=0xe100;run(61);check(gen::left==itemLeft+2,"item spell targeting retains original left");mem[0xd1b4]=0xe000;
 mem[0x6058]=2;run(62);check(gen::left==itemLeft+3,"foreign hero item tap never orders");mem[0x6058]=0;
 mem[0x3010]=0;run(63);check(gen::left==itemLeft+4,"unselected item tap never orders");mem[0x3010]=1;
 gen::throwing=true;bool itemCaught=false;try{run(64);}catch(const std::runtime_error&){itemCaught=true;}gen::throwing=false;
 check(itemCaught&&mem[0x2114]==1&&mem[0x8004]==0x236&&!hle::CurrentNativeTouchToken(),
   "item exception propagates and restores scopes");
 auto itemReentrantRight=gen::right;gen::reenter=true;run(65);
 check(gen::right==itemReentrantRight+1&&mem[0x2114]==1,"item duplicate picker never duplicates raw dispatch");

}
