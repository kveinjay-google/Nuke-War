"""Original-command boundary faults; effects remain subject to device acceptance."""
CHEAT_TESTS={'ios-game-cheats':'test_ios_game_cheats.py'}
def mutant(number,file,old,new,expect):
    return dict(id=f'IOS-CHEAT{number}',milestone='IOS',area='offline original cheats',
                file='platform/ios/game/'+file,test='ios-game-cheats',fault=expect,
                old=old,new=new,expect='FAIL '+expect)
CHEAT_MUTANTS=[
 mutant(1,'GameCheats.h','"greedisgood","增加','"greedisbad","增加','original command spelling and parameters'),
 mutant(2,'GameCheats.h','number>1000000','number>2000000','bounded decimal parameter'),
 mutant(3,'GameCheats.h','epoch!=snapshot_.epoch||snapshot_.availability','false||snapshot_.availability','old map epoch rejected while ready'),
 mutant(4,'GameCheats.h','||busy_)','||false)','bounded queue'),
 mutant(5,'GameCheatBridge.cpp','const bool network=c.eax!=0','const bool network=false','network guard at execution'),
 mutant(6,'GameCheatBridge.cpp','availability=c.eax?CheatAvailability::Replay:CheatAvailability::Ready','availability=CheatAvailability::Ready','replay guard'),
 mutant(7,'GameCheatBridge.cpp','if(owner&&owner!=thread->tid)return;','if(false)return;','owner thread guard'),
 mutant(8,'GameCheatBridge.cpp','~Restore(){c=saved;}','~Restore(){}','complete context restored'),
 mutant(9,'GameCheatBridge.cpp','c.eax?CheatResult::Accepted:CheatResult::Unrecognized','CheatResult::Accepted','guest rejection not success'),
 mutant(10,'GameCheats.h','++snapshot_.epoch;pending_.reset();busy_=false;','++snapshot_.epoch;busy_=false;','network guard at execution'),
 mutant(11,'GameCheatBridge.cpp','&&recomp::Rd32(map+0x3fc)','&&true','loading HUD rejected'),
 mutant(12,'GameCheatBridge.h','gameCheatOwner.store(0);','/* old owner retained */','process reset releases old owner'),
]
