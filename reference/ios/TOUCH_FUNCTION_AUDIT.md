# 触控功能覆盖审计 — 2026-11-04

2026-11-04 implementation follow-up: the table below preserves the original
17e2332 audit. Safe skill/item inspection, downward-swipe autocast/repair,
inventory-slot targeting, groups6–10 and eight custom chord slots now have local
implementation/evidence. See [TOUCH_COMPLETION_PLAN.md](TOUCH_COMPLETION_PLAN.md),
[SKILL_AUTOCAST.md](SKILL_AUTOCAST.md), [INVENTORY_TOUCH.md](INVENTORY_TOUCH.md) and
[EXPANDED_TOUCH_KEYS.md](EXPANDED_TOUCH_KEYS.md). Those entries are no longer
missing input routes. Occupied-slot exchange, original rotation response,
map-specific shortcuts and physical/match acceptance remain unverified.


审计基线：`port/ios-native`，`17e2332`，生产源码对应 `4c26b41`。
范围：源码路径、已有分层证据及本机定向回归；未操作真机，未改生产逻辑。
这不是全部地图兼容性或完整触控对局验收。下文“缺入口”与“尚未验证”分别记录。

## 已确认的触控缺口

| 优先级 | 功能 | 当前限制与依据 |
|---|---|---|
| P1 | 背包槽位调整／交换 | OBSERVED（源码）：占用物品格的手势被专用库存处理接管，短按为原版右键丢弃，长按拖出也走丢弃；目标必须落在世界视口内，因此没有把物品拖至另一背包格的路径。`TouchControls.mm:215–264`、`InventoryTouchModel.h:6–28`、`CommandPopup.cpp:259–264`。这不等于丢弃、使用、出售都不可用。 |
| P1 | 编队 6～10（键盘 6～0） | OBSERVED（源码）：动作表只有 group1～5，重绑定白名单也只有数字1～5，备选盘无法添加后五组。`TouchControls.mm:39–74,940–978`。 |
| P1 | 安全查看技能／物品详细说明 | OBSERVED（源码）：没有专门的只悬停／查看说明模式。头顶格只复制命令图像，按住550ms执行右键；原版物品格手势被库存接管，不发送普通悬停。原版技能格接触有鼠标移动，可能短暂显示提示，但继续按住会右键，不能作为无副作用的稳定阅读入口。`CommandPopupPanel.inc:31–48`、`TouchControls.mm:215–249,584–605`。 |
| P2 | 自定义地图的其他键盘专用功能 | OBSERVED（源码）：只能从有限白名单重绑已有动作，不能添加任意键或组合；如某地图只响应未列入的 L/I/J/K/N/U/Y 等键，没有对应按键入口。能点原版命令格的技能仍可操作，不能据此判定整张地图不兼容。`TouchControls.mm:39–49,972–978`。 |
| P2 | 原版镜头旋转相关操作 | OBSERVED（源码）：目前有平移、缩放和跟随，没有旋转手势，重绑定也不提供 Insert/Delete 等相关键。不能将平移／缩放通过当成旋转已支持。 |

## 已有替代操作，或交互不便

| 功能 | 当前方法与边界 |
|---|---|
| 使用物品 | 已有六个虚拟“使用”键；原版背包格直接轻点现在是准备丢弃，不是使用。应改善可发现性，不应报告“物品不能用”。 |
| 跟随友军、登载运输单位、其他友方右键操作 | 普通轻点友军保留换选；切换“命令”模式可发送右键。具体运输／跟随效果尚未单独验收。这里的单位跟随与镜头跟随是两个功能。 |
| 在农民与己方建筑之间换选 | 上下文轻点己方建筑优先原版修理／协建；可先取消选择再点建筑，或框选。`TouchContext.h` 不把“选择”按钮视为禁用上下文下令的标记；该按钮主要强制框选并离开显式右键模式。 |
| 盟友／全体聊天频道 | 没有明确频道选择。专用聊天入口先 `releaseInputs` 再发普通 Return，不能用“队列（Shift）＋聊天按钮”得到 Shift+Return。普通可重绑定按钮可以绑定 Return，因此不判定底层绝对无法组合；这种重绑＋原版聊天＋通用文字输入的替代过程尚未实测，且不便。`TouchControls.mm:661–686,721–733,849–860`。 |
| 头顶窗口之外的界面操作 | 头顶框仅复制12格命令，不复制生产队列、背包或单位头像列表；这些仍保留原版HUD触摸路径。不能因头顶框没有就判定功能不存在。 |

