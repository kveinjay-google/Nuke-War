#include "InventoryTouchModel.h"
#include "inventory_fixture.h"
#include <cstdio>
#include <cstdlib>
using namespace refrozen::ios::popup;
void check(bool ok,const char* why){if(!ok){fprintf(stderr,"FAIL %s\n",why);exit(1);}}
int main(){
 InventoryGesture g;
 g.begin({100,100},1000);check(g.end({101,102},1100)==InventoryGesture::Use,"inventory tap uses item instead of dropping");
 g.begin({100,100},1000);g.move({100,100},1550);g.move({200,200},1600);
 check(g.end({300,300},1700)==InventoryGesture::Drop,"hold then drag releases drop target");
 g.begin({100,100},1000);g.move({110,100},1100);check(g.end({300,300},1700)==InventoryGesture::Drop,"direct inventory drag drops without hold delay");
 g.begin({100,100},1000);g.cancel();check(g.end({101,102},1100)==InventoryGesture::None,"second finger and lifecycle cancel inventory");
 g.begin({100,100},1000);check(g.end({300,300},1700)==InventoryGesture::None,"final jump without observed hold never drops");
 g.begin({100,100},1000);g.move({NAN,100},1600);check(g.end({100,100},1700)==InventoryGesture::None,"nonfinite inventory point rejected");
 g.begin({100,100},1000);check(g.inspect(),"inventory hold inspects once");check(!g.inspect(),"inventory repeated hold never repeats inspection");
 check(g.end({101,102},1600)==InventoryGesture::None,"inventory inspection release never arms drop");
 g.begin({100,100},1000);check(g.end({101,102},1600)==InventoryGesture::None,"late timer never turns long hold into drop");
 g.begin({100,100},1000);check(g.inspect(),"inventory inspection before drag");g.move({200,200},1600);
 check(g.end({300,300},1700)==InventoryGesture::Drop,"inspected item can still be dragged");
 g.begin({100,100},1000);g.move({110,100},1100);check(!g.inspect(),"early movement cancels inventory inspection");
 g.begin({100,100},1000);g.cancel();check(!g.inspect(),"cancelled inventory never inspects");
 g.begin({100,100},1000);g.move({NAN,100},1100);check(g.end({100,100},1200)==InventoryGesture::None,"nonfinite inventory point rejected");
 g.begin({100,100},1000);g.move({150,100},1100);g.move({100,100},1200);check(g.end({100,100},1250)==InventoryGesture::None,"drag back to origin cancels without use");
 std::map<uint32_t,uint32_t> m;inventoryFixture(m);
 auto read=[&](uint32_t p,uint32_t& v){auto i=m.find(p);if(i==m.end())return false;v=i->second;return true;};
 auto inv=readInventory(read);check(inv.valid&&inv.cells[5].button==0x33a00,"six actual inventory frames and slot order");
 check(contains(inv.cells[0].rect,{.55,.77})&&contains(inv.world,{.5,.5}),"inventory and world geometry converted independently");
 check(occupied({inv,5}),"sixth inventory slot usable");
 InventoryHit hit{inv,0};check(occupied(hit),"occupied inventory accepted");hit.slot=6;check(!occupied(hit),"inventory slot bound");
 check(inventoryDestination({inv,0},{.5,.5}),"world remains valid item target");
 check(inventoryDestination({inv,0},{.59,.77}),"other occupied inventory slot accepts rearrange");
 auto emptyDestination=inv;emptyDestination.cells[1].type=0;emptyDestination.cells[1].reference={UINT32_MAX,UINT32_MAX};
 check(inventoryDestination({emptyDestination,0},{.59,.77}),"empty inventory slot accepts rearrange");
 check(!inventoryDestination({inv,0},{.55,.77}),"source inventory slot rejects self drop");
 check(!inventoryDestination({inv,0},{.4,.9})&&!inventoryDestination({inv,0},{NAN,.77}),"unrelated HUD and nonfinite item targets rejected");
 m[0x32000]=0;check(!occupied({readInventory(read),0}),"empty inventory cannot arm drop");inventoryFixture(m);
 m[0x40070]=m[0x40074]=0xffffffff;check(!occupied({readInventory(read),0}),"empty item reference cannot arm drop");inventoryFixture(m);
 m[0x40074]++;check(!(readInventory(read)==inv),"item generation included in inventory lease");inventoryFixture(m);
 m[0x31090]=0;check(!readInventory(read).valid,"hidden inventory rejected");inventoryFixture(m);
 m[0x3112c]=0xffffffff;check(!readInventory(read).valid,"inventory count bounded before traversal");inventoryFixture(m);
 m[0x11b4]=0x9004;check(!readInventory(read).valid,"targeting never starts another inventory transaction");inventoryFixture(m);
 check(inventoryTargetMode(read,0x1000)==0x9004,"original target controller identity");
 m[0x11b4]=0x9004;check(readInventory(read,0x9004)==inv,"target phase preserves inventory identity");
 check(!readInventory(read,0x9010).valid,"target phase requires exact active controller");
 m[0x9004]++;check(!inventoryTargetMode(read,0x1000),"target controller class revalidated");inventoryFixture(m);
 m[0x35130]=std::bit_cast<uint32_t>(NAN);check(!readInventory(read).valid,"nonfinite world geometry rejected");inventoryFixture(m);
 m[0x35138]=0;check(!readInventory(read).valid,"empty world geometry rejected");inventoryFixture(m);
 m[0x35134]=std::bit_cast<uint32_t>(.8f);check(!readInventory(read).valid,"out of screen world rejected");inventoryFixture(m);
 m[0x13bc]=0xffffff00;check(!readInventory(read).valid,"world address overflow rejected");inventoryFixture(m);
 m[0x31130]=0xfffffff0;check(!readInventory(read).valid,"inventory address overflow rejected");
 puts("PASS inventory finger intents and pinned layout reader");
}
