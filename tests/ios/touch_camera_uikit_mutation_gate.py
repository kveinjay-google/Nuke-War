#!/usr/bin/env python3
"""Real UIKit camera fault injection in isolated source copies, simulator only."""
from pathlib import Path
import argparse, hashlib, json, os, shutil, subprocess, sys
ROOT=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser()
p.add_argument('--simulator',required=True)
p.add_argument('--fixtures',type=Path,required=True)
p.add_argument('--only',nargs='+',help='Run a focused subset after preserving earlier identical-source results')
a=p.parse_args()
source=ROOT/'platform/ios/game'
scratch=ROOT/'build/touch-camera-uikit-mutation'
scratch.mkdir(parents=True,exist_ok=True)
files=[x for x in source.iterdir() if x.suffix in ('.mm','.cpp','.h','.inc')]
original={x.name:x.read_bytes() for x in files}
for name,data in original.items():(scratch/name).write_bytes(data)
command=[sys.executable,'-I',str(ROOT/'tests/test_ios_touch_layout_ui.py'),
 '--simulator',a.simulator,'--fixtures',str(a.fixtures.resolve()),'--language','zh','--production-bridge']
def run(name,env):
 r=subprocess.run(command,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=150)
 (scratch/(name+'.log')).write_text(r.stdout)
 return r