## 已有实现／证据，但仍有专项待验

| 操作类别 | 已存在的路径／证据 | 尚未证明的范围 |
|---|---|---|
| 单选、框选、取消 | 单指选择／框选、双指轻点取消、虚拟取消；原版 Escape 处理目标与建造取消 | 当前版本连续实机操作及各种原版队列取消 |
| 普通命令 | 移动、攻击移动、停止、保持、巡逻；资源、协建、拾物上下文路由 | 强制攻击友军／树、运输载入卸载、隐形／空中／混合编队目标等实际原版效果 |
| 采集／建造／训练／集结 | 旧Air资源采集与建造证据；当前生产包装和生成调用测试；集结委托原版右键 | 各种族资源集结、工人连续建造、逐项生产队列取消的当前完整游戏触控验收 |
| 技能 | HUD与头顶格短按左键、550ms长按右键；完整Mac月亮井 OFF→ON→OFF | 自动修理、其他自动施法、持续引导、范围指示和多子组切换的逐项实测；右键仅能切换原版支持该功能的技能 |
| 物品／商店 | 完整Mac原版丢弃、拾回、使用、种族与中立商店买卖及独立进程存读档证据 | 丢给友方英雄、多英雄同时选中时操作、各类拒绝情况；库存专用采样目前要求 selection.count==1，多选会退回普通路径，不能宣称已有同等手势支持 |
| Shift／Ctrl／Alt | 虚拟队列、持续Ctrl、编组Ctrl、血条Alt入口已存在；`MouseKeys()`保留Shift/Ctrl，头顶 `ClickNativeCommand` 也使用它 | Shift增减选择、Ctrl同类选择、Alt小地图信号、Shift连续训练／建造的完整游戏专项组合；切“选择／命令”会释放已锁定修饰键，顺序有影响 |
| 双击 | 原生触摸封包 clicks只为0/1；不会发Windows双击消息 | 游戏可能自行计时识别两次普通点击；双击同类选择、双击编队定位须验证，不能仅凭封包缺2就判定失败 |
| 小地图 | 原版HUD轻点／显式命令模式路径保留 | 小地图下令、信号、长拖与手势识别之间的具体行为 |
| 镜头 | 单／双指平移、捏合、摇杆、绝对／缓冲跟随有本机模型、UIKit及部分完整Mac证据 | 当前Air流畅度、连续手势和物理键鼠热插拔，不用模拟器代替 |
| 文字／菜单 | 专用聊天原生编辑器、通用文字输入、菜单与保存入口 | 所有地图对话框、聊天频道及录像命名等没有逐项完整覆盖 |
| 外接设备 | SDL键鼠链和隐藏虚拟UI逻辑有本机证据；设置保留 | 当前物理蓝牙设备实际输入及热插拔 |

## 复核方法与证据

- 源码锚点位于 `platform/ios/game/`；行号对应审计基线。
- 原生事件封包与修饰键证据：固定并已打补丁的本地
  `tools/x86recomp/src/runtime/hle/native_touch_event.h:16–28,64–76`、
  `user32_window.cpp:394–402,865–874,1564–1584`。
- 原有验证边界见 [LOCAL_FEATURE_CHECKPOINT.md](LOCAL_FEATURE_CHECKPOINT.md)、
  [INVENTORY_TOUCH.md](INVENTORY_TOUCH.md)、[SKILL_AUTOCAST.md](SKILL_AUTOCAST.md)、
  [CHAT_INPUT.md](CHAT_INPUT.md)。历史设备结果不升级为当前设备全覆盖。
- 本轮定向回归命令：`python3 -I tests/test_ios_touch_controls.py`、
  `python3 -I tests/test_ios_inventory_touch.py`、
  `python3 -I tests/test_ios_native_touch_event.py`。
  原始输出及退出状态保存在本地忽略目录
  `build/touch-function-audit-20261104/`；这些检查验证手势／模型／封包，
  不等于上述全部原版功能已实测。

建议修复顺序：库存重排与安全查看说明 → 完整十组编队 → 明确聊天频道与扩展按键 →
多选库存／双击／运输／小地图及修饰组合的定向完整游戏测试。
本轮只完成审计，没有修改、打包或安装功能修复。
