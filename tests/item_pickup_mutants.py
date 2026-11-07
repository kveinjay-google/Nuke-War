"""Original CItem contextual command routing; no synthetic inventory writes."""
def m(n,file,old,new,expect):
 return dict(id=f'IOS-ITEM{n}',milestone='IOS',area='native item pickup',file='platform/ios/game/'+file,test='ios-touch-context',fault=expect,old=old,new=new,expect='FAIL '+expect)
ITEM_MUTANTS=[
 m(1,'TouchContext.h','if(vt==0x6F9320B4)return true;','if(vt==0x6F9320B8)return true;','owned hero item tap uses original right pickup'),
 m(2,'TouchContext.h','if(commandPickerOnly)return true;','if(commandPickerOnly)return worker;','owned hero picker matches original right filters'),
 m(3,'TouchContext.h','if(owner!=slot)continue;','if(false)continue;','foreign hero cannot order item pickup'),
 m(4,'TouchGameTarget.cpp','if(commandPick)Wr32(request+4,flags&~0x24u);','if(commandPick)Wr32(request+4,flags&~0x20u);','native worker tree picker includes destructibles'),
 m(5,'TouchGameTarget.cpp','frame->token && frame->button==1 && (frame->target || c.eax==2)','frame->button==1 && (frame->target || c.eax==2)','untagged physical left unaffected'),
]
