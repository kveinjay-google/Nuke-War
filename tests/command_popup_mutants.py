"""Original TFT command routing invariants, runtime and model faults."""
POPUP_TESTS={'ios-command-popup':'test_ios_command_popup.py'}
def m(n,file,old,new,expect):
 return dict(id=f'IOS-POPUP{n}',milestone='IOS',area='original command popup',file=file,test='ios-command-popup',fault=expect,old=old,new=new,expect='FAIL '+expect)
p='platform/ios/game/'
r='tools/x86recomp/src/runtime/hle/user32_window.cpp'
POPUP_MUTANTS=[
 m(1,p+'CommandPopupModel.h','row*4+col','col*3+row','four columns three rows row-major indexing'),
 m(2,p+'CommandPopupModel.h','0x10,u.generation','0x0c,u.generation','selection generation captured'),
 m(3,p+'CommandPopupModel.h','i<cell.words.size()','i<0u','changed command page invalidates old command'),
 m(4,p+'CommandPopupModel.h','now-born_>750','now-born_>1500','750ms deadline enforced'),
 m(5,p+'CommandPopupModel.h','   id_=0;','   /* replay stays live */','replay rejected'),
 m(6,p+'CommandPopup.cpp','if(now<nextCapture){','if(now<nextCapture && false){','capture limited to four Hz'),
 m(7,p+'CommandPopup.cpp','if(!found)return;','if(!found && false)return;','unselected object cannot anchor'),
 m(8,p+'CommandPopup.cpp','if(!(readState(read)==state))return;','if(false)return;','selection changed during readback cannot publish'),
 m(9,r,'w->tid!=CurrentThread()->tid||w->wndproc!=proc','false||w->wndproc!=proc','foreign owner rejected'),
 m(10,r,'c=saved;g_mouse_x=x;g_mouse_y=y;','g_mouse_x=x;g_mouse_y=y;','all context and pointer/key state restored'),
 m(11,r,'CallGuest(c,proc,{hwnd,downMessage+1,MouseKeys(),lp});','/* omitted up */','original move down up and key state'),
 m(12,p+'CommandPopup.cpp','if(!state.valid)return;','if(!state.valid){dismiss();return;}','release normal mode anchors selected target'),
 m(13,p+'CommandPopupModel.h','if(bottom-h<safe.top)return {};','if(bottom-h<safe.top)return {safe.left,roof.y,safe.left+w,roof.y+h};','insufficient roof clearance never flips over building'),
 m(14,p+'CommandPopupRoof.h','top=std::min(top,point->y);','top=std::max(top,point->y);','visible mesh roof excludes empty box corners and hidden geometry'),
 m(15,p+'CommandPopupRoof.h','+m[9+i];','+(i==2 && m[9+i]>10?10:m[9+i]);','zoom distance updates mesh roof'),
 m(16,p+'CommandPopupRoof.h','m[i]*p[0]','m[i]*p[0]*(i==1?0.:1.)','animated palette rotation updates actual vertices'),
 m(17,p+'CommandPopup.cpp','point=*roof;','/* use original tap */','bridge uses actual model roof not tapped center'),
 m(18,p+'CommandPopupRoof.h','if(!(color>>24)||!n)continue;','if(!n)continue;','visible mesh roof excludes empty box corners and hidden geometry'),
 m(19,p+'CommandPopupRoof.h','v.bone=uint8_t(packed>>((offset&3)*8));','v.bone=0;','per-vertex byte indices select correct world skin matrix'),
 m(21,p+'CommandPopup.cpp','image.reset();pending.reset();pendingWindow=0;pendingFrame.reset();nextCapture=0;\n  return;',
   'clear();\n  return;','normal selection restores popup without another pick'),
 m(22,p+'CommandPopup.cpp','image.reset();pending.reset();pendingWindow=0;pendingFrame.reset();nextCapture=0;\n  return;',
   'image.reset();nextCapture=0;\n  return;','temporary mode cancels outstanding command'),
 m(23,p+'CommandPopup.cpp','if(!value){recomp::hle::CancelNativeTargetTap();image.reset();pending.reset();pendingWindow=0;pendingFrame.reset();nextCapture=0;}',
   'if(!value)clear();','same selection restores after overlay suspension without another pick'),
 m(25,p+'CommandPopup.cpp','pendingWindow=0;button=pendingButton;',
   'pendingWindow=0;button=pendingButton==3?1:pendingButton;','right popup hold reaches original helper'),
 m(26,r,'const uint32_t downMessage=button==3?0x204:WM_LBUTTONDOWN;',
   'const uint32_t downMessage=WM_LBUTTONDOWN;','right command has original Win32 messages and MK_RBUTTON'),
 m(27,p+'CommandPopupRoof.h','if(saved)p=transform(bodyTransform,p);','if(false)p=transform(bodyTransform,p);','stable body roof ignores animated effect bones'),
 m(28,p+'CommandPopupRoof.h','if(!shape.included)continue;','if(!shape.included&&!(color>>24))continue;','flashing effect geoset never changes stable roof'),
 m(29,p+'CommandPopup.cpp','moved->anchor=*roof;','moved->anchor=*roof;moved->bgra=std::make_shared<const std::vector<uint8_t>>(*image->bgra);','moving panel shares immutable pixels without frame copies'),
 m(30,p+'PopupIdle.h','now-last_<3000','now-last_<6000','three second idle hides panel'),
 m(31,p+'PopupIdle.h','activation_=activation;last_=now;','activation_=activation;if(activation<2)last_=now;','same unit new activation reopens panel'),
 m(32,p+'PopupIdle.h','if(touching)last_=now;','/* hold does not refresh idle */','release after hold renews idle timeout'),
 m(33,p+'PopupIdle.h','!autoHide||touching||','(autoHide&&false)||touching||','auto hide disabled retains panel'),
 m(34,p+'CommandPopup.cpp','if(std::abs(image->anchor.x-roof->x)>1e-7||std::abs(image->anchor.y-roof->y)>1e-7)','if(false)','roof position updates between pixel captures'),
 m(35,p+'CommandPopupModel.h','field(ui,0x3c0,map)','field(ui,0x3f4,map)','minimap frame uses original bottom left top right'),
 m(36,p+'CommandPopupModel.h','vt!=0x6F94002C','vt==0','time of day widget cannot impersonate minimap'),
 m(37,p+'CommandPopup.cpp','enabled&&fresh(surfaceBorn)&&minimapRect&&contains','enabled&&minimapRect&&contains','expired minimap frame rejected'),
 m(38,p+'CommandPopup.cpp','minimapRect&&contains(*minimapRect,point)','minimapRect&&!contains(*minimapRect,point)','minimap navigation uses original frame without overhead anchor'),
 m(39,p+'CommandPopupModel.h','i<cell.command.size()','i<1u','same allocation changed order invalidates command lease'),
 m(40,p+'CommandPopupModel.h','||!state.cells[slot].occupied()','','empty militia slot cannot accept a command lease'),
 m(41,p+'CommandPopupModel.h','return visible&&words[10]','return words[10]','hidden original command cannot accept a command lease'),
 m(42,p+'CommandPopupModel.h','if(cell.command[0]!=0x6F93C8A4)return {};','if(false)return {};','foreign command data rejected'),
 m(43,p+'CommandPopupModel.h','vt!=0x6F93EBC4','vt==0xffffffff','foreign button rejected'),
 m(44,p+'CommandPopupModel.h','h=((count+3)/4)*48+8','h=152','six commands use two compact rows'),
 m(45,p+'CommandPopup.cpp','if(cell.occupied()&&point.x>=r.left','if(point.x>=r.left','empty original HUD cell rejects touch command'),
]

