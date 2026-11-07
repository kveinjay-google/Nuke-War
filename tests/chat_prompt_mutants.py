"""Chat UI faults use the explicit simulator gate, byte faults the host gate."""
CHAT_TEXT_MUTANTS = [
 dict(id="IOS-CHAT-BYTES",milestone="IOS",area="original chat limit",file="platform/ios/game/TouchTextInput.h",test="ios-touch-text",fault="allow 128 encoded chat bytes",old="data.length <= 127 ? data : nil",new="data.length <= 128 ? data : nil",expect="chat rejects 128 bytes"),
 dict(id="IOS-CHAT-ACP",milestone="IOS",area="original chat limit",file="platform/ios/game/TouchTextInput.h",test="ios-touch-text",fault="count UTF16 characters instead of ACP bytes",old="data.length <= 127 ? data : nil",new="text.length <= 127 ? data : nil",expect="chat bounds encoded bytes not characters"),
]

# Like other real UIKit gates, these need an explicit local simulator/fixtures.
CHAT_UI_MUTANTS = [
 dict(id="CHAT-UI-OPEN",old='if([button.actionID isEqual:@"chat"]){[self presentTextInput:YES];return;}',new='if([button.actionID isEqual:@"chat"]){return;}',expect="input button opens native editor directly"),
 dict(id="CHAT-UI-CANCEL",old='if(chat&&owner){[owner sendKey:SDL_SCANCODE_ESCAPE down:YES];[owner sendKey:SDL_SCANCODE_ESCAPE down:NO];}',new='if(chat&&owner){[owner sendKey:SDL_SCANCODE_RETURN down:YES];[owner sendKey:SDL_SCANCODE_RETURN down:NO];}',expect="chat ordered Return Escape bytes Return"),
 dict(id="CHAT-UI-SEND",old='if(chat){[owner sendKey:SDL_SCANCODE_RETURN down:YES];[owner sendKey:SDL_SCANCODE_RETURN down:NO];}',new='if(chat){[owner sendKey:SDL_SCANCODE_ESCAPE down:YES];[owner sendKey:SDL_SCANCODE_ESCAPE down:NO];}',expect="chat ordered Return Escape bytes Return"),
]

CHAT_EDGE_MUTANTS = [
 dict(id="CHAT-UI-WINDOW",old='if(!controller||controller.presentedViewController||!SDL_GetWindowFromID(self.sdlID))return;',new='if(!controller||controller.presentedViewController)return;',expect="chat dead-window guard emits no Return"),
 dict(id="CHAT-UI-MODAL",old='if(!controller||controller.presentedViewController||!SDL_GetWindowFromID(self.sdlID))return;',new='if(!controller||!SDL_GetWindowFromID(self.sdlID))return;',expect="chat modal guard emits no Return"),
 dict(id="CHAT-UI-VALIDATE",old='BOOL valid=(chat?RFEncodeTouchChatText(field.text,recomp::GuestAcp()):RFEncodeTouchText(field.text,recomp::GuestAcp()))!=nil;',new='BOOL valid=RFEncodeTouchText(field.text,recomp::GuestAcp())!=nil;',expect="128 encoded bytes cannot send"),
 dict(id="CHAT-UI-PARTIAL",old='if(chat){[owner sendKey:SDL_SCANCODE_ESCAPE down:YES];[owner sendKey:SDL_SCANCODE_ESCAPE down:NO];}return;',new='if(chat){[owner sendKey:SDL_SCANCODE_ESCAPE down:YES];[owner sendKey:SDL_SCANCODE_ESCAPE down:NO];}break;',expect="chat rejected byte cancels without submit"),
 dict(id="CHAT-UI-ABORT",old='if(chat){[owner sendKey:SDL_SCANCODE_ESCAPE down:YES];[owner sendKey:SDL_SCANCODE_ESCAPE down:NO];}return;',new='if(chat){[owner sendKey:SDL_SCANCODE_RETURN down:YES];[owner sendKey:SDL_SCANCODE_RETURN down:NO];}return;',expect="chat rejected byte cancels without submit"),
]