baseline=run('baseline',os.environ.copy())
assert baseline.returncode==0,baseline.stdout
mutants=[
 ('STICK-UI-DIRECT','RFJoystickGesture* direct=[[RFJoystickGesture alloc]initWithStick:(RFJoystickButton*)b];direct.delegate=self;[b addGestureRecognizer:direct];',
  '/* missing direct recognizer */', 'camera stick owns direct recognizer instead of UIButton tracking hooks'),
 ('STICK-UI-MOVE','[self.stick updateTouch:_finger];','/* movement not delivered */',
  'moving stick centre claims direct camera input'),
 ('STICK-UI-CANCEL','[self releaseStick];self.state=UIGestureRecognizerStateCancelled;',
  'self.state=UIGestureRecognizerStateCancelled;', 'direct stick cancellation releases camera and follow gate'),
 ('CAM-UI-BATCH','[self.owner outputs:_gesture.moveMany(changed)];',
  'for(auto [id,p]:changed)[self.owner outputs:_gesture.move(id,p)];',
  'UIKit paired translation never pinches or clicks on finger lift'),
 ('CAM-UI-RELEASE','for(auto b:mouse)[self mouse:b down:NO tap:NO];',
  'for(auto b:mouse){(void)b;}', 'UIKit lifecycle releases camera middle once'),
 ('CAM-UI-STICK','SetCameraStick(stick.displacement.x,stick.displacement.y);',
  'SetCameraStick(0,0);',
  'UIKit stick publishes analog sample without duplicate arrows'),
 ('CAM-UI-ZOOM','wheel.wheel.y=e.code;', 'wheel.wheel.y=-e.code;',
  'UIKit pinch emits native wheel with matching zoom direction'),
 ('POLISH-UI-WIDE','height=aspect>=1?side/aspect:side','height=side',
  'UIKit wide map frame fits content aspect'),
 ('POLISH-UI-TALL','width=aspect>=1?side:side*aspect','width=side',
  'UIKit tall map frame fits content aspect'),
 ('POLISH-UI-SAVED','placeSized(n?RFPoint{[n[0] doubleValue],[n[1] doubleValue]}:preferred',
  'placeSized(preferred', 'saved custom layout overrides recommendation'),
 ('POLISH-UI-PRESET','[self.preferences[@"positions"] removeAllObjects];',
  '/* recommendation does nothing */', 'recommendation resets positions only on explicit action'),
 ('POLISH-UI-PRESS','CGAffineTransformMakeScale(.96,.96)',
  'CGAffineTransformIdentity', 'press feedback scales gently'),
 ('POLISH-UI-SIZE','side*1.26:side','side:side',
  'primary attack larger and below secondary command arc'),

 ('PALETTE-UI-SIZE','safe.size.width*.56','safe.size.width*.43',
  'palette expands with screen size'),
 ('PALETTE-UI-DRAG','[b addGestureRecognizer:drag];\n    [self.paletteScroll.panGestureRecognizer requireGestureRecognizerToFail:drag];',
  '/* palette has no drag recognizer */', 'reserve drag requires stationary hold before scrolling can become adding'),
 ('PALETTE-UI-HOLD','drag.minimumPressDuration=.35','drag.minimumPressDuration=0',
  'reserve drag requires stationary hold before scrolling can become adding'),
 ('PALETTE-UI-MOTION','drag.allowableMovement=10','drag.allowableMovement=1000',
  'reserve swipe movement fails unrecognized hold'),
 ('PALETTE-UI-TAP','// A swipe fails this stationary hold and belongs to scrolling.',
  '[b addTarget:self action:@selector(actionTap:) forControlEvents:UIControlEventTouchUpInside]; // incorrect tap addition',
  'reserve tap has no add action'),
 ('PALETTE-UI-DELEGATE','return self.editingLayout&&!self.palette.hidden;',
  'return NO;', 'layout editor accepts palette hold'),
 ('PALETTE-UI-TOUCHES','drag.cancelsTouchesInView=YES','drag.cancelsTouchesInView=NO',
  'reserve hold owns one finger and cancels button taps'),
 ('PALETTE-UI-REMOVE','BOOL remove=ActionFor(b.actionID)&&','BOOL remove=NO&&',
  'screen icon dropped in palette becomes hidden'),
 ('PALETTE-UI-IN','if(!CGRectContainsPoint(self.palette.frame,point)&&CGRectContainsPoint(safe,point))',
  'if(CGRectContainsPoint(self.palette.frame,point)&&CGRectContainsPoint(safe,point))',
  'drop inside palette does not add icon'),
 ('PALETTE-UI-EDGE','!CGRectContainsPoint(self.palette.frame,point)&&CGRectContainsPoint(safe,point)',
  '!CGRectContainsPoint(self.palette.frame,point)', 'outside safe area does not add icon'),
 ('PALETTE-UI-LEFT','if([self.preferences[@"left"] boolValue])n.x=1-n.x;\n      self.preferences',
  '/* drop point not mirrored */\n      self.preferences',
  'reserve drag adds at physical drop point with left hand layout'),
 ('PALETTE-UI-CANCEL','if(previous&&previous!=NSNull.null)self.preferences[@"positions"][b.actionID]=previous;',
  'if(previous&&previous!=NSNull.null){ /* lost rollback */ }',
  'cancelled screen drag restores position and visibility'),
 ('PALETTE-UI-NEIGHBORS','for(const auto& a:actions)if(a.group==action->group)self.preferences[@"hiddenIcons"][@(a.ident)]=@YES;',
  'for(const auto& a:actions)if(a.group==action->group&&!([ident isEqual:@"skillQ"]&&[self.preferences[@"left"] boolValue]))self.preferences[@"hiddenIcons"][@(a.ident)]=@YES;', 'adding reserve icon keeps group neighbors hidden'),
 ('PALETTE-UI-PREVIEW','[self.editPreview removeFromSuperview];self.editPreview=nil;\n  }\n}\n- (UILabel*)label:',
  '/* leaked drag preview */\n  }\n}\n- (UILabel*)label:', 'palette drag cleans preview'),
]
if a.only:
 assert set(a.only)<=set(m[0] for m in mutants),'unknown mutant id'
 mutants=[m for m in mutants if m[0] in a.only]
results=[]
try:
 for ident,old,new,expected in mutants:
  text=original['TouchControls.mm'].decode()
  assert text.count(old)==1,(ident,text.count(old))
  (scratch/'TouchControls.mm').write_text(text.replace(old,new))
  try:r=run(ident,dict(os.environ,REFROZEN_TOUCH_SOURCE=str(scratch)))
  finally:(scratch/'TouchControls.mm').write_bytes(original['TouchControls.mm'])
  assert r.returncode!=0 and expected in r.stdout,(ident,r.stdout)
  receipt=dict(id=ident,status='KILLED',baseline_exit=baseline.returncode,mutant_exit=r.returncode,expected=expected)
  results.append(receipt)
  print(json.dumps(receipt),flush=True)
finally:
 identity={name:dict(sha256=hashlib.sha256(data).hexdigest(),production_unchanged=(source/name).read_bytes()==data,scratch_restored=(scratch/name).read_bytes()==data) for name,data in original.items()}
 (scratch/'identity.json').write_text(json.dumps(identity,indent=2)+'\n')
 (scratch/'results.json').write_text(json.dumps(results,indent=2)+'\n')
 assert all(v['production_unchanged'] and v['scratch_restored'] for v in identity.values())
