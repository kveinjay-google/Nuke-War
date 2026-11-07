// Ring semantics independently decoded from original 126a 6F6C6040/60B0:
// 16 slots, one empty; collision discards head; 6130 rewrites timestamp only.
#include "platform/ios/game/TouchQueueProvenance.h"
#include <array>
#include <cstdio>
#include <stdexcept>
#include <type_traits>
using namespace refrozen::touch;
int failures=0;
void check(const char* name,bool ok){std::printf("%s %s\n",ok?"ok":"FAIL",name);failures+=!ok;}
int main(){
 // Explicit dispatch scope must restore the outer token after unknown nested
 // callbacks and synchronous exceptions. Unknown nested input must mask it.
 TouchDispatchProvenance dispatch;
 check("dispatch-default-unknown",dispatch.token()==0);
 {
  TouchDispatchProvenance::Scope outer(dispatch,201);
  check("dispatch-explicit-token",dispatch.token()==201);
  {
   TouchDispatchProvenance::Scope unknown(dispatch,0);
   check("dispatch-unknown-masks-outer",dispatch.token()==0);
   TouchDispatchProvenance::Scope inner(dispatch,202);
   check("dispatch-nested-token",dispatch.token()==202);
  }
  check("dispatch-restores-outer",dispatch.token()==201);
  try {
   TouchDispatchProvenance::Scope throwing(dispatch,203);
   throw std::runtime_error("synchronous diagnostic");
  } catch (const std::runtime_error&) {}
  check("dispatch-exception-restores",dispatch.token()==201);
  TouchDispatchProvenance separate;
  check("dispatch-independent-contexts",separate.token()==0);
 }
 check("dispatch-clears-after-return",dispatch.token()==0);
 static_assert(!std::is_copy_constructible_v<TouchDispatchProvenance::Scope>);
 static_assert(!std::is_move_constructible_v<TouchDispatchProvenance::Scope>);
 static_assert(!std::is_copy_constructible_v<TouchDispatchProvenance>);
 TouchQueueProvenance q;
 const TouchQueueProvenance::Payload down{9,1,470,185,0};
 auto stamped=down;stamped[4]=19361;
 q.enqueue(3,3,down,101);
 check("timestamp-is-not-identity",q.dequeue(3,4,stamped)==101);
 check("consume-once",q.dequeue(3,4,stamped)==0);
 // Identical successive clicks occupy separate slots and carry separate tokens.
 q.enqueue(4,4,down,102);q.enqueue(4,5,down,103);
 check("identical-payload-distinct-tokens",q.dequeue(4,6,down)==102&&q.dequeue(5,6,down)==103);
 q.enqueue(15,15,down,104);
 check("slot15-before-wrap",q.dequeue(15,0,down)==104);
 q.enqueue(0,0,down,105);
 check("slot0-after-wrap",q.dequeue(0,1,down)==105);
 q.enqueue(2,2,down,106);auto edited=down;edited[2]=471;
 check("edited-payload-fails-closed",q.dequeue(2,3,edited)==0&&q.dequeue(2,3,down)==0);
 q.enqueue(6,6,down,107);auto release=down;release[0]=13;
 q.enqueue(6,6,release,0);
 check("physical-input-clears-slot",q.dequeue(6,7,down)==0);
 // A full ring advances head from 0 to 1 before storing at tail15.
 q.enqueue(0,0,down,108);q.enqueue(0,15,down,109);
 check("overflow-drops-oldest",q.dequeue(0,1,down)==0&&q.dequeue(15,0,down)==109);
 q.enqueue(8,8,down,110);
 check("empty-does-not-consume",q.dequeue(8,8,down)==0&&q.dequeue(8,9,down)==110);
 q.enqueue(9,9,down,111);q.reset();
 check("reset-clears-lifetime",q.dequeue(9,10,down)==0);
 q.enqueue(10,10,down,112);q.enqueue(16,0,down,113);
 check("invalid-enqueue-clears-lifetime",q.dequeue(10,11,down)==0);
 q.enqueue(11,11,down,114);
 check("invalid-dequeue-clears-lifetime",q.dequeue(0xffffffff,0,down)==0&&q.dequeue(11,12,down)==0);
 TouchQueueProvenance other;q.enqueue(12,12,down,115);
 check("independent-queues",other.dequeue(12,13,down)==0&&q.dequeue(12,13,down)==115);
 // Explicit provenance must cross the queue while synchronous nested physical
 // callbacks remain unknown. No payload lookup can distinguish identical input.
 q.reset();
 {
  TouchDispatchProvenance::Scope tap(dispatch,301);
  q.enqueue(0,0,down,dispatch.token());
  {
   TouchDispatchProvenance::Scope physical(dispatch,0);
   q.enqueue(0,1,down,dispatch.token());
  }
  q.enqueue(0,2,down,dispatch.token());
 }
 check("nested-dispatch-ring-order",q.dequeue(0,3,down)==301&&
       q.dequeue(1,3,down)==0&&q.dequeue(2,3,down)==301);
 check("queued-token-does-not-activate-context",dispatch.token()==0);
 // Unknown nonbutton events must also overwrite; no timestamp/coordinate lookup.
 q.enqueue(13,13,down,116);auto key=down;key[0]=7;q.enqueue(13,13,key,0);
 check("nonbutton-clears-slot",q.dequeue(13,14,down)==0);
 return failures?1:0;
}