# Runs with UIKit and the production bridge in the visibility mutation gate.
POPUP_SUSPENSION_MUTANTS = [dict(
 id='IOS-POPUP24',file=p+'TouchControls.mm',test='test_ios_touch_layout_ui.py',
 old='- (void)releaseInputs {\n  refrozen::ios::popup::setEnabled(false);\n  [self.commandPopup removeFromSuperview];self.commandPopup=nil;',
 new='- (void)releaseInputs {\n  [self closeCommandPopup];',
 expect='settings close restores production popup without repick',
 production_bridge=True,
)]

POPUP_COMPACT_UI_MUTANTS = [
 dict(id='IOS-POPUP46',file=p+'CommandPopupPanel.inc',old='b.hidden=!frame->state.cells[i].occupied();',new='b.hidden=NO;',expect='militia empty original commands hidden'),
 dict(id='IOS-POPUP47',file=p+'CommandPopupPanel.inc',old='6+(packed%4)*48,6+(packed/4)*48',new='6+(i%4)*48,6+(i/4)*48',expect='militia command positions packed without terrain holes'),
 dict(id='IOS-POPUP48',file=p+'CommandPopupPanel.inc',old='[self intent:_commandGesture.end({0,0}) slot:unsigned(sender.tag)]',new='[self intent:_commandGesture.end({0,0}) slot:0]',expect='popup original slot routing'),
]
