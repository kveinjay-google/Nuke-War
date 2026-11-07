"""Hidden controls must not claim newly exposed world terrain."""
HIDDEN_HUD_INPUT_TESTS = {'ios-hidden-hud-input': 'test_ios_hidden_hud_input.py'}
HIDDEN_HUD_INPUT_MUTANTS = [
 dict(id='HUD-INPUT-INVENTORY', milestone='IOS', area='hidden HUD input', file='platform/ios/game/TouchControls.mm', test='ios-hidden-hud-input',
      old='- (std::optional<refrozen::ios::popup::InventoryHit>)inventoryAt:(CGPoint)point {\n  if(hud::current().active)return std::nullopt;',
      new='- (std::optional<refrozen::ios::popup::InventoryHit>)inventoryAt:(CGPoint)point {',
      expect='hidden inventory never claims expanded terrain'),
 dict(id='HUD-INPUT-SKILL', milestone='IOS', area='hidden HUD input', file='platform/ios/game/TouchControls.mm', test='ios-hidden-hud-input',
      old='- (std::optional<refrozen::ios::popup::State>)commandAt:(CGPoint)point {\n  if(hud::current().active)return std::nullopt;',
      new='- (std::optional<refrozen::ios::popup::State>)commandAt:(CGPoint)point {',
      expect='hidden skill never claims expanded terrain'),
 dict(id='HUD-INPUT-MAP', milestone='IOS', area='hidden HUD input', file='platform/ios/game/TouchControls.mm', test='ios-hidden-hud-input',
      old='layout.active?hud::inside(layout.mapDestination,*p):popup::surfaceMinimap(*p)',
      new='popup::surfaceMinimap(*p)', expect='hidden old minimap is pannable terrain'),
 dict(id='HUD-INPUT-INVERSE', milestone='IOS', area='hidden HUD input', file='platform/ios/game/TouchControls.mm', test='ios-hidden-hud-input',
      old='return p?std::optional(hud::current().source(*p)):std::nullopt;',
      new='return p;', expect='detached minimap inverse applies once'),
]
