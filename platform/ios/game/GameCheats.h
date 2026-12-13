#pragma once
#include <array>
#include <cstdint>
#include <mutex>
#include <optional>
#include <string>
#include <string_view>
namespace refrozen::ios {
enum class CheatArgument {None, Amount, Hour, Campaign};
struct CheatEntry {const char* command;const char* zh;const char* en;CheatArgument argument;bool destructive=false;};
inline constexpr std::array<CheatEntry,22> cheatCatalogue{{
 {"greedisgood","增加黄金和木材","Add gold & lumber",CheatArgument::Amount},
 {"keysersoze","增加黄金","Add gold",CheatArgument::Amount},
 {"leafittome","增加木材","Add lumber",CheatArgument::Amount},
 {"warpten","快速生产与建造","Fast production & construction",CheatArgument::None},
 {"iseedeadpeople","地图全开 · 切换","Reveal map · Toggle",CheatArgument::None},
 {"whosyourdaddy","无敌","Invincibility",CheatArgument::None},
 {"thereisnospoon","无限魔法 · 切换","Unlimited mana · Toggle",CheatArgument::None},
 {"pointbreak","忽略食物供给 · 切换","Ignore food supply · Toggle",CheatArgument::None},
 {"strengthandhonor","失败后继续 · 切换","Keep playing after defeat · Toggle",CheatArgument::None},
 {"itvexesme","禁止自动胜利 · 切换","Disable victory conditions · Toggle",CheatArgument::None},
 {"whoisjohngalt","快速研究 · 切换","Fast research · Toggle",CheatArgument::None},
 {"sharpandshiny","升级科技","Upgrade technologies",CheatArgument::None},
 {"synergy","解除科技树限制 · 切换","Bypass tech requirements · Toggle",CheatArgument::None},
 {"riseandshine","切换到黎明","Set dawn",CheatArgument::None},
 {"lightsout","切换到黄昏","Set dusk",CheatArgument::None},
 {"daylightsavings","设置游戏时间","Set time of day",CheatArgument::Hour},
 {"iocainepowder","快速死亡 · 切换","Fast death · Toggle",CheatArgument::None},
 {"thedudeabides","重置技能冷却","Reset ability cooldowns",CheatArgument::None},
 {"tenthleveltaurenchieftain","播放原版彩蛋音乐","Play original bonus music",CheatArgument::None},
 {"motherland","战役跳关","Jump to campaign chapter",CheatArgument::Campaign,true},
 {"allyourbasearebelongtous","直接胜利","Instant victory",CheatArgument::None,true},
 {"somebodysetusupthebomb","直接失败","Instant defeat",CheatArgument::None,true}
}};
// One entry per original switch: production and construction must not be two
// independently labelled toggles for the same warpten command.
inline constexpr std::array<size_t,6> cheatQuickActions{5,3,7,0,4,6};
inline constexpr bool isQuickCheat(size_t index){for(auto i:cheatQuickActions)if(i==index)return true;return false;}
inline std::optional<std::string> buildCheat(size_t index,std::string_view parameter,unsigned race){
 if(index>=cheatCatalogue.size())return {};
 const auto& entry=cheatCatalogue[index];std::string command=entry.command;
 if(entry.argument==CheatArgument::None)return command;
 if(parameter.empty()||parameter.size()>7)return {};
 uint32_t number=0;for(char c:parameter){if(c<'0'||c>'9')return {};number=number*10+unsigned(c-'0');}
 if(entry.argument==CheatArgument::Amount&&(number==0||number>1000000))return {};
 if(entry.argument==CheatArgument::Hour&&number>24)return {};
 if(entry.argument==CheatArgument::Campaign){
  if(race>=4||number==0||number>12)return {};
  constexpr const char* races[]={"human","orc","undead","nightelf"};command+=' ';command+=races[race];
 }
 return command+' '+std::to_string(number);
}
enum class CheatAvailability {NotMap, Ready, Network, Replay};
enum class CheatResult {None, Pending, Accepted, Unrecognized, Cancelled, Failed};
struct CheatSnapshot {uint64_t epoch=0,serial=0;CheatAvailability availability=CheatAvailability::NotMap;CheatResult result=CheatResult::None;size_t index=0;};
class CheatSession {
public:
 struct Request {uint64_t epoch,serial;size_t index;std::string command;};
 CheatSnapshot snapshot(){std::lock_guard lock(mutex_);return snapshot_;}
 void reset(){std::lock_guard lock(mutex_);invalidate();map_=state_=owner_=0;snapshot_.availability=CheatAvailability::NotMap;}
 // Only called by the original guest input owner, never UIKit.
 void observe(uint32_t map,uint32_t state,uint32_t owner,CheatAvailability availability){
  std::lock_guard lock(mutex_);
  if(map!=map_||state!=state_||owner!=owner_||availability!=snapshot_.availability){invalidate();map_=map;state_=state;owner_=owner;snapshot_.availability=availability;}
 }
 bool submit(uint64_t epoch,size_t index,std::string_view parameter,unsigned race){
  auto command=buildCheat(index,parameter,race);if(!command)return false;
  std::lock_guard lock(mutex_);
  if(epoch!=snapshot_.epoch||snapshot_.availability!=CheatAvailability::Ready||busy_)return false;
  busy_=true;++snapshot_.serial;snapshot_.index=index;snapshot_.result=CheatResult::Pending;
  pending_=Request{epoch,snapshot_.serial,index,std::move(*command)};return true;
 }
 std::optional<Request> take(){std::lock_guard lock(mutex_);auto request=std::move(pending_);pending_.reset();return request;}
 void finish(const Request& request,CheatResult result){std::lock_guard lock(mutex_);if(request.epoch==snapshot_.epoch&&request.serial==snapshot_.serial){snapshot_.result=result;busy_=false;}}
private:
 void invalidate(){++snapshot_.epoch;pending_.reset();busy_=false;if(snapshot_.result==CheatResult::Pending)snapshot_.result=CheatResult::Cancelled;}
 std::mutex mutex_;CheatSnapshot snapshot_;uint32_t map_=0,state_=0,owner_=0;bool busy_=false;std::optional<Request> pending_;
};
inline CheatSession gameCheats;
}
