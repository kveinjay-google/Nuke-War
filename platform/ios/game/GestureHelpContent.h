#pragma once
#import <Foundation/Foundation.h>

// Shared by the native reader and its Foundation-only tests. Stable action IDs
// describe the lesson sequence without coupling tests to a translated sentence.
namespace refrozen::ios::gesturehelp {
inline constexpr NSInteger pageCount=12;
inline NSInteger clampPage(NSInteger value){return value<0?0:(value>=pageCount?pageCount-1:value);}
inline NSInteger adjacentPage(NSInteger current,NSInteger direction){
  current=clampPage(current);
  return direction<0?clampPage(current-1):(direction>0?clampPage(current+1):current);
}
inline NSString* localized(BOOL english,NSString* zh,NSString* en){return english?en:zh;}
inline NSDictionary* step(NSString* action,NSString* text,NSString* gesture=@""){
  return @{@"action":action,@"text":text,@"gesture":gesture};
}
inline NSDictionary* lesson(NSString* identifier,NSString* title,NSString* before,
                            NSArray<NSDictionary*>* steps,NSArray<NSString*>* notes){
  return @{@"id":identifier,@"title":title,@"before":before,@"steps":steps,@"notes":notes};
}
inline NSArray<NSDictionary*>* pages(BOOL english,BOOL holdForAutocast){
  auto l=[english](NSString* zh,NSString* en){return localized(english,zh,en);};
  NSString* autocast=holdForAutocast
    ?l(@"在原版指令栏或头顶功能框的技能图标上，原地按住约 0.55 秒，切换原版右键功能（如自动施法或自动修理），再松手。",@"On a skill in the original command grid or overhead panel, hold still for about 0.55 seconds to toggle its original right-click action, such as autocast or auto-repair, then release.")
    :l(@"在原版指令栏或头顶功能框的技能图标上，向下滑动，切换原版右键功能（如自动施法或自动修理），再松手。",@"On a skill in the original command grid or overhead panel, swipe downward to toggle its original right-click action, such as autocast or auto-repair, then release.");
  NSString* inspect=holdForAutocast
    ?l(@"要查看说明，在同一图标上向下滑动，显示原版提示；松手不会再施放技能。",@"To inspect that icon, swipe downward to show its original tooltip. Releasing does not cast the skill.")
    :l(@"要查看说明，在同一图标上原地按住约 0.55 秒，显示原版提示；松手不会施放技能。",@"To inspect that icon, hold still for about 0.55 seconds to show its original tooltip. Releasing does not cast the skill.");
  NSString* smart=holdForAutocast
    ?l(@"圆形智能技能区同样长按切换自动施法。查看说明时，从技能底部的小箭头向下拉；不要从技能图案开始下拉，图案区域的拖动用于瞄准。",@"The round smart skill dock also uses hold for autocast. To inspect, pull downward from the small bottom chevron. Start on the chevron, because dragging the skill painting aims the skill.")
    :l(@"圆形智能技能区同样长按查看说明。切换自动施法时，从技能底部的小箭头向下拉；不要从技能图案开始下拉，图案区域的拖动用于瞄准。",@"The round smart skill dock also uses hold to inspect. For autocast, pull downward from the small bottom chevron. Start on the chevron, because dragging the skill painting aims the skill.");
  return @[
    lesson(@"selection",l(@"选择与框选",@"Select and box-select"),
      l(@"先进入地图，并完成布局编辑。选择决定接下来由谁执行指令。",@"Enter a map and finish layout editing. Your selection determines which units receive the next order."),@[
      step(@"select-unit",l(@"轻点场景中的单位，确认原版界面显示了它的头像、状态或可用指令。英雄与农民也可通过左侧原生头像选择。",@"Tap a unit in the world. Confirm its portrait, status or available commands appear in the original interface. You can also select a hero or worker from its original portrait on the left."),@"tap"),
      step(@"enter-select",l(@"默认可直接单指拖动框选多个单位。若已设置单指移镜头，先点虚拟“选择”键进入框选模式。",@"By default, drag one finger to box-select several units. If you chose one-finger camera drag, tap Select first to enter box selection mode.")),
      step(@"box-select",l(@"从单位旁边的空处按下，用一根手指拖出选框，框住目标后松手。原版规则决定哪些单位能一起选中。",@"Touch empty space beside the units, drag with one finger to draw a selection box, then release around the units you want. The original game decides which units can be selected together."),@"drag"),
      step(@"verify-selection",l(@"查看当前选中的单位，再继续移动、攻击或使用技能。误选时可重新点选；只想清除选择，双指同时轻点场景。",@"Check the selected units before moving, attacking or using skills. Tap another unit to correct the selection. To clear it, tap the world with two fingers at the same time."))
      ],@[
      l(@"强制“选择”模式下，单指拖动会框选。要移动镜头可用双指拖动，或先退出强制选择模式。",@"In forced Select mode, a one-finger drag draws a selection box. Pan with two fingers, or leave forced Select mode first.")]),
    lesson(@"commands",l(@"智能右键指令",@"Smart right-click orders"),
      l(@"先选中能执行该动作的己方单位，并结束正在等待目标的技能、物品或建造操作。",@"Select an owned unit that can perform the action. Finish or cancel any skill, item or building placement already waiting for a target."),@[
      step(@"move",l(@"选中单位后轻点空地，发出移动指令。需要明确按原版右键下令时，先点“命令”，再点场景中的目标。",@"With units selected, tap empty ground to move. To explicitly send an original right-click order, tap Command first, then tap the target in the world.")),
      step(@"context-target",l(@"选中农民后点树木或金矿可采集；点友方未完工建筑可参与施工（取决于种族）。选中战斗单位后点敌人可攻击；英雄点地面装备可拾取。",@"With workers selected, tap a tree or gold mine to gather, or an unfinished friendly building to assist where the race permits. Combat units can tap enemies to attack; a selected hero can tap a ground item to pick it up.")),
      step(@"attack-move",l(@"想沿路主动接战，点“攻击”再点地面，发出攻击移动。想立刻停下，点“停止”；需要守住位置，点“保持”。",@"To engage enemies along the route, tap Attack then the ground for attack-move. Tap Stop to stop immediately, or Hold Position to stay in place.")),
      step(@"minimap-command",l(@"普通轻点小地图只移动镜头；要在小地图下达移动或其他目标指令，先使用“命令”模式，再点小地图位置。",@"A normal minimap tap moves the camera. To issue an order to a minimap location, first use Command mode, then tap the desired location on the minimap."))
      ],@[
      l(@"农民的采集或建造指令被接受后可能自动取消选择；继续下令前重新选中即可。距离、所有权与动作资格仍由原游戏判断。",@"Accepted gathering or building orders may clear a worker selection. Select the worker again for another order. Range, ownership and action eligibility remain original-game rules.")]),
    lesson(@"camera",l(@"拖动、缩放与小地图",@"Pan, zoom and the minimap"),
      l(@"在场景中操作镜头，避开技能、背包和悬浮按钮。镜头浏览不会改变单位的移动目的地。",@"Use the world area, away from skills, inventory and floating buttons. Browsing the map does not change a unit's movement destination."),@[
      step(@"pan-empty",l(@"默认单指拖动框选，双指拖动移镜头。在“镜头与手势 → 镜头手势”可改为单指移镜头，也可分别调整拖动镜头和外接鼠标的速度。镜头运动方向与手指相反。",@"By default, drag one finger to box-select and two fingers to pan. In Camera & Gestures → Camera gestures, choose one-finger panning or adjust camera drag and external mouse speeds separately. The camera moves opposite your fingers."),@"drag"),
      step(@"pan-selected",l(@"已有选中单位时，用两根手指一起拖动镜头。这样保留当前选择，单指仍可用于选择或下令。",@"With units selected, drag with two fingers to pan. This keeps the selection while leaving one-finger gestures available for selection and orders."),@"two-finger-drag"),
      step(@"zoom",l(@"两根手指在场景中捏合或展开，拉远或拉近视野；缩放本身不会关闭镜头跟随。",@"Pinch two fingers together or apart over the world to zoom out or in. Zooming itself does not disable camera follow."),@"pinch"),
      step(@"minimap",l(@"轻点小地图查看远处区域。独立小地图显示在右上区域时，可拖动它上方的拖动条调整位置，松手自动保存。",@"Tap the minimap to view a distant area. When the separate minimap is shown near the upper right, drag the bar above it to reposition it; releasing saves the position."))
      ],@[
      l(@"单指移镜头模式下，点“选择”可临时框选；双指始终可移镜头。跟随开启时，手动移镜头会暂停跟随执行；第 9 页说明如何恢复。",@"In one-finger camera mode, tap Select to box-select; two fingers remain available for panning. Manual camera movement temporarily pauses active following; page 9 explains how to resume.")]),
    lesson(@"cancel",l(@"取消选择与安全取消",@"Deselect and cancel safely"),
      l(@"先判断：只是想清除选中，还是想取消技能、菜单或施工。两种操作并不总是相同。",@"First decide whether you only want to clear the selection or cancel a skill, menu action or construction. These are not always the same operation."),@[
      step(@"deselect",l(@"只清除选中时，把两根手指同时轻点在场景上，然后一起抬起；不要拖动。",@"To clear the selection only, tap the world with two fingers at the same time, then lift them without dragging."),@"two-finger-tap"),
      step(@"cancel-target",l(@"技能、物品或建筑正等你点目标时，点虚拟“取消”退出当前选点，再进行别的操作。原版菜单中的返回或取消也遵循原菜单规则。",@"If a skill, item or building is waiting for a target, tap the virtual Cancel button before doing something else. Returning or cancelling in an original menu follows that menu's rules.")),
      step(@"unfinished-building",l(@"选中未建完的建筑时，若只是想继续看地图，请使用双指同时轻点来取消选择。只有确实想撤销施工时，才使用可能执行原版取消建造的“取消”键。",@"When an unfinished building is selected, use the simultaneous two-finger tap if you only want to deselect it. Use Cancel only when you intend the original construction-cancellation action that may follow.")),
      step(@"resume",l(@"取消后重新确认选中对象与当前命令状态，再点新目标，避免把下一次轻点交给旧的选目标操作。",@"After cancelling, check the selection and command state before tapping a new target, so an old targeting action does not consume that tap."))
      ],@[
      l(@"“取消”并非永远只是取消选中；它可能依原版规则终止施工。暂停、切到后台也不等于存档，请用原版游戏菜单保存。",@"Cancel does not always mean deselect; it can cancel construction under the original rules. Pausing or switching apps is not a save. Save through the original game menu.")]),
    lesson(@"skills",l(@"技能施放与拖动瞄准",@"Cast skills and drag to aim"),
      l(@"先选中己方英雄或可施法单位，确认技能可用；拖动瞄准时，英雄必须在屏幕内。",@"Select an owned hero or a unit with skills, and check the skill is available. Drag aiming requires the hero to be onscreen."),@[
      step(@"original-skill",l(@"在原版指令栏或头顶功能框轻点技能。无需目标的技能会直接执行；需要目标的技能进入选点后，再点合法单位或地面。",@"Tap a skill in the original command grid or overhead panel. Skills without a target execute directly; targeted skills wait for you to tap a valid unit or ground location."),@"tap"),
      step(@"smart-dock",l(@"单选己方英雄时，圆形智能技能区显示它的原版技能、冷却和禁用状态。轻点其中技能，同样按原版规则施放或进入选目标。",@"Selecting one owned hero shows its original skill artwork, cooldowns and disabled states in the round smart dock. Tapping a skill likewise casts it or enters targeting under the original rules.")),
      step(@"aim",l(@"要拖动瞄准，从智能技能的图案区域按下并拖动，调整方向与落点，然后松手施放。图案可向任意方向拖动，包括向下。",@"To aim by dragging, start on the smart skill's painting, drag to adjust direction and target, then release to cast. The painting supports aiming in every direction, including downward."),@"drag"),
      step(@"cancel-aim",l(@"拖动中改变主意，把手指拖离起点超过 156 点即可取消。原版技能进入普通选目标后，也可用“取消”退出。",@"To cancel during drag aiming, move more than 156 points from the starting position. For ordinary targeting started from the original skill icon, use Cancel to leave targeting.")),
      step(@"gesture-lane",l(@"查看说明与自动施法使用独立手势，下一页按你当前设置说明。智能技能底部的小箭头是向下滑动入口，与图案的瞄准区域分开。",@"Inspection and autocast use separate gestures, explained on the next page using your current setting. The small bottom chevron is the downward-swipe entry, separate from the painting's aiming area."))
      ],@[
      l(@"目标、距离、魔法值、冷却和禁用状态由原游戏决定。技能位置跟随布局编辑中的四个“技能”按钮；固定悬浮快捷键的长按用于编辑布局。",@"Targets, range, mana, cooldowns and disabled states remain original-game rules. Smart skill positions follow the four editable Skills buttons. Holding a fixed floating shortcut edits its layout.")]),
    lesson(@"skill-gestures",l(@"自动施法与查看说明",@"Autocast and inspection"),
      holdForAutocast
        ?l(@"当前设置：长按切换自动施法，向下滑动查看说明。两项操作使用不同手势，互不兼任。",@"Current setting: hold for autocast, swipe down to inspect. Each gesture has one role; the roles are mutually exclusive.")
        :l(@"当前设置：向下滑动切换自动施法，长按查看说明。两项操作使用不同手势，互不兼任。",@"Current setting: swipe down for autocast, hold to inspect. Each gesture has one role; the roles are mutually exclusive."),@[
      step(@"autocast",autocast,holdForAutocast?@"hold":@"swipe-down"),
      step(@"inspect",inspect,holdForAutocast?@"swipe-down":@"hold"),
      step(@"smart-lane",smart),
      step(@"configure",l(@"可在游戏设置的“镜头与输入”中更换自动施法手势；查看说明自动改用另一种手势。返回本教程会读取已保存设置，更新本页。",@"Change the autocast gesture in the game's Camera & Input settings; inspection automatically uses the other gesture. Returning to this guide reads the saved setting and refreshes this page."))
      ],@[
      l(@"只有原版支持右键功能的技能才能切换；此手势不会给普通技能增加自动施法。原版商店／生产指令采用相应的指令手势；背包物品仍用长按查看，固定悬浮快捷键仍用长按编辑。",@"Only skills with an original right-click action can toggle it; the gesture cannot add autocast to an unsupported skill. Original shop/production icons use the corresponding command gestures. Inventory items still use hold to inspect, and fixed floating shortcuts still use hold to edit.")]),
    lesson(@"inventory",l(@"物品使用、丢弃与转交",@"Use, drop and transfer items"),
      l(@"先选中英雄，轻点地面物品可拾取。原版背包格和六个虚拟物品使用键均可轻点使用物品。",@"Select your hero and tap a ground item to pick it up. Both the original inventory slots and the six virtual item-use buttons activate items with a tap."),@[
      step(@"use",l(@"轻点背包物品即可使用；需指定目标时，再点击合法单位或地面。被动装备不会因轻点被丢弃。也可用对应格子的虚拟物品使用键。消耗、冷却和目标限制由原游戏判断。",@"Tap an inventory item to use it; for targeted items, tap a valid unit or ground next. Tapping passive equipment never drops it. The matching virtual item-use button also works. Charges, cooldowns and target restrictions follow the original game.")),
      step(@"tap-drop",l(@"长按物品约半秒，松手后点“丢弃／转交”，再点地面丢弃、合法单位转交或商店出售。选择目标期间可点“取消”，不会清空英雄选择。",@"Hold an item for about half a second, release, then choose Drop / Give. Tap ground to drop, an eligible unit to give, or a shop to sell. Cancel exits targeting without clearing hero selection.")),
      step(@"inspect",l(@"只想看说明，在背包格上原地长按约半秒，查看后松手；操作条提供“使用”“丢弃／转交”和关闭。只长按不会使用或丢弃，与技能手势设置无关。",@"Hold still on an inventory slot for about half a second to inspect, then release. The action bar offers Use, Drop / Give and Close. Holding alone never uses or drops the item, independently of skill gesture settings."),@"hold"),
      step(@"transfer",l(@"长按物品后拖动：拖到地面请求丢弃，拖到合法单位请求转交，拖到可出售的商店请求出售；确认落点后再松手。",@"Hold the item, then drag: to the ground to drop it, to an eligible unit to give it, or to an eligible shop to sell it. Release after checking the destination.")),
      step(@"slot-move",l(@"也可将物品拖到另一个背包格，请求原版槽位移动。使用前确认新的格子位置，对应虚拟使用键会按槽位工作。",@"You can also drag an item to another inventory slot to request the original slot move. Check its new slot before use; virtual item-use buttons correspond to slot positions."))
      ],@[
      l(@"占用槽交换及自定义RPG的额外背包、合成界面仍需逐图验证；本规则适用于原版六格背包。距离、归属、物品能否转交或出售仍受原版规则限制，英雄过远时可能要先靠近。",@"Occupied-slot exchange and custom RPG extra inventories or crafting panels need map-specific testing; these rules cover the original six-slot inventory. Range, ownership and transfer/sale eligibility remain original-game restrictions; a distant hero may need to approach first.")]),
    lesson(@"build-rally",l(@"建造、修理与集结点",@"Build, repair and rally"),
      l(@"先选中己方农民或生产建筑，确认资源和可用指令。不同种族的施工与修理方式遵循原版。",@"Select an owned worker or production building, and check resources and available commands. Construction and repair behavior remain race-specific."),@[
      step(@"worker-pages",l(@"选中农民时，头顶功能框先显示“建筑 1/2”。在这里选择要建的建筑；底部分页按钮可切到“操作 2/2”，查看移动、采集、修理等指令。",@"Selecting a worker first opens Buildings 1/2 in the overhead panel. Choose a building there. The bottom page button switches to Actions 2/2 for move, gather, repair and other commands.")),
      step(@"place-building",l(@"点建筑图标进入摆放状态，再点合法地面确认落点。不可建造的位置、资源不足或前置条件未满足时，原版会拒绝。改变主意请先取消摆放。",@"Tap a building icon to enter placement, then tap valid terrain to place it. The original game rejects invalid terrain, insufficient resources or unmet prerequisites. Cancel placement first if you change your mind.")),
      step(@"repair-assist",l(@"要修理或协助施工，选中合适农民，从“操作 2/2”或原版指令栏选择相应动作，再点目标；支持的情况下，也可直接点友方施工建筑发出智能指令。",@"To repair or assist construction, select a suitable worker, choose the action from Actions 2/2 or the original command grid, then tap the target. Where supported, tapping an unfinished friendly building also issues a context order.")),
      step(@"rally",l(@"要设置集结点，选中生产建筑，点“命令”，再点地面或资源目标。新生产单位如何前往或采集，按建筑与原版规则执行。",@"To set a rally point, select the production building, tap Command, then tap ground or a resource target. How new units travel or gather follows the building's original rules."))
      ],@[
      l(@"头顶功能框闲置 3 秒会自动隐藏，重新点单位可打开；可在“画面与菜单”关闭自动隐藏。未完工建筑上的“取消”可能取消施工，只想取消选中请双指同时轻点。",@"The overhead panel hides after 3 seconds without interaction; tap the unit again to reopen, or disable auto-hide in Display & Menus. Cancel on an unfinished building may cancel construction; use a simultaneous two-finger tap to deselect only.")]),
    lesson(@"joystick-follow",l(@"摇杆与镜头跟随",@"Joystick and camera follow"),
      l(@"左下摇杆默认控制镜头。英雄移动与镜头跟随是两个独立选项，可按需要分别开启。",@"The lower-left joystick controls the camera by default. Hero movement and camera follow are separate options that you can enable independently."),@[
      step(@"camera-stick",l(@"拖动左下摇杆可持续移动镜头，松手停止移镜头。不需要控制英雄时保持默认设置即可。",@"Drag the lower-left joystick to pan continuously; release to stop panning. Keep the default setting when you only want camera control.")),
      step(@"hero-stick",l(@"在“镜头与输入”开启“英雄摇杆移动”，再单选己方一个英雄。摇杆此时给英雄下移动指令，松手发送停止；选择不符合条件时仍控制镜头。",@"Enable Hero movement stick in Camera & Input, then select one owned hero. The stick now orders that hero to move; releasing sends Stop. With an ineligible selection it remains a camera control.")),
      step(@"casting",l(@"开始技能手势时，正在按住的英雄摇杆移动会暂停，避免打断施法。让左摇杆回中，再重新拖动才恢复移动。",@"Starting a skill gesture pauses held hero-stick movement so it cannot interrupt casting. Let the left stick return to neutral, then start a fresh drag to move again.")),
      step(@"follow",l(@"点“跟随”键或在“镜头与输入”开启跟随，再选择英雄或编队；也可先选择再开启。绝对跟随即时居中，缓冲跟随平滑追随；编队跟随其选择中心。",@"Tap Follow or enable it in Camera & Input, then select a hero or group; selecting first also works. Absolute follow centers immediately; Buffered follow catches up smoothly. Groups follow their selection center.")),
      step(@"resume-follow",l(@"拖动镜头、镜头摇杆或点小地图可暂时自由浏览，松手后保持当前位置。再次点选单位或点“跟随”可恢复；换选单位会更换目标，空选择会等待下一个目标。",@"Pan, use the camera stick or tap the minimap to explore temporarily; releasing keeps that view. Select a unit again or tap Follow to resume. Selecting another unit changes the target; an empty selection waits for the next target."))
      ],@[
      l(@"跟随意图自动保存，跨重启和地图保留。英雄速度与寻路仍遵循原版，摇杆偏移选择目的地，不是模拟变速。游戏调用异常暂停跟随时，可关闭再开启重试。",@"Follow intent saves across launches and maps. Hero speed and pathfinding remain original: stick deflection chooses a destination, not analog speed. If a guest error pauses following, switch it off and on to retry.")]),
    lesson(@"shops-recall",l(@"商店、回城与离线传送",@"Shops, recall and offline teleport"),
      l(@"购买、出售和回城都要满足原版条件。离线传送是独立辅助功能，不是回城卷轴。",@"Purchases, sales and recall must satisfy original-game conditions. Offline teleport is a separate assistance feature, not a Town Portal scroll."),@[
      step(@"shop",l(@"让英雄靠近可用商店并选择商店，点原版商品指令购买。需要查看商品或生产指令说明时，使用第 6 页显示的当前“查看说明”手势。",@"Bring the hero near an eligible shop, select the shop, then tap its original product command to buy. Inspect product or production commands using the current inspection gesture shown on page 6.")),
      step(@"sell",l(@"出售时，在英雄原版背包长按物品，再拖到可出售的商店并松手。查看物品本身始终用原地长按；不要将查看手势与商店指令混淆。",@"To sell, hold an item in the hero's original inventory, drag it to an eligible shop and release. Inspecting the inventory item itself always uses a stationary hold; distinguish it from shop commands.")),
      step(@"recall",l(@"回城前，单选一位携带标准回城卷轴的英雄。点“回城”，再点友方主基地使用；卷轴可在任意背包格。",@"For recall, select one hero carrying a standard Town Portal scroll. Tap Recall, then tap a friendly town hall to use it. The scroll may be in any inventory slot.")),
      step(@"teleport",l(@"需要离线传送辅助时，单选己方英雄，点“传送”，用镜头手势或小地图浏览，再轻点大地图地形完成一次传送。再次点“传送”或“取消”退出选点。",@"For offline teleport assistance, select one owned hero, tap Teleport, browse with camera gestures or the minimap, then tap terrain in the main world to relocate once. Tap Teleport again or Cancel to exit targeting."))
      ],@[
      l(@"商店库存、花费、距离、归属、卷轴次数与冷却由原版判断。传送辅助在联网和录像中不可用，落点会按原版碰撞处理调整。",@"Shop stock, costs, range, ownership, scroll charges and cooldowns remain original-game rules. Teleport assistance is unavailable in network games and replays; its destination uses original collision handling.")]),
    lesson(@"groups-queue",l(@"编队与连续指令",@"Control groups and queued orders"),
      l(@"先选好单位。编队保存选择，队列改变后续指令的执行方式；二者用途不同。",@"Select the intended units first. Groups store a selection, while Queue changes how subsequent orders execute."),@[
      step(@"assign",l(@"点“编组”，再点一个编队数字，把当前选择保存为该队。完整编队被选中后，场景显示编号，对应数字键同步高亮。",@"Tap Assign, then a group number to store the current selection. When the complete group is selected, its number appears above the field and the corresponding button highlights.")),
      step(@"recall-group",l(@"以后轻点该数字即可召回选择，再发出移动或其他指令。需要第 6～10 队时，可在布局编辑中从备选盘添加；第 10 队对应原版数字 0。",@"Tap that number later to recall the selection, then issue movement or other orders. Add groups 6–10 from the reserve palette while editing the layout; group 10 uses the original 0 key.")),
      step(@"queue",l(@"点“队列”开启 Shift，再依次下达可排队的指令，例如多个移动点。下令完成后再次点“队列”关闭，恢复普通操作。",@"Tap Queue to enable Shift, then issue successive queueable orders, such as several movement destinations. Tap Queue again when finished to return to ordinary orders.")),
      step(@"modifiers",l(@"“Ctrl”键切换原版 Control 修饰键，完成组合后再次关闭。自定义快捷键也可包含 Ctrl、Shift、Alt；操作异常时先检查这些修饰状态。",@"Ctrl toggles the original Control modifier; switch it off after the intended combination. Custom shortcuts can also include Ctrl, Shift and Alt. Check these modifier states if an order behaves unexpectedly."))
      ],@[
      l(@"编队组成、追加选择和哪些指令能排队都遵循原版。若队列意外保留开启，新的指令可能排在旧指令之后，而非立即替换。",@"Group composition, additive selection and which orders can queue follow the original game. Leaving Queue enabled can append a new order behind old orders instead of replacing them immediately.")]),
    lesson(@"layout-chat",l(@"布局、快捷键与文字输入",@"Layout, shortcuts and text input"),
      l(@"布局编辑时，按键用于调整位置；完成编辑后才恢复游戏操作。系统键盘用于聊天或已聚焦的游戏输入栏。",@"While editing the layout, buttons adjust positions instead of executing game commands. Finish editing to resume play. The native keyboard can enter chat or text into a focused game field."),@[
      step(@"edit-layout",l(@"长按固定悬浮键，或进入“外观与布局 → 编辑布局”。拖动按键、设置齿轮、收起键、摇杆或备选盘，到合适位置松手。",@"Hold a fixed floating button, or open Appearance & Layout → Edit Layout. Drag buttons, the settings gear, collapse button, joystick or reserve palette to a suitable position and release."),@"hold"),
      step(@"palette",l(@"将屏幕按键拖入备选盘可移除；在盘内上下滑动浏览。添加时先按住图标片刻，等拖动预览出现，再拖出备选盘并松手。盘内轻点不会增减按键。",@"Drag a screen button into the reserve palette to remove it; swipe up or down inside to browse. To add one, hold its icon briefly until a drag preview appears, then drag it outside and release. Short palette taps do not add or remove buttons.")),
      step(@"save-layout",l(@"点“完成编辑”回到游戏，位置、显隐与绑定自动保存。原生英雄或闲置农民头像也可长按约半秒再拖动；应用推荐布局可恢复头像默认位置。",@"Choose Finish Editing to return to play; positions, visibility and bindings save automatically. Original hero and idle-worker portraits can also be held for about half a second and dragged. Apply recommended layout restores portrait defaults.")),
      step(@"appearance",l(@"在外观设置调整按键大小、独立摇杆大小、透明度、左右手及种族主题；快捷键配置支持八个自定义按钮和修饰组合。外接键鼠后触控键默认隐藏，需要时开启同时显示；设置入口保留。",@"Appearance settings adjust button size, independent joystick size, opacity, handedness and race theme. Key bindings support eight custom buttons and modifier combinations. Touch buttons hide by default with a keyboard or mouse attached; enable showing both if needed. Settings remains available.")),
      step(@"chat",l(@"聊天时点虚拟“输入框”，用系统键盘输入，再点“发送”；点“取消”不发送。系统键盘可使用已安装的输入法。",@"For chat, tap the virtual chat/input button, type with the native keyboard, then choose Send. Cancel sends nothing. Your installed input methods are available.")),
      step(@"text-field",l(@"输入存档名等文字时，先点游戏中的目标输入栏，再进入“操作帮助 → 聊天与文字输入 → 输入文字”。确认只追加已完成文字，不自动按回车；最后在原版菜单确认或取消。",@"For a save name or another text field, first tap that field in the game, then choose Controls Help → Chat and text fields → Type into game. Confirm appends committed text without automatically pressing Return; finish in the original menu."))
      ],@[
      l(@"备选盘内松手或取消不会修改布局。聊天避免输入私人信息。地图特有行为、实体配件和完整对局兼容性仍需分别验证；教程说明输入方法，不承诺所有地图都兼容。",@"Releasing inside the reserve palette or cancelling makes no layout change. Avoid private information in chat. Map-specific behavior, accessories and complete-match compatibility need separate testing; this guide describes input methods, not universal map compatibility.")])
  ];
}
}
