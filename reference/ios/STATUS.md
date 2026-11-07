## 当前有效状态 — 2026-11-07 TestFlight build8 已上传

| 范围 | 当前有效结果 |
|---|---|
| 交付 | Nuke War 0.1.0（8），`com.nukehour.nukewar`／App6829201912；Transporter 07:09显示“已交付”，Apple“APP 正在处理中”。本版审核及测试者可用状态尚未确认；此次观察到旧build7已获准提供Beta版 |
| 本版内容 | 基于`2c26dcd`，包含持久诊断日志及中英文导出入口，并整合build7之后的四族圆形按钮／摇杆、原版英雄技能显示与拖动瞄准、默认关闭并自动保存的可选英雄移动摇杆 |
| 发布验证 | 复用身份一致的O2/noLTO完整App及功能测试，使用现有有效证书重新验证并写入启动stamp。发布4组测试通过；严格分发签名、IPA精确清单／哈希、无AppleDouble、iOS平台2、静态HLE、94560生成函数检查通过。Xcode26.6/17F113、SDK26.5 |
| 产物及证据 | `build/testflight-008/Nuke-War-0.1.0-8.ipa`，77,034,033字节，SHA256 `662ebfa95937cdfa3dc7883480e4042f0030ed3650d168963e08986e104b1288`。release receipt及Transporter观察同目录，校验`build/testflight-008-checks` |
| 故障边界 | iPhone12Pro／iOS16.2鼠标放置建筑闪退仍UNRESOLVED，本版提供取证。发生后重开启动器→资源管理→导出诊断日志；系统.ips按帮助另取。未执行该设备重现或新真机游戏验收 |
| 启动及验收边界 | 启动许可仍限定`bounded-startup-observation`；完整优化SEH、冷启动存读档、普通／指定DotA完整对局门禁继续保留。此次交付已编译、已链接、已签名、已上传；未新安装或实机启动 |

下方历史保留，本节替代本次产物尚未签名／上传的旧状态。

## 当前有效状态 — 2026-11-07 鼠标建造闪退调查与诊断日志

| 范围 | 当前有效结果 |
|---|---|
| 用户故障 | UNRESOLVED：iPhone 12 Pro／iOS 16.2，每次鼠标放置建筑均闪退。缺该设备故障日志和版本号，当前不能定因或宣称已修复 |
| 已有运行证据 | OBSERVED：本地Mac普通输入完成真实农场落地／施工，截图已复核；有界运行到时退出，无相同闪退。Air报告不能用于定性这台iPhone |
| 新增诊断 | 完整App入口自动保存最近三次会话，记录鼠标按下／抬起、坐标、版本／机型／系统、运行阶段、内存／温控／生命周期，保留runtime现有故障处理器；启动器资源管理新增中英文导出与帮助 |
| 导出范围 | 初始化及轮换尾部、旧日志尾部、最近runtime崩溃／卡死报告；标明截断，后台流式导出并原子完成。游戏数据／存档／注册表和key-data文件不打包；原生系统.ips需按帮助单独取得 |
| 验证 | O2存储ASan/UBSan、固定SDL3.4.18真实事件队列、中英文生产UIKit异常退出后重启／导出通过；资源导入及LAN设置页面回归通过。9项精确变异全部KILLED，生产源未变且scratch恢复。失败尝试保留并排除 |
| 完整App | 复用固定生成代码／依赖／前缀／缓存，实际O2/noLTO完整iPhoneOS编译／链接通过。平台2、94560生成函数、静态HLE保留检查通过；最低iOS16.0，不替代16.2真机验收 |
| 交付边界 | 本轮未新签名、安装、上传TestFlight或操作实体设备；普通构建启动stamp仍pending，后续交付须走既有证书及签名门禁。Air历史build30未被更新 |
| 证据与续作 | `MOUSE_PLACEMENT_DIAGNOSTICS.md`、`build/mouse-placement-diagnostics`、`build/diagnostics-mutation`。下一步在受影响iPhone运行日志版，正常放置后重开导出，关联最后输入及异常栈／jetsam后做定点修复。完整SEH／存读档／普通及DotA长局门禁继续保留 |

下方历史完整保留，新日志功能不扩大真实游戏验收结论。

## 当前有效状态 — 2026-11-06 Air build30 启动修复

| 范围 | 当前有效结果 |
|---|---|
| 启动故障 | OBSERVED：build29安装成功，但打包时沿用了普通构建的pending启动预检标记，Entry.mm在启动器出现前主动拒绝运行。不是设备安装成功即可宣称启动成功；旧包及日志保留 |
| 修复 | 复核原有证书3项证据哈希、15项输入哈希及缓存生成代码来源；使用正式stamp工具和原有有界启动观察证书重打包为build30。没有关闭检查、扩大证书范围或改变游戏代码 |
| 设备结果 | VERIFIED：指定Air M4（<DEVICE_UDID>）同Bundle更新至30，无调试器进程启动成功；Xcode在核对设备标识后取得真实截图，Nuke War启动器及“开始游戏”可见，原启动报错消失。资源／存档／设置未清理 |
| 防回归 | 本地签名脚本复用发布包的启动检查，在读取profile、复制和签名前拒绝pending完整游戏；普通探针不受影响。7项签名测试、2项发布门禁及1项输入stamp回归通过；新增2项精确变异KILLED，既有7项发布变异KILLED，生产源未改写且scratch恢复 |
| 构建边界 | 复用958a02f已验证的O2/noLTO完整runtime＋生成游戏代码，不在高负载下重编译。签名／最终Mach-O平台2／静态HLE／94560函数再次检查通过；英雄移动选项已包含。未上传TestFlight |
| 未验及恢复入口 | 本轮仅确认启动器可见，未重验真实游戏菜单、地图或英雄手感。完整优化SEH、冷启动存读档及普通／指定DotA完整对局继续待验。产物、实际截图、失败通道日志和receipt：build/hero-delivery30；构建／签名／安装命令见HERO_MOVEMENT.md |

下方保留全部历史；旧build28设备状态、build29失败包及“本轮未安装”由本节覆盖，不扩大游戏验收结论。

## 当前有效状态 — 2026-11-06 可选英雄移动摇杆（本地）

| 范围 | 当前有效结果 |
|---|---|
| 原有镜头操作 | 左摇杆默认仍移动镜头；双指拖动、小地图及独立保存的镜头跟随继续保留 |
| 新增选项 | 设置→操作与显示→“英雄摇杆移动”，默认关闭、自动保存。开启且单选己方英雄时，左摇杆调用原版Move／Stop；无符合条件的英雄时仍移动镜头。中英文设置及操作帮助已更新 |
| 技能协作 | 使用右侧真实技能暂停持续移动与松手Stop，左摇杆回中后新手势恢复；撤销待发Move／Stop、匹配原版目标控制器，防止旧移动覆盖技能。原版寻路、速度、目标资格保留 |
| 本机验证 | 最终O2 ASan/UBSan模型、生产指令桥接、原版HUD helper通过；新增24host＋5UIKit精确变异、既有18英雄host变异全部KILLED，生产源身份／scratch恢复检查通过。中英iPad／iPhone UIKit及生产桥接fixture通过；合成触点不等于物理游戏验收 |
| 完整App | 实际O2/noLTO、2并发、Xcode26.6/17F113、SDK26.5、固定SDL3.4.18，完整runtime＋生成游戏代码已编译、已链接。平台2、静态HLE、94560生成函数检查通过；`build/ios-game/ReFrozenIOS.app`。本轮未新签名、安装、启动或上传 |
| 未验证及续作 | 真机英雄移动手感、障碍寻路、持续施法／多指待验。Air历史本地build28／TestFlight历史build7不含本项；完整优化SEH、冷启动存读档及普通／指定DotA完整对局仍待验。证据：`HERO_MOVEMENT.md`、`build/hero-movement-tests/receipt.json` |

下方完整保留历史记录；本轮编译、链接与模拟器fixture通过不替代真机可玩验收。

## 当前有效状态 — 2026-11-05 圆形触控与英雄技能瞄准（本地）

| 范围 | 当前有效结果 |
|---|---|
| 悬浮控件 | 普通动作、编队、设置／收起、原版头顶指令及镜头摇杆采用圆形轮廓；保留四族原有语义绘画与配色、独立文字标签，不增加快捷键文字 |
| 智能英雄技能 | 单独选中自己英雄后自动读取原版真实技能槽与图案，包含冷却／禁用绘制；不猜测QWER，不以重绘通用符号替代英雄技能。支持读到的自定义地图技能，尚未逐英雄／逐地图实测 |
| 施法操作 | 轻点原版技能；拖图案出现施法摇杆与准星，松手请求原版目标指令；拖出156pt取消。长按查看，底部箭头下拉保留原版自动施法。原版目标资格与距离规则保留；需英雄在画面内，当前为屏幕空间瞄准，无世界射程预测 |
| 设置与安全 | 12个技能槽均接入自定义位置、单键隐藏、透明度；前四个沿用已有位置，支持全体隐藏／收起和明确关闭技能组；键鼠、设置、编辑与失活隐藏技能区。选择身份、原版订单及9词目标模式身份校验；新指令替换旧瞄准，避免750ms阻塞／延迟误施放 |
| 本机验证 | O2 ASan/UBSan模型＋生产桥接＋原版HUD helper PASS；18项英雄host＋21项UIKit精确变异及旧43项指令host全部KILLED，scratch恢复／生产源身份一致。中英iPad／iPhone英雄fixture及中英iPad、英文iPhone完整生产桥接fixture PASS；触点和英雄描述符为合成数据，不等于真机英雄施法验收 |
| 完整App | 实际O2/noLTO、2并发、Xcode26.6/17F113、iPhoneOS SDK26.5，完整runtime＋生成游戏代码已编译、已链接；平台2、静态HLE、94560生成函数检查通过。产物 `build/ios-game/ReFrozenIOS.app`；本轮未重新签名、未安装、未启动该App、未上传 |
| 证据与后续 | `CIRCULAR_HERO_CONTROLS.md`、`build/hero-skill-tests`。Air仍本地build28，TestFlight历史build7不含本轮修改；原版各类技能实际目标／自动施法、实机瞄准／多指、长局仍未验证。WorldEdit名称、农民直接建筑列表及完整优化SEH／冷启动存读档／普通与DotA完整对局的既有待办保留 |

下方保留历史记录。本轮本地成功编译／链接不替代安装、启动或可玩验收。

## 当前有效状态 — 2026-11-05 TestFlight build7 已上传

| 范围 | 当前有效结果 |
|---|---|
| 交付 | Nuke War 0.1.0（7），`com.nukehour.nukewar`／App6829201912；Transporter 19:34 显示“已交付”，Apple“App 正在处理中”。尚未确认审核或测试者可用状态 |
| 本轮内容 | 包含触控指挥台简洁选项框、完整四族触控美术、原生HUD视口／头像移动、编队编号及战斗号召头顶命令空槽修复；复用受影响范围内有效证据，不等于新增真机验收 |
| 构建与打包 | 实际O2/noLTO完整iPhoneOS runtime＋生成代码已编译、已链接；iOS平台2、静态HLE与94560函数检查通过。Xcode26.6/17F113、SDK26.5/23F81a；严格分发签名、资源精确清单／哈希、ZIP一致性通过，发布门禁7/7精确变异KILLED |
| 产物与来源 | 源码`4ac1d9ba0e632a7295d416c33914cda47b78b681`，分支`port/ios-native`。最终IPA及receipt：`build/testflight-007a`；校验：`build/testflight-007-checks`。首次`007`归档保留为历史，上传的是无AppleDouble旁文件的`007a` |
| 启动门禁 | `host_preflight_passed=true`，范围仍为`bounded-startup-observation`；完整优化异常门禁继续标为pending。未以发布上传替代完整runtime SEH验收 |
| 设备与未完成 | 本轮未安装／操作Air，Air本地仍build28。WorldEdit默认档案名、农民直接展开建筑列表仍待完成；完整优化SEH、冷启动存读档、普通／指定DotA完整对局仍未验收 |

下方保留历史记录；旧“尚未签名／上传本轮产物”已由本节交付结果替代。

## 当前有效状态 — 2026-11-05 战斗号召功能框空洞修复（本地）

- 根据固定TFT 1.26a实际命令描述符识别原版可见／有内容的按钮；民兵六项命令紧凑排列，保留原版槽号，不再复制空槽中的地形。灰色／冷却命令继续由原游戏处理。同一分配内命令变化会使旧触控请求失效。
- O2模型、生产桥接和原版HUD调用辅助测试通过；43项host精确变异及3项新增UIKit变异全部KILLED，生产源未改写、scratch已恢复。中英UIKit记录截图fixture和生产桥接均通过；不属于Air实机验收。证据：`build/popup-militia`、`COMMAND_POPUP_OCCUPANCY.md`。
- 最终完整iPhoneOS与Mac目标均以O2重新编译、链接通过（2并发）；iOS平台2、94560生成函数和静态HLE保留检查通过。Mac最终程序在中文locale前提下进入Booty Bay并记录农民→民兵命令变化，32秒有界运行按计划结束；本次截图因目标目录不存在未写入，不声称有新截图或完成对局。
- 仍未签名安装／上传本轮产物，Air仍为build28。触控指挥台简洁选项框已提交`92eb6a5`。WorldEdit默认档案名、农民直接展开建筑列表仍未完成；完整优化SEH、冷启动存读档及普通／指定DotA完整对局未验收。

下方保留历史记录；战斗号召空洞的旧待办由本节本地结果替代，真机验证仍待进行。

## 当前有效状态 — 2026-11-05 触控指挥台选项框精简（本地）

- 已去掉设置页选项、开关行、标签页及秘籍按钮的装饰边角贴图；改用1pt细边框、8pt圆角、浅色底和种族色选中态。游戏悬浮按键、摇杆与主面板美术保留。
- 中／英生产UIKit模拟器回归通过：每种语言检查四种族×五个设置页面，峰值均20线程；查看实际渲染截图确认外观。证据：`build/settings-simple/{zh,en}`；不属于真机游戏验收。
- 完整iPhoneOS目标以实际`-O2`重新编译、链接通过（2并发／峰值24线程），Mach-O平台2、94560生成函数与静态HLE检查通过。链接证据和二进制保存于`build/settings-simple`。未重新签名、未安装、未上传TestFlight；Air仍为已安装build28。
- 先前待办仍保留：WorldEdit档案／游戏内名称关联待定；战斗号召后的头顶菜单空格和农民直接显示建筑列表待修复。已有`userlocal=NukeHour`不能证明这些问题已解决。详见本地续作日志。

## 当前有效状态 — 2026-11-05 原生头像长按移动 build28（Air已安装）

| 范围 | 当前有效结果 |
|---|---|
| 头像操作 | 原版英雄／闲置农民头像支持长按550ms后拖动，松手自动保存；轻点保留原版左键选择。7个英雄槽与闲置农民分别保存，重新创建界面恢复；“应用推荐布局”清除自定义位置 |
| 边界与安全 | HUD显示／隐藏均可使用；保留顶栏间距和屏幕安全边界，避开独立小地图。第二指、系统取消、界面失活、隐藏／替换对象不发送选中或世界命令；拖动取消恢复原位 |
| 实现与真实游戏证据 | guest图形owner调用原版ClearAllPoints／SetPoint，显示、血条和命中共享原生布局；UIKit只接收复制的几何数据。Mac实际游戏截图确认英雄／农民头像移动，且点击新位置切换选择；最终优化代码重新链接成功。无画面裁切／头像替身 |
| 验证 | 最终6项O2聚焦回归通过；23头像＋18HUD＋13视口精确变异全部KILLED且生产源／scratch身份一致；最终中英生产UIKit识别器／真实计时器及小地图避让均通过。UIKit触点由fixture合成，非物理真机手指 |
| 完整iOS产物 | build28实际O2/noLTO已编译、已链接、已开发签名；平台2、94560生成函数与静态HLE保留检查通过。build/portrait-delivery28/ReFrozenIOS.app；既有SDK、SDL、前缀和生成代码复用 |
| 设备部署 | build28已同Bundle更新安装到指定Air M4（UDID <DEVICE_UDID>），设备应用查询确认版本28；无调试器前台进程启动成功，随后PID9648仍在运行。未卸载或清理资源／存档／设置；未操作mini／iPhone，未上传TestFlight。物理长按／菜单／地图未在本轮验收 |
| 恢复入口 | NATIVE_PORTRAITS.md、build/portrait-drag、build/portrait-delivery28/receipt.json。完整优化SEH、冷启动存读档、普通／指定DotA完整对局仍未验；本轮不扩大这些验收结论 |

下方状态为历史记录，保留原文。build27的“头像长按未实现”已由本节替代；当前设备部署为build28。

### 2026-11-05 build28部署记录

- 源码提交：`14d09893584485cfaa03d4dd267b4e3ee0edaae1`；签名App：`build/portrait-delivery28/ReFrozenIOS.app`。安装前严格签名与二进制SHA256复核通过，安装后设备确认bundleVersion28。
- 复现：`xcrun devicectl --timeout 180 device install app --device <DEVICE_UDID> build/portrait-delivery28/ReFrozenIOS.app`；随后以同设备 `device info apps --bundle-id org.refrozen.local.kevin.game`、`device process launch org.refrozen.local.kevin.game`、`device info processes`验证。
- 安装／版本／启动／进程证据及哈希见该目录`air-*.json`和`receipt.json`。已编译、已链接、已安装、进程已启动；实际可见菜单、头像物理拖动与可玩性不由进程结果推断。设备交回用户测试，无本轮后台自动化。

## 当前有效状态 — 2026-11-05 原生视口扩展 build27（未部署）

| 范围 | 当前有效结果 |
|---|---|
| 隐藏下方HUD | 已替换裁切放大：扩展原版实际世界视口、补偿相机投影保持物体比例，新增下方真实场景；世界显示／触控坐标1:1。顶部资源和左侧英雄／闲置农民头像保留，小地图单独显示 |
| Mac真实运行 | Booty Bay原生地图已启动；同起点画面对比672内点、比例0.999308，实际下方地面点击进入原版移动命令。最终O2同地点低对比特征比较476内点、比例1.003578（0.5%容差内），最终合成截图保留。不同随机起点及雾区不足特征的比较作废 |
| 代码与校验 | 两个原版入口完整函数体保留；缓存仅定义名改变，逆变换哈希与前一密封一致。11模块完整结构校验HARD PASS：94560函数、2805958指令、reachable未实现0、documented-unreachable744处／10函数；清单未改 |
| 回归与依赖 | 6项聚焦测试通过；18合成＋13视口／投影／图形owner＋4隐藏HUD输入精确变异全部KILLED且生产源未变。61补丁固定基线重放70文件全部一致；SDL3.4.18及平台依赖前缀不变 |
| 隐藏区域输入 | 修正UIKit旧物品栏／技能栏抢占新增地面，旧小地图不再冒充可见地图；独立小地图按显示位置判断。原ObjC++方法O2主机回归通过；完整UIKit fixture已编译，但两台隔离模拟器启动超时，没有新的识别器运行PASS，保留为验证阻塞 |
| 完整iOS产物 | build27实际O2/noLTO已编译、已链接、已开发签名；iOS平台2、94560生成函数及静态HLE保留检查通过。build/native-viewport-delivery27/ReFrozenIOS.app |
| 设备边界 | 本阶段未操作／安装／启动iPad，Air仍为build26；尚无这项视口修改的真机GPU／触控／连续帧时间证据。未上传TestFlight |
| 未完成 | 原版左侧头像长按移动仍未实现；完整优化SEH、冷启动存读档及普通／指定DotA完整对局仍未验，不由本轮普通C++展开测试替代 |
| 恢复入口 | NATIVE_VIEWPORT.md、build/hud-native-diagnostic、build/native-viewport-delivery27/receipt.json。保留历史失败日志；有效结果按文件哈希复用，后续可部署27做受影响的真机验证 |

以下保留历史记录。下表中的build26为当前设备部署，不是本机最新构建。

## 当前部署状态 — 2026-11-05 Air M4 build26

- 用户要求安装后，已将 `78035d5` 对应的签名 build26 同Bundle覆盖安装到指定 Air M4（UDID `<DEVICE_UDID>`）。未卸载、未清理游戏资源／存档／设置；mini和iPhone未操作。
- devicectl安装success，设备应用查询确认 Nuke War / bundleVersion26 / marketingVersion0.1.0；无调试器前台进程启动success，随后进程查询确认仍在运行。此结果仅证明安装和进程启动，不代表菜单／地图／编队实机验收。
- 证据：`build/control-group-delivery26/air-install.json`、`air-installed-app.json`、`air-launch.json`、`air-processes.json`及receipt。未上传TestFlight。已交回设备供用户测试，无后台自动化任务。
- 本轮功能：实际编队编号／数字键高亮、中英文与四族配色；同时包含build24～25尚未部署的整套触控美术。下方保留构建验证与历史记录。

## 当前有效状态 — 2026-11-05 build26 编队编号显示

| 范围 | 最新有效结果 |
|---|---|
| 编队识别 | 成功编队／选中完整编队后显示“编队 N”，对应数字键高亮；同成员多编队显示全部编号。基于原版实际成员列表，不以按键推断成功；取消／部分选择清除，支持1～10及重绑定 |
| 显示与边界 | 四族配色、中英及系统语言回退；标签位于顶栏下方并穿透触控，菜单／编辑／设置时隐藏。键盘隐藏虚拟键后保留编号信息。guest owner 10Hz只读采样，原子发布，750ms过期隐藏 |
| 验证 | O2 host通过（1线程）；最终生产UIKit中英均通过（各20线程），覆盖实际owner→UI桥接。9 host＋5 UIKit精确变异全部KILLED，源文件未变／scratch还原；独立审查发现的默认英语标签问题已修复重验 |
| 完整App | build26已编译、已链接、已签名；实际O2/noLTO，iPhoneOS平台2、94560生成函数及静态HLE保留检查通过。产物 build/control-group-delivery26/ReFrozenIOS.app |
| 设备与验收 | 本轮未安装／未启动真机／未上传TestFlight，Air仍为build23；mini证据未动。模拟器内存图／UIKit验证不替代真实地图中的编队验收 |
| 证据与续作 | build/control-group-delivery26/receipt.json、preview-zh.png／preview-en.png、优化／链接／签名及变异报告；CONTROL_GROUP_BADGE.md含原版偏移证据、失败排除及复现命令。所有本轮任务已结束，后续可部署build26验证原版编组、召回、死亡及换图 |
| 原有未决 | 完整优化SEH、冷启动存读档及普通／指定DotA完整对局仍未验；四族美术与既有触控结果按未受影响范围复用，不扩大验收结论 |

以下保留历史记录。

## 当前有效状态 — 2026-11-05 build25 整套四族触控界面

| 范围 | 最新有效结果 |
|---|---|
| 四族整套风格 | 人类蓝金钢铁／兽人赤铁皮革／暗夜月银紫玉／亡灵骨甲幽青；继承全部55动作及工具图标，新增独立摇杆底座与摇帽、宽工具条、备选盘、设置和头顶命令框材质。设置中的暗夜／亡灵名称顺序已纠正 |
| 排版及保存 | 中英原生文字标签、无重复快捷键；大面板32pt护角防装饰拉伸，宽条16pt护角；原游戏命令图像及12个目标保留。原布局保存、键鼠隐藏、维修费用下方间距和手势语义保留 |
| 验证 | 最终O2生产UIKit中文／英文通过，峰值28／20线程；真实合成备选盘浏览／长按拖放通过，fixture峰值8线程、XCTest27线程。21个精确变异全部KILLED；含四族裁切、摇杆、面板伸缩、命令框、种族名称及缓存 |
| 完整App | build25 O2/noLTO已编译、已链接、已签名；iPhoneOS平台2、94560生成函数和静态HLE检查通过，包内新图SHA一致。产物 build/touch-system-delivery25/ReFrozenIOS.app |
| 本轮设备范围 | 未操作真机、未安装build25、未上传TestFlight；Air仍保留先前build23。模拟器界面与合成触控不替代真机游戏验收 |
| 证据及恢复 | build/touch-system-delivery25/receipt.json、preview-zh.png／preview-en.png、各族settings／race图、优化参数与链接报告；reference/ios/TOUCH_SYSTEM_V3_PLAN.md列出复现命令。无本轮后台任务；下一项可按用户要求部署build25，再验证游戏中四族自动切换 |
| 未决及失败记录 | 一次未改动的小地图中心映射断言失败仍未定根因；后续诊断、最终中英及变异基线通过。初次合成触控命中失败／runner线程超限已停止并保留，不计入通过。详情TEST_COVERAGE与receipt；完整优化SEH、冷启动存读档及普通／指定DotA完整对局仍未验 |

以下保留历史记录。

## 当前有效状态 — 2026-11-05 build24 四族绘制式触控按键

| 范围 | 最新有效结果 |
|---|---|
| 新美术 | 4套原创6×6图集，共144图块：人类蓝金／兽人黑铁赤红／暗夜月银紫绿／亡灵骨铁幽青。全部55个动作及设置、收起、完成、备选盘、分组、小地图拖动条接入；摇杆中心使用同族罗盘 |
| 排版与行为 | 底部独立原生中英标签，无重复快捷键；宽工具条左图右字。按原有种族检测／手动覆盖选皮肤；保存位置、维修费用下方间距、键鼠隐藏及手势不变。单图集8MiB与小图20MiB缓存预算 |
| 验证 | 旧系统符号方案在新断言下失败；最终O2中英生产UIKit通过，峰值24／11线程；真实合成备选盘手势中文通过，峰值11线程。8个美术精确变异全部KILLED，覆盖语义／种族／裁切／缓存／分配边界／标签／宽条／后备 |
| 完整App | build24 O2/noLTO已编译、已链接、已签名；iOS平台2、94560生成函数及静态HLE检查通过；四张包内图SHA256匹配。产物 build/touch-artwork-delivery24/ReFrozenIOS.app |
| 设备状态 | 本轮未操作真机、未安装build24、未上传TestFlight；Air仍保留先前build23。本轮不宣称真机美术／完整对局验收 |
| 证据及恢复 | build/touch-artwork-delivery24/receipt.json、preview-zh.png／preview-en.png、link-verification.json、sign.log；TOUCH_ARTWORK_V2_PLAN.md列出复现命令。提交后检查工作树即可接续 |
| 既有结果 | build23的备选盘手势记录保留；完整优化SEH、冷启动存读档及普通／指定DotA完整对局仍未验。美术检查不替代游戏验收 |

以下保留历史记录。

## 当前有效状态 — 2026-11-05 build23 备选盘浏览与添加分离

| 范围 | 最新有效结果 |
|---|---|
| 备选盘手势 | 任意图标表面上下滑动浏览；静止按住0.35秒出现预览，再拖出框外安全区域松手才添加。短点、框内松手及取消不添加。屏幕按键拖入备选盘移除保持有效，成功操作自动保存 |
| 原因 | 原即时UIPan抢走图标上的滑动；改用可因移动失败的UILongPress，滚动与已识别的长按拖放互斥 |
| 验证 | 旧实现的真实UIKit合成触摸复现浏览失败；新实现同测试通过，含双向跨边界滚动／短点／框内松手／拖出添加／拖入移除。模拟器证据不替代真机手势验收 |
| 完整App | build23完整O2/noLTO编译、链接、签名通过；iPhoneOS平台2、94560生成函数与静态HLE保留检查通过。同Bundle覆盖安装Air M4并无调试器进程启动成功，保留数据；本轮尚未验实际游戏中手势 |
| 证据及恢复 | build/palette-hold-delivery23；build/palette-hold-gesture-green3.log；TOUCH_POLISH_PLAN.md。中英O2生产UIKit与中英真实合成手势均通过；27项精确变异KILLED |
| 既有结果 | build22地图及摇杆／小地图观察保留；本轮不扩大为连续顺滑或完整对局验收。完整优化SEH、冷启动存读档及普通／指定DotA完整对局仍未验；未上传TestFlight |

以下保留历史记录。

## 当前有效状态 — 2026-11-05 build22 备选盘拖放整合

| 范围 | 最新有效结果 |
|---|---|
| 摇杆 | 改为原guest UI线程按时间积分的模拟量移动，55ms速度平滑，松手即停；O2/LTO边界及4个真实生成函数验证通过，新平滑效果的连续真机观感未验 |
| 小地图 | 从原版CMinimap栅格元数据裁掉居中留边，按实际内容长宽比调整窗口；保留战争迷雾、逆映射和拖动位置。build22 Air正常Booty Bay截图确认宽图紧凑显示，点击后镜头返回基地 |
| 触控布局 | 新默认左右拇指分区、主攻击键层级、种族边框及按压反馈；原保存位置优先。设置→外观与布局→应用推荐布局可主动切换 |
| 备选盘 | 屏幕自适应放大、标题移动；盘内拖出添加、屏幕动作拖入移除，左手物理落点／取消还原／自动保存已通过O2生产UIKit中英文测试，22项UIKit精确变异通过 |
| 完整App | build22完整O2/noLTO已编译、已链接、已签名；平台2、94560生成函数及静态HLE检查通过。已同Bundle安装指定Air并无调试器启动，真实Booty Bay运行；已观察拖入移除、拖出恢复及退出／重开编辑 |
| 证据 | build/touch-polish-delivery21、build/touch-polish-delivery22；HUD_CONTROLS.md。build21后续自动化在启动测试运行器时CoreDevice连接失效，不计移动验收 |
| 原有门禁 | 完整优化SEH、冷启动存读档、普通及指定DotA完整对局仍未验；本轮未上传TestFlight |

以下为历史追加记录，保留各阶段原始结论。

## 当前有效状态 — 2026-11-05 Air build20 摇杆真实输入修复

| 范围 | 最新有效结果 |
|---|---|
| 摇杆根因与修复 | 真实UIButton未调用UIControl追踪钩子；改为独立直接触摸识别器。Air正常地图中心拖动、四方向、斜向持续2秒及松手停止均已观察；中心长按仍能编辑。用户也确认可以移动视角 |
| HUD与小地图 | 修正CGameUI+3c0的CMinimap及嵌入布局+f8..104；旧+3f4其实是头像。Air截图为真实地图；世界裁剪排除凸出底框。地图上下黑边及摇杆移动顺滑度待本轮继续优化 |
| 构建与安装 | O2/noLTO完整iPhoneOS App已编译、已链接、已签名、同Bundle安装Air build20；平台2、94560生成函数及HLE保留检查通过。无调试器进程启动，Booty Bay地图真实运行 |
| 回归 | O2/LTO摇杆模型、中英O2生产UIKit通过；新增直接触摸3项及原镜头4项精确变异KILLED。HUD9项、菜单36项精确变异通过，证据见HUD_CONTROLS.md |
| 验收范围 | 已观察真实摇杆镜头，不等于完整对局通过。首次补测已进入失败弹窗，弃作镜头证据；重开地图后的live-center-drag才是有效补测。未上传TestFlight |
| 当前任务 | 优化摇杆丝滑度、按地图长宽比收紧小地图、参考手游重新整理触控布局和按键视觉；保留用户自定义布局 |
| 依旧未验 | 完整优化SEH、冷启动存读档、普通及指定DotA完整对局门禁保持开放 |
| 恢复入口 | build/stick-delivery20/receipt.json、live-stick-map-contact.png及原xcresult；HUD_CONTROLS.md、WORKLOG.local.md |

以下保留历史追加记录；本表替代build12锁屏状态。

## 当前有效状态 — 2026-11-05 摇杆、底部HUD与独立小地图

| 范围 | 最新有效结果 |
|---|---|
| 摇杆 | 持续推杆时拒绝长按编辑识别，避免取消追踪；中心静止长按仍可编辑。O2模型、实际UIKit追踪与长按委托回归通过，连续真实触控待验 |
| HUD入口 | 设置 → 操作与显示 → 隐藏下方HUD；独立于隐藏虚拟按键，自动保存，中英文界面回归通过 |
| 小地图 | GPU合成独立小地图，默认右上、位于设置／收起下方；拖动上方拖动条移动，完整模块约束在安全区，位置跨进程保存，左手布局拖动保持物理方向；逆映射返回原小地图坐标 |
| 运行时边界 | 原HUD仍供指令图集采样，不调用会清除输入控制器的ShowInterface；世界与小地图合成后同步触摸／鼠标坐标，原HUD回调和查看旁路逆映射。补丁0060与固定前59补丁重放逐字一致 |
| 本机证据 | O2 ASan/UBSan合成／ClientPoint、摇杆／指针／SDL事件／偏好校验／生产菜单桥接及中英O2 UIKit通过；7 host + 5 UIKit精确新变异均KILLED。build/hud-*.log、HUD_CONTROLS.md |
| 完整App | O2/noLTO完整iPhoneOS编译链接通过；平台2／94560函数／静态HLE检查通过；build/hud-delivery12/ReFrozenIOS.app，0.1.0(12)，开发签名有效 |
| Air | 固定UDID <DEVICE_UDID>，同Bundle覆盖安装成功，设备查询确认build12；未卸载／删除数据。此前build11启动被系统Locked拒绝；build12安装后仍锁定，未重复启动，已请求解锁 |
| 验收边界 | 本轮已编译、已链接、已签名、已安装；本轮未启动／未确认菜单／未验可玩。新GPU显示、真实摇杆持续推动、小地图拖动和导航待真机验证；没有上传TestFlight |
| 依旧未验 | 完整优化SEH、设备冷启动存读档、普通及指定DotA完整对局原门禁不变。世界以等比cover填满底HUD区域，会裁两侧世界视野，尚未改变游戏投影 |
| 续作 | HUD_CONTROLS.md；build/hud-delivery12中的签名／安装／锁屏日志及receipt.json；设备解锁后启动现有build12，再用正常玩家输入验证 |

以下均保留为历史记录；本表替代旧“隐藏HUD尚未实现”的当前结论。

## 安装检查点 — 2026-11-05

用户再次要求安装；源码7c79225对应的0.1.0(10)已重新覆盖安装到指定Air M4，
设备查询确认Nuke War build10。签名／源文件／可执行哈希复核通过；同Bundle、
未卸载或清理数据。当前设备已解锁，无调试器进程启动成功；未自动开始地图，
本次不计菜单／跟随观感／祭坛高度验收。证据：
`build/install-air-20261105-012833/receipt.json`。

## 当前有效状态 — 2026-11-04 平滑跟随与稳定头顶菜单

| 范围 | 最新有效结果 |
|---|---|
| 镜头 | 修复16ms门限丢弃15ms帧的问题；缓冲模式保留按时间指数平滑。手动拖动／摇杆／原版小地图暂挂执行，重新点选单位或跟随键恢复，保存的开关保持开启 |
| 头顶菜单 | 交互锚点使用模型绑定几何和实例变换，固定初始可见几何成员；动画骨骼和特效闪烁不再改变高度。位置用CADisplayLink刷新；像素仍限4Hz，共享只读像素避免逐帧深复制 |
| 自动隐藏／设置 | 默认闲置3秒隐藏，可在操作与显示关闭并自动保存；持续按住不会隐藏，重新选中同一单位可重新打开。设置内开关可直接关闭暂挂中的跟随 |
| 本机验证 | O2/LTO跟随及实际生成函数、O2 ASan/UBSan模型／生产桥接、中英O2 UIKit和独立进程持久化通过；26跟随／36菜单／7界面精确变异KILLED，见VIEW_CONTROLS_PLAN.md |
| 完整App／Air | 当前整合已O2/noLTO编译链接，平台2／94560函数／静态HLE保留通过；含设置边界修复的开发版10同bundle覆盖安装Air M4，签名／安装成功 |
| 真机验收 | 上次无调试器启动明确被设备锁定拒绝，安装后lockState仍passcodeRequired=true；尚未验证本轮跟随观感、暴风祭坛位置或真实游戏启动。已请求解锁；未操作mini／iPhone，未上传TestFlight |
| 未完成 | 隐藏下方HUD并独立拖动小地图仍未实现；完整优化SEH、设备冷启动存读档及普通／指定DotA完整对局门禁不变 |
| 恢复入口 | VIEW_CONTROLS_PLAN.md、CAMERA_FOLLOW.md、WORKLOG.local.md；build/view-controls-delivery10/receipt.json及view-*.log |

下方保留历史记录；本表取代旧“松手恢复跟随”和build7当前状态。

## 当前有效状态 — 2026-11-04 跟随自动保存及设置修复

| 范围 | 最新有效结果 |
|---|---|
| 跟随开关 | 无需先选单位即可开启，立即保存；独立进程重启恢复，跨地图保留。空选中等待合法目标，手动拖动／摇杆暂挂、松手恢复 |
| 设置／位置 | 操作与显示仅保留设置控件，说明及通用文字入口移入操作帮助；设置／收起键含旧保存位置均保持在维修费用条下方12pt间距 |
| 回归 | O2/LTO核心、独立进程持久化、生成镜头函数及中英O2生产UIKit通过；22host／5UIKit精确变异KILLED，源文件身份核验一致 |
| 完整App | O2/noLTO编译链接及平台2／94560函数／HLE保留检查通过；开发签名0.1.0(7)同bundle覆盖安装Air M4，devicectl无调试器进程启动成功 |
| 验收边界 | 当前真机触控／跟随效果尚未验收；本轮未上传TestFlight，完整优化SEH、冷启动存读档和普通／DotA完整对局门禁不变 |
| 恢复 | CAMERA_FOLLOW.md；build/follow-persistent-delivery/receipt.json、install.json、launch.json；本轮测试和构建进程已结束 |

下方保留历史记录；安装／进程启动不等于菜单可见或可玩。

## 当前有效状态 — 2026-11-04 build5 启动回归修复

| 范围 | 最新有效结果 |
|---|---|
| 根因 | build5遗漏显式预检凭据，stamp变为pending；Air最新日志明确guest execution withheld，实际黑屏；此前进程启动成功不代表游戏可运行 |
| 修复 | 重新验证现有凭据的15输入哈希／3原始证据及生成代码provenance后显式restamp；新增发布前拒绝pending／损坏stamp，未跳过门禁 |
| 回归 | 新测试RED→GREEN、3项精确变异KILLED，输入provenance／缓存设置回归PASS；完整iOS链接／94560函数检查PASS |
| 设备 | Air M4同bundle覆盖安装0.1.0(6)，无调试器启动后实际启动器及可用开始按钮已截图；未卸载、未删除游戏／存档 |
| 待验 | 当前完整游戏菜单正在验证；整局／完整优化SEH等原有未验范围不变；build6 IPA已打包签名，尚未上传 |
| 恢复 | STARTUP_RELEASE_GATE.md；build/air-build5-failure-20261104与build/air-startup-fix-20261104 |

下方保留历史记录；build5“已启动”仅为进程状态，现明确已证实存在启动回归。

## 当前有效状态 — 2026-11-04 build5 已安装 Air

| 范围 | 最新有效结果 |
|---|---|
| 用户授权／设备 | 用户要求将最新版安装到iPad；明确沿用Air M4 `<DEVICE_UDID>`，未操作mini／iPhone |
| 安装来源 | 已交付TestFlight的0.1.0（5）发布payload原样复制，仅改回现有本地Bundle并重新开发签名；可执行UUID一致、其余资源校验一致 |
| 已安装／已启动 | devicectl安装success；设备查询确认0.1.0（5）；无调试器前台启动success，PID8470并仍在进程表；未宣称菜单／触控／对局验收 |
| 数据 | 使用现有`org.refrozen.local.kevin.game`覆盖更新，未卸载／删除数据；更新后install、drive_c和registry仍在 |
| 证据／产物 | build/air-build5-20261104/ReFrozenIOS.app、deployment-receipt.json、install.json、launch.json及apps-after.json；源码2dc5221 |
| 待验 | 新版真机手势／物理键鼠、完整优化SEH、冷启动存读档、普通／指定DotA完整对局仍未验收 |

下方保留此前本机和TestFlight记录；此前“不操作iPad”限制已由最新安装授权覆盖。

## 当前有效状态 — 2026-11-04 操作帮助与 TestFlight 收尾

| 范围 | 最新有效结果 |
|---|---|
| 分支与边界 | port/ios-native；沿用固定版本／生成代码／缓存；本轮仅本机与专用模拟器，不操作 iPad；TestFlight 上传已获用户授权 |
| 操作帮助 | 设置第五页“操作帮助／Controls Help”；12节覆盖选择、智能命令、镜头／跟随、取消、技能下拉／长按、背包、编队、布局／自定义键、输入、键鼠、性能与存读档排查 |
| 回归 | 7组host及中英O2生产UIKit通过；iPad／窄屏实际宽度测量、全文滚动及不发游戏输入已验；3项精确变异KILLED，生产未变异／scratch恢复 |
| 完整iOS App | 最新缓存App实际O2/noLTO编译、链接通过；平台2／94560生成函数／静态HLE与函数表核验；CMake输入App未签名，发布包另行签名 |
| 发布 | 0.1.0（5）分发签名／校验通过；Transporter已交付（11月4日16:36）且App已完成处理；Beta审核／测试者可用性未确认；源码2dc5221，IPA与回执位于build/testflight-005 |
| 仍待验 | 当前Air功能／物理键鼠、完整优化SEH、设备冷启动存读档、普通及指定DotA完整对局；本机帮助页通过不替代这些验收 |
| 恢复入口 | CONTROLS_HELP.md、TESTFLIGHT.md、WORKLOG.local.md；build/controls-help-20261104及assessment.json |

下方保留历史记录；设备／上传边界以上表和后续实际交付记录为准。

## 当前有效状态 — 2026-11-04 触控覆盖补全

| 范围 | 最新有效结果 |
|---|---|
| 分支／设备边界 | port/ios-native；接续既有缓存和固定版本；仅 Mac／专用模拟器，无真机发现、控制、安装或上传 |
| 技能操作 | HUD／头顶技能短按施放；下拉24pt且纵向主导发一次原版右键，切换原版支持的自动施法／自动修理；原地550ms长按仅查看，松手不施放；固定悬浮键长按仍编辑布局 |
| 背包 | 复用 e424aa0 安全查看／拖动重排及真实Mac空槽来回移动证据；占用槽交换与重排后冷启动存读档尚未验证 |
| 编队／自定义按键 | 编队6～10（6～0）及8个自定义键可从备选盘添加；Ctrl／Shift／Alt组合、位置／显隐／绑定保存重载已通过；组合键紧凑标签，完整名称保留在编辑器与无障碍描述 |
| 本机验证 | 7组host＋中英O2生产UIKit＋host变异协调器exit0；4host／7UIKit人为错误精确KILLED；有界测试结束并清理；详见EXPANDED_TOUCH_KEYS.md |
| 完整iOS App | expanded-keys-candidate/ReFrozenIOS.app 实际O2/noLTO编译／链接／本地ad-hoc签名通过；平台2、94560生成函数、静态HLE／函数表及55平台源身份核验；本轮未安装／未真机启动 |
| 仍待验 | 完整优化SEH／host-preflight、当前Air功能／物理键鼠、普通30–60分钟及指定DotA完整对局、设备冷启动存读档；额外键入口不等于地图专属功能或原版镜头旋转已实测 |
| 恢复入口 | EXPANDED_TOUCH_KEYS.md、TOUCH_COMPLETION_PLAN.md、WORKLOG.local.md；build/expanded-touch-keys-20261104/assessment.json 与候选receipt.json |

下方按原样保留历史记录；旧“自定义键待实现”以本表为准。

## 当前有效状态 — 2026-11-04 下拉自动施法／长按查看

| 范围 | 最新有效结果 |
|---|---|
| 设备边界 | 用户使用iPad；仅Mac／专用模拟器，不发现、控制、安装真机或上传 |
| 技能手势 | HUD／头顶格短按原左键；下拉24pt且纵向主导发送一次原右键；原地550ms长按仅悬停查看说明，松手不施法；固定悬浮键仍长按编辑 |
| 安全与回归 | 完整状态／尺寸／新鲜度及生命周期检查保留；4组host、中文／英文O2 UIKit通过，6项技能变异精确KILLED，测试边界见SKILL_AUTOCAST.md |
| 原版消费者 | Mac完整Human Booty Bay：首次纯悬停显示修理说明，右键切换原版自动修理；旧月亮井自动施法证据复用。测试为短单人局，不计对局验收 |
| 完整iOS App | command-gesture-candidate/ReFrozenIOS.app 已编译／链接／严格本地签名；实际O2/noLTO、94560生成函数、54平台源身份收据；未安装／未真机启动 |
| 继续工作 | 背包安全查看／重排、编队6～10与扩展键盘入口仍待实现；全部设备／优化异常／普通及DotA完整对局门禁保持待验 |
| 恢复 | TOUCH_COMPLETION_PLAN.md、SKILL_AUTOCAST.md、WORKLOG.local.md；build/command-gesture-20261104与original-v5原始证据 |

下方保留历史记录；旧“长按右键”由上表替代。

2026-11-04 触控覆盖审计见 [TOUCH_FUNCTION_AUDIT.md](TOUCH_FUNCTION_AUDIT.md)：
确认库存槽位重排、编队6～10、安全说明查看、白名单外键盘专用操作和镜头旋转的入口缺口；
聊天频道属入口不便，双击、多选库存、运输、小地图及修饰组合分别保留待验。
本轮三组O2/LTO本机定向回归exit0，没有改生产逻辑、打包、安装或操作真机。

本机功能逐项核验见 [LOCAL_FEATURE_CHECKPOINT.md](LOCAL_FEATURE_CHECKPOINT.md)：
当前源码4c26b41，八组host与中英O2 UIKit新鲜回归通过，完整候选59源文件／二进制／签名一致。
此检查点不替代真机、完整优化异常与普通／DotA完整对局验收；不操作用户保留的iPad。

## 当前有效状态 — 2026-11-03 技能长按自动释放

| 范围 | 最新有效结果 |
|---|---|
| 设备边界 | 用户使用 iPad；本轮仅 Mac／专用模拟器，没有发现、控制、安装真机或上传 |
| 技能触控 | HUD／头顶命令短按保留左键，长按550ms发原版右键；头顶按住期间仅在完整状态相同情况下续用新快照，松手不重复施法；固定悬浮捷径长按仍编辑布局 |
| 回归证据 | 中英 O2 UIKit bridge PASS；4项技能变异精确 KILLED、生产未变异／scratch恢复；gesture／popup／inventory三组host PASS；合成触点和状态生命周期是测试边界 |
| 原版功能测试 | Mac完整原游戏月亮井真实提示显示关闭→开启→关闭；三次生产队列3／3／1，短按进入“选择目标”、Escape恢复；截图已检查，非iPad验收 |
| 完整 iOS App | skill-complete-candidate/ReFrozenIOS.app 已编译／链接／严格本地ad-hoc签名；实际O2/noLTO、94560生成函数；本轮未安装／未真机启动 |
| 复用与未验 | 原聊天／镜头／装备／商店及Mac正常结算证据保留；完整优化SEH与host-preflight、当前功能Air／物理蓝牙、30–60分钟普通与指定DotA完整对局、真机冷启动存读档仍待验 |
| 恢复 | SKILL_AUTOCAST.md、WORKLOG.local.md；原版v3证据见build/skill-autocast-original-v3；完整候选已备好，按设备边界暂不安装 |

下方保留历史追加记录，以本表为当前有效范围。

## 当前有效状态 — 2026-11-03 原生聊天输入与完整 App 本机检查

| 范围 | 最新有效结果 |
|---|---|
| 设备边界 | 用户使用 iPad；仅 Mac／专用 iOS 模拟器，不发现、控制、安装真机或上传 |
| 聊天输入 | 修复 Input 只发 Return 而不打开键盘；中英 UIKit O2 确定／取消／重开 PASS；聊天限制127编码字节，通用输入限制不变 |
| 完整游戏消费者 | 同一组 UIKit 事件在完整 Mac 原游戏显示 NukeHour 聊天并可重开空框；75秒有界测试已回收，峰38线程，不算对局 |
| 回归与变异 | 八组 host 回归 PASS；八个文字 host／三个聊天 UIKit 及五个聊天边界变异精确 KILLED，生产未被变异、scratch恢复；普通 bridge UI PASS |
| 完整 iOS App | chat-complete-candidate/ReFrozenIOS.app 已编译／链接／本地签名，实际O2/noLTO，94,560生成函数；本轮未安装／未真机启动 |
| 复用证据 | 本机绝对／缓冲英雄及两单位编队跟随、背包丢弃拾回／种族及中立商店、正常判负结算与独立进程存读档仍有效，范围见原记录 |
| 未验门禁 | 当前功能Air、物理键鼠、普通30–60分钟与指定DotA完整对局及真机冷启动存读档；完整优化SEH／host-preflight仍未解除 |
| 恢复 | CHAT_INPUT.md、WORKLOG.local.md；聊天本机及模拟器测试已结束，接续异常路径与独立本机工作 |

下方保留历史追加记录，以本表为当前有效范围。

## 当前有效状态 — 2026-11-03 本机正常结算与冷启动背包存读档

| 范围 | 最新有效结果 |
|---|---|
| 设备边界 | 用户使用 iPad；仅 Mac／专用 iOS 模拟器，不发现、控制、安装真机或上传 |
| Mac 正常结算 | Booty Bay 对中等电脑，原版判负与结算 00:15:51、保存真实录像、返回大厅；15分51秒不计30–60分钟验收，建筑落点失败不计建造通过 |
| 装备存读档 | 原版 F6 保存地面卷轴，进程结束后独立进程读档，六槽空／卷轴保留，再正常拾回同一 stwp 引用；75秒有界阶段均已回收，峰38线程 |
| 模拟器 | 本轮中英生产 UIKit／bridge 回归 PASS；单／双指 pan、pinch、摇杆、背包及跟随设置；fixture 边界不替代完整游戏／真机 |
| 完整 iOS App | 生产源未变；复用 inventory-reviewed-candidate 已编译／链接／本地签名和59源文件身份检查；本阶段未安装 |
| 待验门禁 | 物理蓝牙、当前功能 Air、普通30–60分钟及指定 DotA 完整对局、真机冷启动存读档；完整优化 SEH 仍未通过 |
| 证据／恢复 | LOCAL_MATCH.md、INVENTORY_TOUCH.md、WORKLOG.local.md；本机对局与存读档日志、录像、哈希均留在忽略的 build 下；当前无本项目后台游戏 |

下方保留历史追加记录，以本表为当前有效范围。

## 当前有效状态 — 2026-11-03 本机商店距离复核

| 范围 | 最新有效结果 |
|---|---|
| 设备边界 | 用户使用 iPad；仅 Mac／专用模拟器，不发现、控制、安装真机或上传 |
| 商店距离 | 完整 Mac Booty Bay：英雄离开己方仍可见的神秘藏宝室，商品面板正常打开；点击购买后原版提示“一个有效的支持目标必须在附近。”；实际截图已检查 |
| 商店交易 | 复用 6522e0f 中立商店买入／卖出及 24edb35 种族商店交易证据；距离提示不冒充同场返回购买／背包差量断言 |
| 当前回归 | 五组背包／键盘／镜头模型／生成镜头调用／交易证据回归 exit0，build/local-continuation-20261103b/results.json |
| 完整 iOS App | 59 个生产源文件哈希及候选二进制、严格签名再次一致；已编译／链接／本地签名，当前阶段未安装／未真机启动 |
| 测试局限制 | 480 秒单人诊断局已回收，峰值37线程；没有对手，不算正常对局。原计划返回购买在截止前未执行，F6未生成存档 |
| 下一项 | 保留已验证功能，继续本机真实对手场景；Air／物理蓝牙／普通及指定 DotA 完整对局、完整优化 SEH 门禁保持待验证 |

下方保留历史追加记录；旧距离“未验证”由上表中的有限观察替代。

## 当前有效状态 — 2026-11-03 中立商店本机交易验证

| 范围 | 最新有效结果 |
|---|---|
| 设备边界 | 用户正在使用 iPad；本轮仅完整 Mac 游戏，不发现、控制、安装真机或上传；既有专用模拟器结果继续复用 |
| 中立商店 | Turtle Rock：真实买入速度之靴 bspd；生产背包拖拽队列售出回城卷轴 stwp，靴子引用／代数保持一致；截图可见原版 +175 提示 |
| 交易证据 | inventory-neutral-autoplay-v3：六槽前后身份断言及 15 项证据哈希 PASS；七项检查器测试 PASS；520 秒有界场景结束并回收，峰值 38 线程 |
| 距离限制 | 未验证：远处商店未打开交易面板，后续点击仍是英雄指令；不把背包没变化算作拒绝购买通过 |
| 已有功能 | 复用真实 Mac 镜头绝对／缓冲跟随、丢弃／拾回／种族商店；中英 O2 UIKit 镜头手势、文字确定／取消与键鼠 Refresh 测试及精确变异结果 |
| 完整 iOS App | 生产代码未变；inventory-reviewed-candidate 已编译／链接／本地签名；本轮重新确认 59 源文件、二进制哈希和严格签名一致；未安装 |
| 未通过门禁 | 新功能真机／物理蓝牙、普通及指定 DotA 完整对局；优化 SEH 全游戏门禁仍未解除；Mac 交易场景不是完整对局 |
| 恢复入口 | INVENTORY_TOUCH.md 末尾及 WORKLOG.local.md；本轮无后台游戏／测试进程。仅在有新假设时补测距离限制，不重复旧固定路线失败 |

下方保留历史追加记录。

## 当前有效状态 — 2026-11-03 键鼠刷新模拟器验证

| 范围 | 最新有效结果 |
|---|---|
| 设备边界 | 用户使用 iPad；仅 Mac／专用 iOS 模拟器；不发现、控制、安装真机或上传 |
| 键鼠切换 | O2 生产 Refresh：键盘、鼠标、同时连接、全部断开，中英 PASS；隐藏快捷键、保留可点击设置与手势、释放 Ctrl、显式恢复及断开恢复均有断言 |
| 测试有效性 | 五项连接识别／释放／设置显隐／手势故障精确 KILLED，production 未改、scratch 恢复；既有中文布局＋production bridge 新鲜回归 PASS |
| 原生输入框 | 复用 bd66d91 中英实际确定／取消／重开及可见系统软键盘证据；物理蓝牙和真机仍未验证 |
| 完整游戏 | 复用完整 Mac 跟随／背包丢弃拾取／种族商店交易证据；新本机中立商店有界场景进行中，未宣称成交 |
| 完整 iOS App | 生产代码未变，复用 inventory-reviewed-candidate 已编译／链接／本地签名产物；本轮未安装 |
| 未通过门禁 | 新功能真机／物理键鼠、普通及指定 DotA 完整对局；优化 SEH 完整语义门禁仍未解除 |
| 续作 | WORKLOG.local.md 记录中立商店进程和命令；旧脚本 click 忽略坐标，改用 pointer 再 click 收集新证据 |

下方保留历史追加记录。

## 当前有效状态 — 2026-11-03 文字确定／取消模拟器验证

| 范围 | 最新有效结果 |
|---|---|
| 设备边界 | 用户使用 iPad；仅本机 Mac／专用 iOS 模拟器；不发现、控制、安装真机或上传 |
| 原生输入框 | O2 生产 ShowGameText 中英实际 XCTest 确定／取消／重开 PASS；NukeHour 保留→Hero 更新→取消仍保留 Hero；text-actions-final-{zh,en}.log |
| 系统键盘 | 中文最终模拟器截图可见软键盘，XCTest visible=true；测试夹具固定无硬件键盘，生产策略未改；不等同真机／蓝牙验证 |
| 故障注入 | 确定／取消两项精确 KILLED，50 个 production／scratch 身份恢复；四项文字 host 回归 exit0 |
| 镜头／背包 | 沿用此前真实 UIKit、完整 Mac 跟随／丢弃拾取／种族商店证据；中立商店仍待成交证据 |
| 完整 iOS App | 生产代码未变，复用 inventory-reviewed-candidate 已编译／链接／本地签名产物，本轮未安装 |
| 尚未通过 | 新增功能真机／物理键鼠、普通及指定 DotA 完整对局；优化 SEH 完整语义门禁仍未解除 |
| 续作 | WORKLOG.local.md 保存本机中立商店限时场景；本次文字测试均已结束，继续有证据驱动的本机交易验证 |

下方保留历史追加记录。

## 当前有效状态 — 2026-11-03 原生文字面板本机验证

| 范围 | 最新有效结果 |
|---|---|
| 设备边界 | 用户使用iPad；仅完整Mac游戏及专用iOS模拟器；不发现、控制、安装真机或上传 |
| 原生文字面板 | 生产ShowGameText真实UIKit，O2中英PASS；默认NukeHour、焦点、有效/空/超长/不可编码文字及未确认不提交均有断言；text-prompt-{zh,en}-final.log |
| 文字故障注入 | TEXT-UI-NAME/VALIDATE/FOCUS三项精确KILLED；生产文件未变，scratch已恢复；text-prompt-mutation.log |
| 文字边界 | UITextField将换行规范化为单个空格，原始encoder仍拒绝控制字符；session/encoding/真实guest wrapper回归exit0；尚未验证面板确定/取消和系统软键盘显示 |
| 镜头 | 复用743f315的中英真实UIKit/production bridge、4项UIKit与8项模型/出口变异证据；完整Mac镜头跟随证据独立保存 |
| 商店 | 种族商店买卖已观察；三次中立补充场景均有界退出并回收，未成交或出生守卫拒绝固定路线；暂挂中立交易验收，不据此猜改产品 |
| 完整iOS App | 生产代码未变，复用inventory-reviewed-candidate已编译/链接/本地签名产物；本轮未安装，不宣称新功能真机通过 |
| 仍待验 | 中立商店距离/拒绝/交易、物理键鼠、系统软键盘/新增功能真机；普通及指定DotA完整对局；优化SEH完整语义门禁仍未解除 |
| 续作 | 无本项目游戏/测试后台进程；WORKLOG.local.md保存有界场景与下一步。接着补测文字面板原生确认/取消操作 |

下方保留历史记录。

## 当前有效状态 — 2026-11-03 UIKit镜头回归续作

| 范围 | 最新有效结果 |
|---|---|
| 设备边界 | 用户使用iPad；仅完整Mac游戏及专用iOS模拟器；无真机发现、控制、安装或上传 |
| 真实UIKit镜头 | O2生产RFGameGesture/RFControls/摇杆与production bridge：中英PASS；单指平移、双指平移无误缩放/抬指点击、pinch保持跟随、生命周期只释放一次、摇杆归零均有断言；camera-uikit-{zh,en}-complete.log |
| 故障注入 | UIKit四项精确KILLED，production/scratch身份恢复；已有8项模型/出口变异仍精确KILLED，见CAMERA_CONTROL_TESTS.md |
| 其他本机回归 | 6项镜头/手势与5项背包/文字/键鼠回归exit0；中文非bridge布局也PASS，camera-uikit-zh-layout.log；本次提交前production bridge及origin再次exit0 |
| 测试修复 | origin提取在sourcePoint前截止；生命周期释放观察最终SDL出口。均未改产品逻辑或放宽原断言；一次12线程外层上限触发，按既有32线程重跑PASS/峰21，原日志保留 |
| 商店 | 种族商店买卖证据复用；中立shield场景超时并已回收，英雄存活到商店附近但未成交，非产品通过；新精确路线场景正在独立运行 |
| 完整iOS App | 生产代码未变，复用inventory-reviewed-candidate已编译/链接/本地签名产物；本轮未安装，不宣称新功能真机通过 |
| 仍待验 | 中立商店距离/拒绝/交易；物理键鼠、iOS系统键盘/新增功能；普通及指定DotA完整对局；优化SEH完整语义门禁未解除 |
| 续作 | WORKLOG.local.md、CAMERA_CONTROL_TESTS.md、INVENTORY_TOUCH.md；所有游戏/生成代码/截图/产物继续忽略 |

下方保留历史记录。

## 当前有效状态 — 2026-11-03 本机真实商店交易

| 范围 | 最新有效结果 |
|---|---|
| 测试边界 | 用户使用 iPad；仅本机完整 Mac 游戏和专用模拟器；本轮无真机发现、操作、安装及 TestFlight 上传 |
| 种族商店 | 完整 Mac 正常建店、采金、建祭坛、训练英雄后买到 sreg；生产背包队列向商店售出 stwp，原物品消失、sreg 身份保留、金币3910→4115（含采金）；build/inventory-trade-adaptive/assessment.json |
| 交易范围 | 关闭对手的独立诊断，不计完整对局；中立商店/距离/拒绝仍在独立验证 |
| 文字回归 | 修复测试源码提取越界，未改生产逻辑；session/encoding/真实SDL WM_CHAR 三项 exit0，IOS-TEXT1/2 精确 KILLED；text-local-recheck/final-results.json |
| 镜头跟随 | 沿用完整 Mac 159条原版getter证据；绝对/缓冲最终收敛，详见 CAMERA_FOLLOW.md；不是本轮真机通过 |
| 完整 iOS App | 生产代码未变，沿用 a57ff49 已编译/链接/本地签名的 inventory-reviewed-candidate；本轮未安装，不能宣称新增功能真机通过 |
| 仍待验 | 中立商店、新增功能真机/物理蓝牙/系统键盘、完整普通和指定DotA对局；优化SEH完整语义门禁未解除 |
| 恢复 | WORKLOG.local.md 保存当前独立中立商店进程及脚本；所有游戏、生成代码、截图和产物均在忽略目录 |

下方保留历史记录。

## 当前有效状态 — 2026-11-03 本机完整游戏镜头复核

| 范围 | 最新有效结果 |
|---|---|
| 测试边界 | 用户正在使用 iPad；仅本机完整Mac游戏与专用iOS模拟器；本轮无真机发现、控制、安装和TestFlight上传 |
| 镜头跟随 | 完整Mac原版游戏159条实际getter样本：绝对92、缓冲67；英雄正常移动，两模式静止后收敛；不是iOS真机通过，详见CAMERA_FOLLOW.md |
| 回归 | 五项定向测试全部exit0，build/inventory-continuation/follow-checkpoint/results.json；生产源码未变 |
| 光标排查 | 独立只读观察器证明本次kind0A/mode0原绝对路径更新缓存正确；不引入缺乏依据的合成事件修复 |
| 商店 | 原正常存档建造被Cantplace拒绝并遭电脑进攻，买卖未验收；正在通过正常菜单关闭对手建立独立交易场景，不计完整对局 |
| 完整iOS App | 沿用a57ff49已编译、已链接、已本地签名的build/inventory-reviewed-candidate/ReFrozenIOS.app；SHA1c4c3fb4111ea04c3aa3df5047283a42576237a57903c9bc65be77efd7c0e754；本轮未安装 |
| 仍待验 | 真实商店买卖/拒绝/距离、物理蓝牙及系统键盘、新功能iOS真机、普通/指定DotA完整对局；不解除优化SEH完整语义门禁 |
| 续作 | WORKLOG.local.md记录当前本机运行；INVENTORY_TOUCH.md及CAMERA_FOLLOW.md保存可复现命令与证据边界 |

下方保留历史追加记录；最新测试限制覆盖旧设备步骤。

## 当前有效状态 — 2026-11-03 装备与键鼠整合复核（仅本机）

| 范围 | 最新有效结果 |
|---|---|
| 测试边界 | 用户使用 iPad；只运行 Mac 完整游戏和专用 iOS 模拟器；本轮无真机发现、控制、安装或 TestFlight 上传 |
| 功能 | 背包轻点后点地面、550ms按住拖出；默认“输入框”；键盘或鼠标默认隐藏虚拟按键与头顶框，保留设置和直接触控，可显式恢复 |
| 原版游戏验证 | build/inventory-complete-snapshot：450HP大法师丢弃后六格空、拾回同一物品身份、Keypad7使用后六格空且出现回城效果；截图、只读快照及哈希均保存。不是完整对局 |
| 审查修复 | source坐标经FitRect仅映射一次；键盘/文本及取消事件使未消费目标也失效；延迟按下前重验原物品、代数、原目标控制器和750ms期限；不改游戏物品/金币状态 |
| 回归 | 39/39 model/bridge/SDL变异精确KILLED，生产/scratch身份一致；另3个UIKit变异KILLED；中英真实UIKit+生产bridge，横/纵黑边和Retina PASS；独立复核未发现新的重要问题 |
| 完整App | 已编译、已链接、已本地签名；O2/无LTO；iPhoneOS平台2、94560生成函数/HLE；build/inventory-reviewed-candidate/ReFrozenIOS.app；本轮未安装/未真机启动 |
| App身份 | SHA256 1c4c3fb4111ea04c3aa3df5047283a42576237a57903c9bc65be77efd7c0e754；review-candidate-receipt.json、review-link.json、strict签名证据在build/inventory-continuation |
| 固定依赖 | x86recomp ad1b16b、SDL3.4.18保持；59补丁从固定基线重放，69受影响文件匹配，review-patch59-replay.json |
| 仍待验 | 商店实际买卖正在Mac正常地图验证；物理蓝牙、iOS系统键盘、真机新增手势、普通/指定DotA完整对局、优化SEH全链路未通过本轮解除门禁 |
| 续作入口 | INVENTORY_TOUCH.md；build/inventory-shop-verified（正常建商店）；WORKLOG.local.md保存当前进程和命令 |

下方保留历史；以上证据覆盖旧候选产物和旧统计。

## 当前有效状态 — 2026-11-03 延迟目标点击整合（仅本机）

| 范围 | 当前结果与证据 |
|---|---|
| 设备边界 | 用户正在使用 iPad；仅 Mac 完整游戏与专用 iOS 模拟器，不发现/控制/安装真机，也未上传本轮 TestFlight |
| 镜头 | f6c28a4 已实现绝对/缓冲跟随；手势和摇杆本机链路及生成函数夹具通过，真机效果待验 |
| 背包与输入 | 轻点背包→地面丢弃、550ms按住拖出；默认“输入框”按钮；检测键盘或鼠标默认隐藏虚拟按键与头顶框，保留设置和直接触控，可在设置恢复 |
| 真正游戏结果 | Mac 完整游戏中存活450HP大法师：丢卷轴→地面可见/背包空→拾回→原版Keypad7使用效果均已观察；build/inventory-roundtrip-keypad，不代表完整对局 |
| 关键修复 | 原版目标控制器延后至更新时切换；0059将目标motion/down/up跨帧发送，等待40ms按下、120ms松开；原版拒绝时不发地面命令 |
| 本机验证 | 32/32 model/bridge/SDL故障注入精确KILLED，另3个UIKit故障注入KILLED；中英真实UIKit+生产bridge PASS；最终4项定向回归exit0见checkpoint-results.json；6项控件/偏好/跟随回归exit0见current-results.json |
| 完整App | 已编译、已链接、已本地签名；实际O2/无LTO；iPhoneOS平台2、94560生成函数和HLE；build/inventory-current-candidate/ReFrozenIOS.app；本轮未安装/未真机启动 |
| 产物身份 | SHA256 bfd6b4d5322b51219219c8085dbf72a418c913caa8490c0c9cac07b04e73411f；current-candidate-receipt.json记录源码/编译命令；strict codesign再次通过 |
| 固定版本 | x86recomp ad1b16b、SDL3.4.18不变；59补丁从固定基线回放，69个受影响文件逐一匹配，patch59-replay.json |
| 未验收 | 中立商店真实买卖/拒绝/距离、物理蓝牙与系统键盘、真机新增手势、普通/指定DotA AI完整对局；本轮不解除既有优化SEH全链路门禁 |
| 最新商店实验 | TurtleRock正常建造/采集后被电脑击败，未完成交易；旧BootyBay存档在交易前遭袭，不计为通过；日志保留，其他验证继续有效 |
| 入口 | INVENTORY_TOUCH.md；build/inventory-continuation、build/inventory-neutral-shop、build/inventory-racial-shop；下方历史保留 |

## 当前有效状态 — 2026-11-03 背包丢弃、输入与键鼠整合（仅本机测试）

| 范围 | 当前结果 |
|---|---|
| 设备边界 | 用户正在使用iPad；本轮不发现、不控制、不安装真机，只用Mac完整游戏及专用iOS模拟器 |
| 实现 | 背包轻点→地面丢弃、550ms按住拖出；原版右键命令/目标路径，身份与布局重验；默认输入框按钮；键盘或鼠标默认隐藏虚拟按键/头顶框，保留设置与直接触控，可显式恢复 |
| 本机验证 | 12项定向回归PASS；22个model/bridge/hardware及3个UIKit故障注入精确KILLED；中英实际UIKit+生产bridge PASS；原生SDL键鼠消息链PASS，不代表蓝牙真机 |
| 完整App | 已编译、已链接、已本地签名；O2/无LTO，iPhoneOS平台2、94560生成函数/HLE；build/inventory-local-candidate/ReFrozenIOS.app；本轮未安装、未真机启动 |
| 真实游戏 | 存活大法师六格背包/物品身份读取正确；新建BootyBay正常建祭坛/训练英雄/采金；丢弃和商店交易验收仍在执行，入队不等于成功 |
| 测试工具定位 | Mac BACKGROUND模式屏蔽外部SDL命令，先前入队未执行不是产品丢弃结果；独立test-only运行时仅允许native-command穿过该测试隔离，生产源码/库不变 |
| 仍未验证 | 当前版本真机手势/系统键盘/蓝牙；中立商店买卖、拒绝/距离案例；完整普通/DotA对局；既有优化SEH全链路问题未由本轮解除 |
| 证据入口 | INVENTORY_TOUCH.md、build/inventory-continuation、build/inventory-live-verified；候选源码哈希及编译参数candidate-receipt.json |

下方保留历史；最新用户限制覆盖旧设备接管步骤。

## 当前有效状态 — 2026-11-03 镜头跟随实现（真机待验）

| 范围 | 当前结果 |
|---|---|
| 功能 | 选中英雄/单位/编队绝对或缓冲跟随；可调强度；手动平移/摇杆解锁；缩放保持；中英设置及可编辑按钮 |
| 本机验证 | O2/LTO模型/bridge与四个真实生成函数PASS；后者下层callee为夹具；17/17故障注入精确KILLED；中英实际UIKit PASS |
| App | 已编译、已链接；iPhoneOS平台2、O2/无LTO、94560函数/HLE及follow符号；尚未部署本功能 |
| Air | 最新观察被锁屏阻挡，未实际执行；不宣称新功能已启动或可玩 |
| 下一项 | 装备丢弃/商店买卖/文字按钮/外接键鼠；camera证据和命令见CAMERA_FOLLOW.md |

下方保留历史。

## 当前有效状态 — 2026-11-03 镜头操作专项测试（真机待认证）

| 范围 | 最新结论与证据 |
|---|---|
| 本轮变更 | 仅测试/测试构建脚本/文档；没有修改游戏镜头逻辑，没有重装游戏或再次上传TestFlight |
| 单指、双指拖动 | 本机优化手势模型、生产SDL事件输出和真实SDL/HLE链路PASS；包含细微位移、拖动/缩放转换及松手释放，不等于本轮Air通过 |
| 摇杆 | 优化模型与生产处理器四向/斜向、旧键释放、松手及设置/编辑/隐藏取消PASS；8/8镜头故障注入KILLED，生产文件未变、scratch恢复 |
| 操作模式 | 新地图默认框选；取消清空选择并退出显式框选后，零选择时单指拖镜头；有选择时使用双指或摇杆 |
| Air本轮 | 固定M4 `<DEVICE_UDID>`；观察用例在启用自动化时60秒超时，未执行触控，未获得本轮游戏截图；认证请求待答复。不沿用旧版截图宣称当前通过 |
| 测试入口 | 新增live单指四向/摇杆四向及松手截图用例，已编译签名，未执行；公共XCTest无双指平移API，双指真机平移仍需另验 |
| 恢复 | 无后台测试/构建运行；认证后先只观察当前屏幕，再在未暂停地图验证。命令、原始日志及限制见 `CAMERA_CONTROL_TESTS.md` |

下方保留发布与开发历史。

## 当前有效状态 — 2026-11-03 TestFlight build 4 发布整合

| 范围 | 当前有效证据与结论 |
|---|---|
| 源码 | `port/ios-native`；`a0c6aa19ca7b830bd024f401b4643ceac5f22171`；在0619af2英雄拾取修复基础整合此前未提交改进；包哈希见TESTFLIGHT.md |
| 本轮功能 | 可见网格顶端锚定头顶菜单；技能长按右键；资源集结点；接受采集/建造命令后取消农民选中；NukeHour旧默认名迁移；性能显示层级和0–100%整机CPU占比；设置键默认移至维修费下方；地图文件/ZIP导入；原版离线秘籍面板 |
| 本机回归 | 13项功能测试+5项导入测试PASS；农民11、秘籍12、拾取5、头顶菜单24、触控25、设置16、姓名/集结点7项故障注入均KILLED；UIKit20/24故障注入亦KILLED。日志`build/testflight-004-checks/`及对应TSV/identity |
| UIKit | 中英production bridge触控布局与合成导入/地图导入界面PASS；模拟器A1D7923D，仅测试UI和受控夹具，不等于真机完整游戏 |
| 完整App | 最新源码增量构建exit0（缓存已是最新）；已编译、已链接；实际iPhoneOS平台2，-O2/无LTO；94,560生成函数、HLE和新增包装器/秘籍/右键符号保留；`link-report.json`、`build-receipt.json` |
| 完整结构校验 | 11模块HARD PASS；0 reachable未实现、744 sites位于10个documented-unreachable函数；`validate.log`，仍使用config/unreachable.tsv；未扩大忽略范围 |
| 真机已验证范围 | 前轮Air M4已安装启动，英雄近/远距离地面物品拾取PASS；本轮发布整合未新增真机完整对局验收 |
| 尚未验收 | 优化SEH完整语义、技能自动施放、跨机LAN正常对局、普通地图和指定DotA AI完整对局不能宣称通过 |
| 发布状态 | Nuke War 0.1.0（4）已发行签名，2026-11-03 00:53 Transporter显示已交付，随后“App已完成处理”；`build/testflight-004/transporter-processed.png`；build4测试/审核状态未确认 |

下方历史保留，旧失败由对应更新证据覆盖。

## 当前有效状态 — 英雄拾取修复，Air 更新已完成

| 范围 | 当前证据与结论 |
|---|---|
| 分支 | `port/ios-native`；保留既有未提交功能，仅隔离提交拾取修复 |
| 英雄拾取 | 已补 CItem 分类，并将己方英雄纳入原版右键 picker；最终拾取仍由原游戏判断 |
| 本机验证 | O2 model、O2/LTO production wrapper、ASan/UBSan PASS；隔离暂存源码 5/5 mutation KILLED，`build/item-pickup/current-staged-mutation.log` |
| 完整 App | 已编译、已链接、已签名；iPhoneOS 平台2、94,560函数/HLE保留；产物 `build/item-pickup/ReFrozenIOS.app` |
| Air M4 | 新版已安装、已启动；独立启动PID7472，无调试器；真实菜单和英雄存档可见，`trace-launch.json` / `fast-real-drop.xcresult` |
| 用户对局 | 正常保存并备份到 Mac：`PickupBackup-20261103.w3z`，1,703,972 bytes；未改写对局状态 |
| 当前验证 | 真机近处及走回拾取 PASS：选中英雄，单击地面卷轴后走到物品处并恢复背包第一格；`real-pickup.xcresult` / `walk-pickup.xcresult`；不是完整对局验收 |
| 前序长按 | 本机手势/production bridge/helper及UIKit测试通过；真机自动施放未验证，尚未独立提交 |
| 系统条件 | 本轮签名、安装与XCTest已实际成功，旧锁屏/钥匙串阻塞不再代表当前状态 |

专项原始证据、命令与限制见 `ITEM_PICKUP.md`。下方历史保留。

## 当前有效状态 — 2026-11-02 本机整合完成，Air头顶菜单仍待更新验证

| 范围 | 当前有效结论与证据 |
|---|---|
| 用户反馈 | 当前Air头顶菜单仍未显示；问题保持OPEN，不能以本机测试解除真机验收 |
| 头顶菜单修复 | HEAD包含3d738a6/12cb2d0/f95cf7c/592389a；独立候选`build/popup-air-suspension-fix/ReFrozenIOS.app`未签名、未安装；SHA256 a9c641a714dba33958e74ae536ad5df259beb6fb1fc4ada94c23e874a2154e17保持不变 |
| 部署阻塞 | 本轮CUA再次确认Mac锁屏；既有签名私钥访问拒绝尚未解除，不重复签名失败。恢复：解锁Mac并允许系统签名私钥提示，执行独立目录`sign-and-install.sh` |
| LAN运行时 | 0051–0057实现真实IPv4传输、内核句柄/IOCP、AcceptEx及四项复核修正；55/55故障注入按预期KILLED，159.73秒/峰值22线程；`build/lan-investigation/progress-full-mutation.log`及冻结TSV/identity；生产未改、scratch恢复 |
| 完整构建 | Mac 1.76秒/峰值23、iPhoneOS 2.84秒/峰值23，exit0；实际O2/无LTO，iPhoneOS26.5、平台2、94,560生成函数及HLE/popup符号保留；`progress-{mac,ios}-build.log`、`progress-ios-link.json`、`progress-ios-runtime-receipt.json` |
| 产物状态 | 最新整合`build/ios-game/ReFrozenIOS.app`已编译/已链接，未签名/未安装/本次未启动；保留独立popup候选与既有签名回退包。含其他未提交实验，不是干净发布包 |
| LAN验收 | 最新0057完整Mac程序实际进入Booty Bay建房界面，UDP6112/TCP6112监听；42秒观察至主动清理，峰值35线程，未见fatal。`build/lan-investigation/progress-mac-host/result.json`及`shots/room-host-later.png`；同Mac双实例UDP绑定仍失败，Mac↔Air发现、加入、同步地图及正常对局均未验证 |
| 暂存范围复验 | LAN独立暂存源码的三项Winsock测试、设置测试、实际iPhoneOS O2语法编译均PASS；中英UIKit实际布局PASS，1366×1024、各峰值10线程，专用模拟器已关闭。`scoped-precommit.log`、`scoped-ui-{zh,en}.log`；不包含其余在研功能 |
| 下一项 | 先更新Air同Bundle并验证农民/大厅12格菜单可见、可点击和原版建造/生产；再进行Mac↔Air真实LAN对接。设备仅Air M4 `<DEVICE_UDID>` |

下方保留历史；相同范围以上表与对应原始证据为准。基础探针、GPU帧和模拟器UI不代替真机UIKit及游戏命令验收。

## 当前有效状态 — 2026-11-02 头顶菜单覆盖层暂停恢复（新版未安装）

| 范围 | 最新结果与证据 |
|---|---|
| 新确认缺陷 | `releaseInputs` 和 `setEnabled(false)` 永久清除选中对象锚点；设置、编辑、收起和前后台后不能自动恢复。现在仅暂停显示并作废旧图像/点击，恢复时重新验证选择身份 |
| 本次续作复核 | HEAD `592389a`；生产 bridge / 原版 HUD 点击 helper 的 O2+ASan/UBSan 回归再次 PASS（4.36秒、峰值3线程），`build/popup-air-runtime/current-runtime-recheck.log`。保留候选直接审计 PASS、仍未签名：`build/popup-air-suspension-fix/current-audit.log`；没有重建或安装 |
| 真机现状 | 本轮再次官方LLDB读取旧进程7342：选中1、地图可见、设置/编辑/收起均关闭、App active=0（前台）、commandPopup=null；确认用户反馈。`current-popup-state.log`。后续root controller表达式超时（50秒，峰值37线程），已显式devicectl resume；未把这次诊断记为新版验收 |
| 本机回归 | 生产bridge O2+ASan/UBSan红→绿；新增真实UIKit→生产bridge集成红→绿，中英PASS。实际设置/编辑/收起处理器、待处理点击取消、选择改变和镜头dismiss均覆盖；`suspension-{red,green}.log`、`ui-suspension-{red,green,en}.log` |
| 故障注入 | C++ model/bridge/helper 22/22 KILLED；UIKit IOS-POPUP20和IOS-POPUP24均KILLED；scratch恢复、生产源码未变。`suspension-mutation.log`、`ui-suspension-mutation.log`；首次直接接入production bridge，修复原夹具掩盖状态清理的问题 |
| 完整 iOS App | 已编译、已链接，实际O2/无LTO；94,560游戏函数及HLE注册器通过检查。`suspension-ios-build.log`（3.53秒、峰值23线程）、`suspension-link-report.json` |
| 可恢复产物 | `build/popup-air-suspension-fix/ReFrozenIOS.app`，checkpoint含SHA256；尚未签名、安装或真机验收。其他在研修改保留；本地整合App不是干净发布包 |
| 验收防误报 | 更新真机测试：要求12格按钮全部在屏内、可点击；每次断言保留系统截图，失败附控件树。iPhoneOS typecheck及unsigned build-for-testing通过；`acceptance-visible-grid-serial-noindex.log`。尚未在Air执行，不记为功能通过 |
| 外部条件/下一步 | Mac仍锁屏，前次签名私钥访问被拒；解锁/允许私钥访问的请求仍待完成，不重复相同失败。随后执行独立目录的`sign-and-install.sh`，仅更新Air M4同Bundle，并取得真实UIKit画面及农民建造/大厅生产证据 |

Air M4唯一目标 `<DEVICE_UDID>`；不把模拟器夹具、链接成功或旧版日志记为实机可用。下方历史保留。

## 当前有效状态 — 2026-11-02 头顶菜单状态恢复修复（尚未更新真机）

| 范围 | 最新结果与证据 |
|---|---|
| 本轮修复 | 短暂的目标模式、暂停或指令网格重建曾永久丢失已选对象锚点；现在隐藏旧图像、作废待处理点击，保留选择身份，正常状态恢复后重新捕获；改变选择仍丢弃旧锚点 |
| 本机回归 | 生产 bridge / 原版 HUD 点击 helper，实际 O2 + ASan/UBSan PASS；新增回归先失败后通过；21/21 model/bridge/helper mutation KILLED。日志 `build/popup-air-runtime/transient-{red,green,mutation,precommit}.log`；既有 UIKit 可见性 IOS-POPUP20 继续复用 |
| 完整游戏验证 | Mac 完整程序已重新链接并启动 BootyBay；同一选择 F10→Escape 后重新生成指令图像，`transient-mac.log` 的 id=1/2→3/4 与 `transient-mac-shots/popup-{paused,restored}.bmp`；外部26秒看门狗结束，峰值35线程。Mac GPU截图不含UIKit，不能替代Air可见性验收 |
| 完整 iOS App | `build/ios-game/ReFrozenIOS.app` 已重新编译、链接并通过平台/HLE/94,560函数检查；实际 O2、无LTO；`transient-ios-build.log`、`transient-precommit-link.json`。本轮尚未签名、安装或实机验证 |
| 当前外部条件 | Mac仍锁屏；前轮签名私钥访问被拒绝。已请求解锁并在系统提示时允许签名访问，不在相同条件下重试；Air M4仍为唯一目标 `<DEVICE_UDID>` |
| 下一步 | 解锁后保留签名回退包，复制当前完整App到独立目录，使用既有profile签名/验签，同Bundle更新Air；真实系统截图和原版建造/生产结果作为验收 |

下方保留历史记录。本节覆盖此前“临时模式恢复尚未修复”的状态，不把本机测试记为真机通过。

## 当前有效状态 — 2026-11-02 头顶菜单消失追查（真机视觉验收待完成）

| 范围 | 最新结果与证据 |
|---|---|
| 已确认缺陷 | 收起常驻按键的 `collapsed` 状态错误地关闭上下文指令栏；移除该门禁，保留菜单、编辑、设置、后台和外接键盘门禁 |
| 本机验证 | 实际生产UIKit覆盖层，中英文PASS；农民/大厅真实游戏截图夹具各12个按钮，窗口命中测试、槽位转发、取消按压、收起后操作均PASS；`build/popup-air-runtime/ui-targets-{zh,en}.log`。这是模拟器界面测试，不是完整游戏 |
| 独立提交范围复验 | 排除其他在研功能的暂存源码，中英UIKit PASS；iPhoneOS O2/无LTO对象编译PASS（保留1条既有UIKit弃用警告）；恢复错误guard后IOS-POPUP20 KILLED；`build/popup-air-runtime/scoped-{zh,en,iphoneos,mutation,runtime}.log` |
| 完整runtime局部验证 | O2+ASan/UBSan模型、生产bridge及原版HUD点击helper PASS；`build/popup-air-runtime/popup-final-recheck.log`。未改变生成代码、异常实现或SDL依赖 |
| Air最新运行证据 | 已安装修复版并启动BootyBay；直接选中人类农民后，真实游戏生成499×340指令图像，UIKit报告面板visible=1、frame=(479.66,91.94,200,152)，屋顶y=269.93，间隔约25.98pt；`build/popup-air-runtime/{install-corrected.json,launch-worker.json,last-launch.log}` |
| 验收边界 | 未取得含UIKit的真机系统截图，未完成头顶按钮真实触控/生产验收；GPU截图不包含UIKit，不可据此断言头顶菜单缺失或已通过。脚本20秒时F10暂停导致面板关闭，须在下次测试中避开 |
| 当前产物 | 已签名回退包 `build/popup-air-fixed/ReFrozenIOS.app` strict签名再次PASS；最新带独立诊断日志的 `build/popup-air-runtime/ReFrozenIOS.app` 已链接但签名失败，不可安装/交付为已签名包 |
| 外部阻塞 | Mac锁屏阻止Xcode设备画面查看；钥匙串拒绝签名（CSSMERR_CSP_OPERATION_AUTH_DENIED）；XCTest初始化超时启用UI自动化。已一次性请求解锁Mac/允许私钥访问；不反复运行相同失败 |
| 设备/代码 | 仅Air M4 `<DEVICE_UDID>`，Bundle `org.refrozen.local.kevin.game`，`port/ios-native`；未删除资源、存档或日志，其他在研修改保留 |

下方保留历史记录。本节的设备日志仅证明数据和UIKit布局链路执行，不替代肉眼可见、真实按键生效或完整对局的验收。续作步骤见 `TOUCH_LAYOUT_POPUP.md` 末节。

## 当前有效状态 — 2026-11-02 修复版已更新 Air M4，供用户试用

| 范围 | 最新结果与证据 |
|---|---|
| 代码 | `port/ios-native` / `29863d5925d220e1c6e01fb9c921b78cecb7bda0`；保留其他在研未提交修改，本地测试产物并非干净发布 |
| 完整 iOS App | 已编译、已链接、已签名、已安装；实际 `-O2 -g -DNDEBUG`、无 LTO，iPhoneOS平台2；94,560 guest 函数及 HLE 静态注册器保留 |
| 产物和证据 | `build/movable-air-install/ReFrozenIOS.app`；同目录 `build.log`、`link-report.json`、`sign.log`、`install.json`、`launch.json`、`checkpoint.json`（签名后二进制 SHA256、设备和源码记录） |
| 真机启动 | Air M4 `<DEVICE_UDID>`，同 Bundle `org.refrozen.local.kevin.game` 更新；devicectl 安装和前台启动均 success，未附加调试器；不删除游戏资源或存档 |
| 验收边界 | 本次未自动点击、未新增菜单截图、触控操作或完整对局证据；交给用户试用全部悬浮键拖动、居中可拖动备选盘和农民/建筑头顶指令栏 |
| 环境 | 用户腾出空间后启动盘约14.4GiB；串行完整增量构建6.43秒、峰值24线程、exit0；本轮构建/安装进程均已结束 |

本节覆盖下方“仅本机/尚未重链接/未安装”的历史状态；此前本机回归证据继续有效，真机操作效果仍以实际测试为准。

## 当前有效状态 — 2026-11-02 全部悬浮键布局与头顶指令修复（仅本机）

| 范围 | 最新结果与证据 |
|---|---|
| 全部浮动控件 | 41操作键及7辅助键（含设置、收起、分组、编辑完成/备选盘入口）均可拖动并保存；备选盘默认居中、标题栏拖动、关闭重开。中英UIKit模拟器PASS：`build/movable-simulator-final-{zh,en}.log` |
| 农民/建筑指令栏 | 已实现并修复全动画边界导致离屏隐藏；按原版当前动画边界投影模型顶部，约0.5cm净空；Mac真实BootyBay农民/城镇大厅采样PASS，模拟器生产面板渲染PASS：`build/popup-hall-final.log`、`build/popup-worker-final-capture.log` |
| 正确性 | O2 ASan/UBSan生产bridge/模型/原版点击helper PASS；19/19故障注入KILLED；`build/popup-final-{test,mutation}.log`。控件布局、Foundation偏好/持久化和安全区域回归PASS |
| 构建 | Mac完整程序已编译/链接/启动真实地图；本次三个变更源文件按实际iPhoneOS O2/无LTO参数编译PASS，平台2；完整最新iOS App尚未重新链接，现有App早于本修复 |
| 环境/设备 | 启动盘约8.5GiB，低于用户10GiB安全线，暂停新的重型链接/模拟器启动；本轮没有安装或操作iPad，专用模拟器已关闭 |
| 验收边界 | 模拟器运行实际UIKit覆盖层与本地真实游戏截图夹具，并非完整游戏；物理触控识别/真机实际间距/完整对局未新增验证；其他未提交实验保留 |

复现命令、图像、原始函数依据及恢复入口见[TOUCH_LAYOUT_POPUP.md](TOUCH_LAYOUT_POPUP.md)。下方保留历史记录，其中“头顶面板未实现”已由本节覆盖；不得将旧已签名App视为包含本次修复。

## 当前有效状态 — 2026-11-02 系统温控，取消应用额外限帧

| 范围 | 最新结果与证据 |
|---|---|
| 温控策略 | 所有 thermalState（含未知值）均返回0，关闭应用 presentation pacer；不再因 serious/critical 锁30/20，也不额外锁60。显示同步、系统温控和原版游戏计时保留 |
| 本机验证 | O2/LTO触控/布局回归红→绿；IOS-THERMAL1恢复30FPS故障注入KILLED；`build/system-thermal-{red,green,mutation}.log`及mutation.tsv |
| 完整App | O2/无LTO编译、链接、签名、安装Air通过；94,560生成函数保留。`build/ios-game/ReFrozenIOS.app`、`build/system-thermal-{build,link,sign,install}.log`及link-report.json |
| 真机运行 | 新版尚未启动验证。Air锁屏，Xcode报deviceprep -3；主动终止本次测试等待，`build/system-thermal-air.log`及xcresult。不声称温度状态2下实测帧率 |
| 继续工作 | 单位/建筑头顶原版指令面板仍在研究，未实现；不将本次温控修改视为该功能完成 |

复现：`python3 -I tests/test_ios_touch_controls.py`；`python3 -I tests/mutate.py --only IOS-THERMAL1 --timeout 30 --tsv build/system-thermal-mutation.tsv`；`python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 64 cmake --build build/ios-game --parallel 1`。
指定设备仍为Air M4 `<DEVICE_UDID>`；不使用mini/iPhone。下方保留历史记录，旧serious=30描述仅代表历史版本。

## 当前有效状态 — 2026-11-02 FPS来源与透明性能显示

| 范围 | 最新结果与证据 |
|---|---|
| 30FPS来源 | 当前温控策略serious=30；实际Present计数采样，非固定文本。Air同次运行约60→thermal2→约30；`build/worker-deselect-air/{hud,tree-right}-startup.log` |
| 性能界面 | 已移到左上、透明背景、轻微文字阴影；常驻选择手势提示中英文隐藏，编辑/编组/命令反馈保留 |
| 完整iOS App | 已编译、已链接、已签名、已安装、已启动地图；`build/ios-game/ReFrozenIOS.app`，`build/worker-deselect-air/hud-{build,sign,install}.log`及`hud-link-report.json` |
| Air功能验收 | `hud-final.xcresult`最终1测试0失败（11.38秒、峰值21线程）；此前地图/视觉测试各1测试0失败，截图59.8FPS、透明底、提示消失 |
| 本机回归 | O2/LTO telemetry及手势/布局PASS：`hud-stats-test.log`、`hud-controls-test.log` |
| 农民自动取消选中 | 工作树中的独立在研功能；采金已有证据，新树木命中日志accepted1，但完整伐木/建造验收尚未结束。不得把本次UI通过视为该功能完成 |
| 完整对局 | 本轮没有新增正常完整对局、存读档或DotA验收 |

设备仅Air M4 `<DEVICE_UDID>`（iPadOS26.6.2）。复现和历史测试夹具失败见
`RUNTIME_SETTINGS.md`末节；保留既有温控、地图、秘籍和农民功能未提交修改。

下方保留历史追加记录；本节覆盖本次性能界面及FPS原因。

## 当前有效状态 — 2026-11-02 触控备选盘与运行设置（Air 已验证）

| 项目 | 本轮有效结果 | 证据 |
|---|---|---|
| 完整 iOS App | 已编译、已链接、已签名、已安装、已启动，真实 Booty Bay 地图中完成设置验收 | `build/touch-settings-verified/ReFrozenIOS.app`、`link-report.json`、`row-test.xcresult`、`options-test.xcresult` |
| 齿轮 → 操作与显示 | FPS / CPU / RAM、隐藏全部虚拟按键、物理鼠标反转 Y；整行可点击，中英双语，自动保存 | `row-test.log`、`options-test.log`、`final-startup.log` |
| 隐藏与恢复 | 按钮、摇杆、分组页签、状态全部隐藏；保留齿轮和触摸手势；可恢复操作 | 两项 XCTest PASS，恢复后选择与摇杆均可点击 |
| 重启读取 | 三项开关打开后终止进程、重启仍为打开；随后关闭均生效 | `options-test.log`：1 test / 0 failure / 61.704 秒 |
| 触控编辑 | 长按编辑、备选盘增减、拖动保存、重启读取；摇杆移动不误进编辑 | `row-test.log`：1 test / 0 failure / 67 秒 |
| 外接鼠标反转 | 本机真实 SDL 3.4.18 → 生产 HLE handler / DirectInput 链通过；真鼠标硬件手感未验证 | `chain.log`、`chain-host.log`；绝对触控和原生镜头 delta 不反转 |
| 正确性门禁 | 优化本机回归 PASS；14/14 故障注入 KILLED；正常树未变且 scratch 恢复 | `mutation-all.log`、`build/runtime-settings-mutation/{results.tsv,identity.json}` |
| 构建配置 | 实际 `-O2 -g -DNDEBUG`、无 LTO；链接保留 94,560 guest 函数及静态 HLE 注册器 | `build/ios-game/compile_commands.json`、`final-build.log`；1 job、峰值 23 线程 |

- 指定设备 Air M4 `<DEVICE_UDID>`；本轮没有操作 mini / iPhone。性能读数来自游戏完成 Present 的计数、进程 user+system CPU 秒和 Mach phys_footprint；CPU 单核满载为100%，可超过100%；RAM 用 MiB。瞬时截图 30.0 FPS / 50% CPU / 518 MiB 仅为显示功能样本，不是性能基准。
- 两次真机测试使用同一签名 App。最终仅注释修改后重建，33个文件节哈希全部与测试产物一致：`final-section-comparison.json`。最终签名和链接检查再次通过。安装路径及复现见 `RUNTIME_SETTINGS.md`。
- 当前产物包含此前未提交的温控和地图导入实验；30 FPS 上限来自既有温控配置。此次本地提交只包含触控控制台和运行设置，其他修改保留。本轮没有新增完整对局、存读档或 DotA 验收，不能将地图设置测试视为完整对局通过。
- 两项真机测试结束后三项开关均已关闭、触控按键恢复。无本轮后台构建/测试；原始失败日志保留。外接鼠标硬件及新地图导入分别保留待验证状态。

下方保留历史追加记录；冲突时以本节对应证据为准。

## 当前有效状态 — 2026-11-02 开局首次框选

- 原因：singlePanAt 在 guest selected=0 时返回YES，开局单指拖动被路由为中键镜头移动；首次点选使selected>0才恢复左键框选。这是手势规则冲突，不是农民不可选。
- 地图HUD从隐藏到显示时设置forceBoxSelection=inMap，每张新地图默认选择模式；第一次拖动可直接走左键框选。首次选中单位后退出强制模式；主动取消选择仍恢复原先无选择时单指移镜头的约定。双指移镜头、捏合与显式选择按钮保持。
- 本机实际O2/LTO手势模型回归PASS：build/initial-box-controls-test.log；完整O2 iPhoneOS编译链接PASS：build/initial-box-build.log，峰值23线程，2.77秒。匹配链接检查build/initial-box-air/link-report.json。
- 已签名安装Air M4 <DEVICE_UDID>：build/initial-box-air/ReFrozenIOS.app、install.log。本次未自动启动或执行新地图首次框选真机验收，不将安装视为操作通过。沿用既有未提交thermal工作，非干净发布，原用户修改保留。

## 当前有效状态 — 2026-11-02 档案默认值与点击键盘（Air 已验证）

- 修复两个实际问题：战役 NewProfileEditBox 不读取 userlocal，改在原版 6F594CB0 初始化后对空字段用 6F615B50 预填 `Nuke Hour`；原生编辑结束时 guest 焦点未释放，改由 guest 所属线程调用原版 6F5FAF10 焦点退出，保证取消/确认后再次点击都能打开。
- 键盘入口观察原版 6F615940 焦点获得，保留原逻辑；6F6159B0 失焦取消过期会话。确认通过原版删除/插入函数回写；取消仅退出焦点、不修改文字。有限长度、原文快照、owner 线程与会话令牌校验保持。移除了未命中的 6F6162C0 诊断包装。UIKit 与 guest 用值传递，中文按 GuestAcp 转码，拒绝不可表示字符。
- **最终 App 已编译、已链接、已签名、已安装、已启动，当前问题真机回归 PASS**：Air M4 `<DEVICE_UDID>`，`build/player-name-final/ReFrozenIOS.app`。实际 O2、无 LTO；`build/player-name-final-build.log` exit0，峰值24线程；匹配产物/链接映射 `build/player-name-final/link-report.json`，iPhoneOS平台2、94,560生成函数、静态注册器保留。
- 真机完整回归 `build/player-name-final/profile.xcresult` / `test.log`：1 test、0 failure，47.925秒。实际正常触控验证默认值、软件键盘存在、输入后取消保持原名、再次打开、确定回写 `Nuke Verify`、再次打开读到新值、恢复 `Nuke Hour`。`startup.log` 原版替换分别11/9字节均 result=matched。截图 `attachments/2B58932F-C7B1-451C-9600-A0B99D05B6B1.png` 已导出并人工查看，显示真实游戏默认值及系统键盘。保留已有 Nuke Hour888 档案；未自动创建/删除持久档案。
- 本机 name/session/bridge/queue/encoding 回归全部PASS，日志在 `build/player-name-final/*-test.log`；bridge实际包装 O2+ASan/UBSan、queue O2+LTO+ASan/UBSan。11模块完整结构校验 `build/player-name-resign/validate.txt` HARD PASS，命令仍为 `build/player-name-validator-command.txt`；缓存已按最终 manifest 重新封存，`build/player-name-final/provenance.log`。
- 复现：`python3 -I scripts/ios/prepare_text_hooks.py game/generated/ios-126a-atomic`；`python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 64 cmake --build build/ios-game --parallel 2`；按既有个人 profile 用 sign_probe.py 签名。测试用 build_game_acceptance.sh 构建后，xcodebuild test-without-building 指定 `ReFrozenGameAcceptance/PlayerNameAcceptanceTests/testProfileFieldShowsKeyboard`、Air UDID、关闭并行，外部180秒超时，命令见 `build/player-name-final/test.log`。DVT独立运行器曾因后台/空闲等待超时；未作为通过证据。
- 产物复用了既有 thermal 等未提交工作，不是干净发布；本次仅提交档案/键盘功能。源码与产物哈希 `build/player-name-final/source-receipt.json`。本次不扩大为完整对局、存读档、所有文字框或iPhone验收。
- 当前无后台构建/测试；Air 保持档案管理页，软件编辑框已关闭。下一项可由用户直接在“新的档案”输入框点击改名并正常创建，已有档案保留。

下方历史失败/未验证条目保留，已由上面的最终证据覆盖本次档案键盘问题。

## 当前有效状态 — 2026-11-02 档案默认值/键盘真机纠正（进行中）

- 用户反馈已复现。战役 NewProfileEditBox 独立于 registry/userlocal；仅设置 registry 无法覆盖该页面。
- 包装原版 6F594CB0 对话初始化，在空 NewProfileEditBox 用原版 6F615B50 预填 Nuke Hour；Air 截图 build/player-name-profile/current.png 已显示默认值。
- 真机观察：编辑框原版 +0xAC 焦点操作 6F615940 收到 native token，+0x54 事件函数未收到首次点击。因此将原生键盘入口接至焦点操作。build/player-name-focus-fix/profile.summary.json PASS（原生编辑框存在且键盘存在）。
- 扩展的取消/再次点击/提交回写测试仍在排查；build/player-name-verified/profile.summary.json FAIL（取消后再次点击），不得将首次弹出通过作为完整功能通过。后一次 trace 测试因 XCTest 首次点击等待 quiescence 超时 INCOMPLETE，非游戏失败结论。
- 当前工作：核对弹窗关闭过渡与重复焦点、确认原版删除/插入回写；保留所有失败日志。尚未完成最终提交，Air 上为 build/player-name-reopen-trace/ReFrozenIOS.app 诊断版。
- 历史记录在下方保留；先前的完成描述不替代此处当前验收状态。

## 当前有效状态 — 2026-11-02 默认玩家名与游戏文字编辑

- 首次 registry 初始化：HKCU\Software\Blizzard Entertainment\Warcraft III\String/userlocal = Nuke Hour；已有 registry 保留。
- 原版 1.26a CEditBox 点击/失焦函数增加包装，真实触摸点击弹出 UIKit 编辑框并自动请求键盘；确认通过 guest 所属线程调用原版删除/插入逻辑，取消不改内容。限定字段类型、长度、线程和原文快照，拒绝失效提交。外接键盘沿用原版输入。
- 本机 Config、TextSession、真实桥包装的边界 shim（O2+ASan/UBSan）、触控队列与文字编码测试 PASS；shim 不代替完整 runtime 真机验收。11 模块结构校验 HARD PASS：build/player-name-validate.txt，命令 build/player-name-validator-command.txt。
- 完整 iOS App O2/无 LTO 编译链接 PASS：build/player-name-app-build5.log；最终链接检查 build/player-name-link-report-final.json，94,560 guest 函数。产物 build/player-name-air-final/ReFrozenIOS.app 已签名、安装并启动于 Air M4 <DEVICE_UDID>（install.json/launch.json）。尚无键盘弹出/改名成功的真机断言，不声称完成设备验收。观察测试通过但截图 payload_unavailable，不作画面证据。
- 复现：python3 -I scripts/ios/prepare_text_hooks.py --help（现有缓存适配）；cmake --build build/ios-game -j2（使用 scripts/ios/run_bounded.py 的 1800 秒超时）；python3 -I tests/test_ios_{player_name,text_session,text_bridge,touch_game_queue,touch_text}.py（逐项运行）。新生成代码使用 config/game.manifest 的 replace。缓存为 game/generated/ios-126a-atomic，保留生成文件本地忽略。
- 下一步真机：开始游戏，点击玩家名栏，检查自动键盘、取消保持、确认替换、重启保留。不要清除现有用户数据来测试首次默认名。此前热管理及其他未提交修改保留，未包含在本功能提交。

## 当前有效状态 — 2026-11-01 ZIP 只提取运行所需文件

- 生产 ZIP 导入提前过滤：仅必需 PE/DLL/MPQ 和 Maps 地图；核心路径规范大小写。忽略编辑器、安装器、Movies、版本转换器及 macOS 元数据，不再为这些文件解压或计算输出容量。最终事务/哈希校验仍保留。
- 原始 war1.26a.zip 本机生产解压通过：340 文件，1,255,810,492 字节，比全量减少303,567,452字节。缺 msvcr80.dll及3个PE哈希差异仍不兼容；RunProcess/MapModule/PeImage::Load 实际依赖它们的数据和元信息，不能跳过。原 ZIP未修改。
- 新增过滤回归红→绿；旧 ZIP、安全校验7项、准备8项回归PASS。build/zip-filter-{red,final,regression-final,validation,prepare}.log。完整iOS编译链接PASS，94,560函数保留；build/zip-filter-app-build.log、zip-filter-link-report.json。
- build/zip-filter-air/ReFrozenIOS.app已签名并安装Air M4（<DEVICE_UDID>），install.json记录；本轮真实设备导入/游戏仍未验证。已有用户未提交修改保持原样，构建沿用现有缓存。

## 当前有效状态 — 2026-10-31 Xcode 正式版核验与构建 3

- Apple 官方正式 Xcode26.6 下载包与已安装版本均为17F113；clang、ld、SDK配置等五项哈希一致，无需升级工具链。证据 `build/xcode-release-provenance.json`。
- 已修复分发打包遗漏 DTXcode/DTXcodeBuild/DTPlatformBuild；值从真实选中工具链读取，并检查 Mach-O 的 iOS 平台/SDK一致。原 beta 提示尚未取回，因果判断须由 Apple 新构建状态确认。
- 0.1.0 (3) 已重新打包、签名严格验证通过；`build/testflight-003/Nuke-War-0.1.0-3.ipa`，Transporter 13:36已交付；13:50刷新 ASC 仍为正在处理，尚不能声称原 beta 提示已解除。未重新编译游戏，未声称真机分发版测试通过。
- 旧构建2当前已失效；此前缺出口合规记录仅为历史，当前元数据显示非豁免加密为“否”。详见 TESTFLIGHT.md 最新追加。

## 当前有效状态 — 2026-10-31 Nuke War TestFlight

- 独立 ASC 项目 Nuke War：6829201912，Bundle ID `com.nukehour.nukewar`；原侧载版及数据保持不变。
- 0.1.0 (2) 已分发签名、上传并交付；Transporter 05:13交付，随后显示“APP 已完成处理”。ASC已确认上传“完成”，构建UUID `3b87322e-c290-41a8-8292-5ccc332089f6`；当前“缺少出口合规证明”，未分配测试员，尚不可安装测试。
- 最终 IPA：`build/testflight-002/Nuke-War-0.1.0-2.ipa`；严格签名及元数据核验通过。首次90502缺arm64、构建1后处理90683缺权限说明已修复并递增构建号；旧包不可再使用。
- 复用已有 O2/无LTO 完整 App，含既有未提交实验；本轮未重新编译游戏或测试分发版。游戏验收门禁保持；详见 `reference/ios/TESTFLIGHT.md`。

## 当前有效状态 — 2026-10-31 触控取消与主标题

- 启动页只显示放大的 Nuke War 主标题（iPad 68pt / iPhone 46pt，可自动缩放），移除冰封王座副标题；中文和英文 UIKit 页面验证通过：build/nuke-war-title-{zh,en}.log。
- 双指短轻点（300ms 内、移动/跨度容差8pt）仅清除选择；双指拖动/捏合、三指及中断不触发。虚拟取消先走原版 Esc 取消施工/命令，再清除普通选择。取消事件通过 SDL → 窗口所属线程消息队列处理，UIKit 不调用 guest。
- 固定 TFT 1.26a 注册证据：game.dll 6F3D65FB 的 ClearSelection 注册指向6F3BBAA0；生成函数保留原版选择与UI更新逻辑。原版施工取消效果仍须实机验证。
- 本机测试：tests/test_ios_touch_controls.py（O2+LTO）、test_ios_touch_cancel.py（生产回调、上下文恢复及异常）、test_ios_native_touch_event.py（固定SDL事件）、test_ios_touch_game_queue.py（原生成队列）通过。build/touch-cancel-{sdl-tests,queue-tests}.log。
- 完整 iOS App 已链接：build/nuke-war-title-cancel-build.log；最新产物位置见 build/nuke-war-title-cancel。此前中间版 build/touch-cancel-air 已安装；准备验证时 Air 切到微信，立即释放设备，没有继续触控。最新主标题/双指仅取消选择版本不声称已经部署或真机通过。
- 保留未提交 thermal / acceptance 实验，禁止将本机测试等同完整游戏验收。

## 关于页精简 — 2026-10-31

关于页中英文仅介绍 Nuke Hour、Nuke War 特色、官网及非官方声明；移除上游项目介绍与按钮，许可证页保持完整。UIKit 回归证据：build/nuke-war-about-focused-{zh,en}.log。此轮文案尚未重新安装到 Air；下方已安装记录对应此前版本。

## 当前有效状态 — 2026-10-31 Nuke War 品牌与 Air 启动器

- 品牌：团队 Nuke Hour、项目/设备显示名 Nuke War、官网 https://nukehour.com；中英文关于页已重写，移除可见 AI 素材说明，保留上游致谢和许可证。Bundle ID 不变，保留沙盒数据。
- 本机验证：中英文 UIKit 导入/页面/旧存档保留检查通过，`build/nuke-war-about-{zh,en}.log`；品牌契约先失败再通过（`nuke-war-about-red.log`）。
- 已编译、已链接、已签名、已安装、已启动：`build/nuke-war-brand/ReFrozenIOS.app`；`nuke-war-brand-{build,sign,install,launch}.log`。完整链接审计通过，94,560 生成函数保留；`nuke-war-brand-link-report.json`。
- Air M4 <DEVICE_UDID>：已从真机辅助功能树核对品牌、网址及首页开始按钮；`build/nuke-war-brand-current.json`、`nuke-war-about-air.png`。
- 修复 iOS26 启动器孤立窗口黑屏：SDL_main 时场景为 foreground-inactive，需绑定该 UIWindowScene；实机日志对照 `launcher-air-{scene,scene-fix}-startup.log`，原 key=0，修复 key=1。
- 本轮完整真实资源重新导入尚未完成；Files 文件夹选择器已实际打开。已就绪的原有游戏数据保留，启动转换测试继续单独记录，不代表完整对局通过。
- 产物包含已有未提交 thermal 等实验，非干净发布；历史记录保留，未验收项目不变。

## 当前有效状态 — 2026-10-31 五页启动器

| 项目 | 当前有效结果 |
|---|---|
| 页面 | 首页仅主按钮：未导入显示导入资源，已就绪显示开始游戏；资源管理集中既有功能；帮助含六段完整指南；关于含官网访问；许可证含12组组件及完整离线原文。中英双语 |
| 验证 | iPad/iPhone zh/en 生产UIKit合成数据测试PASS；3项许可证哈希/配置测试PASS；8/8 mutation KILLED，含阅读返回保留位置与既有导入恢复。build/launcher-pages-{pad,phone}-{zh,en}、launcher-pages-mutations.log |
| 完整App | 已编译、已链接、已签名：build/launcher-pages-air/ReFrozenIOS.app；个人IPA：build/launcher-pages-air/ReFrozenLauncher-personal.ipa。未安装、未真机启动 |
| 构建 | SDK26.5 arm64 min16 实际O2无LTO，固定依赖及生成代码复用；单并发有界构建exit0、峰值24线程。build/launcher-pages-build.log |
| 链接/资源 | iOS平台2、仅系统动态依赖、94,560生成函数及注册器保留；全部离线许可证与源文件一致。launcher-pages-link-report.json、launcher-pages-sign.log |
| 产物来源 | 含既有未提交且暂停的thermal实验，非仅当前提交的干净发布；build/launcher-pages-worktree-receipt.json记录源文件和产物哈希 |
| 未验证 | 新启动器真机导入/官网跳转/真实菜单转换未验证；普通完整对局、DotA、全游戏优化SEH仍未验收，历史结果保留 |
| 设备/恢复 | 遵守Air冷却暂停，未操作任何真机；项目模拟器已关闭。后续真机验证使用上述个人签名App；原游戏数据不随Git发布 |

下方为保留的历史记录，本节覆盖旧启动器状态。

## 当前有效状态 — 2026-10-31 原生启动器本机验证

| 项目 | 当前结果 / 证据 |
|---|---|
| 范围 | 参考 Nuke Hour 的导入库/网页传输；新增冰封城堡启动界面、原创冰晶盾图标，中英双语，iPad 2×2 / iPhone 横排布局 |
| 导入 | 文件夹、ZIP、电脑网页上传、Files/Finder + Inbox 检测；所有入口使用固定输入哈希及既有事务激活，失败保留原数据/存档；普通启动始终显示启动器 |
| 本机验证 | ZIP/HTTP 测试 PASS；5/5 新 mutation KILLED；4/4 UIKit mutation KILLED；既有 transaction 11 项、validation 7 项、recovery PASS。中英 iPad/iPhone UIKit 测试通过，实际生产导入代码使用合成 ZIP，不是游戏模拟 |
| 完整 App | **已编译、已链接、已签名；本轮未安装、未真机启动**。build/launcher-air/ReFrozenIOS.app；build/launcher-build-signed-source.log、launcher-sign.log、launcher-link-report.json |
| 运行条件 | SDK26.5 / arm64 iPhoneOS / minimum16 / 实际 -O2 / 无LTO，固定依赖与 94,560 个生成函数保留。已有未提交 thermal 诊断保持原样，产物包含它，详见 launcher-worktree-receipt.json |
| 证据 | build/launcher-pad-zh-final、launcher-ui-en-final、launcher-phone-{zh,en}-final 的 result.json、launcher-initial.png、launcher-ready.png；使用说明 reference/ios/LAUNCHER.md |
| 未验证 | 本启动器的真机 Wi-Fi/文件提供者授权、导入后真实菜单跳转；普通完整对局、指定 DotA、全游戏优化 SEH 仍未验收。此前菜单/地图结果不替代新启动器验收 |
| 设备 | 用户让 Air 冷却，本轮未连接控制或启动游戏；未操作 mini/iPhone 真机。无后台游戏测试 |

保留其他未提交的用户修改和暂停中的 thermal 实验。本节覆盖下面历史状态，历史不删除。

## 当前有效状态 — 2026-10-30 农民协助建造真机通过

- Air M4，UDID <DEVICE_UDID>；完整 O2/无LTO App 已编译、链接、签名、安装并启动：build/air-worker-assist/ReFrozenIOS.app。构建/签名/安装见 build/worker-assist-app-build2.log、worker-assist-sign.log、worker-assist-install.{json,log}。
- 本轮真实 BootyBay：选农民放置祭坛，资源500/150→320/100；再选另一空闲农民单击未完工祭坛。截图 build/assist-placed.png→assist-worker-joining.png 显示第二农民移到祭坛旁挥锤、空闲数4→3、施工进度增加。正常原版命令，无进度或胜负修改。动作回执 assist-{idle-select,building-order}.json；启动日志 worker-assist-startup.log。
- 根因：同阵营目标过滤误排除建筑。仅有效本地农民选择+己方结构目标走原版右键，英雄/普通己方单位/物理鼠标/技能目标保留现有语义。O2/LTO+ASan/UBSan测试通过；15/15定点mutation KILLED（worker-assist-mutations.tsv）。本轮再次运行 test_ios_touch_context.py 与 test_ios_touch_controls.py PASS，git diff --check PASS。
- 前台保持唤醒策略已安装，日志 idle-disabled=1 active=1 brightness=0.700；物理屏幕3秒变暗的原始原因仍未证实，不能以截图宣称背光验收通过。
- 上轮快速输入序列只有ACK、未实际建造，保持未通过；本轮使用逐步delta及实际截图确认。首次窗口查询超时not_sent，重新读取后单次操作成功，没有将超时算作通过。
- 已有worker-ground真实移动和bs30ab冷读地图/经济继续证据可复用。英雄实际移动、镜头手势、正常完整对局、DotA与全游戏优化SEH仍未完成。历史失败记录保留，以下旧状态由本节覆盖。
- 用户三项修改保持原样；无后台构建或DVT运行。后续继续英雄/镜头及正常对局验收。

## 当前有效状态 — 英雄单击空地移动修复

- 定位：TouchGameTarget仅接受非零对象拾取，排除了原版picker结果2（地形）；因此英雄选择后的空地单击仍走左键。补充仅真实native tap、正常选择模式、完整验证的本地自有选择、明确地形result2的原版右键路由；不伪造移动完成、不改变原版命令资格检查。
- O2/LTO+ASan/UBSan红绿复现与11项定点mutation全部KILLED，见build/hero-ground-{red,green,mutations-verified}.log、hero-ground-mutations.tsv；原observer回归PASS。完整App O2/无LTO编译链接成功，build/hero-ground-app-build.log；签名与安装成功，build/hero-ground-sign.log、hero-ground-install.{json,log}；产物build/air-hero-ground/ReFrozenIOS.app。
- 用户已确认UI Automation认证，daemon一次恢复后drivable=true，真实菜单点击成功。DVT测试虽越过认证，仍因目标查询/屏幕会话超时INCOMPLETE，build/air-auth-confirmed-camera.summary.json，不计PASS；切换已恢复daemon继续，未循环相同DVT测试。
- 新版从正常菜单选择bs30ab执行冷读，已看到BootyBay加载画面；尚待实际地图和后续操作证明。英雄移动真机尚未验收；本轮真实镜头/完整对局仍未通过。
- 用户三项原有未提交修改保持原样；当前无编译或DVT测试，Air由refrozen-air-test独占daemon操作。

## 当前有效状态 — 2026-10-30 清理旧探针后新版安装成功

此表取代下方历史安装阻塞结论；历史记录保留。

| 项目 | 当前结果与证据 |
|---|---|
| 分支/代码 | port/ios-native，生产修复8f497d1，文档检查点7165c1b；三项用户未提交修改保留 |
| 获准清理 | 用户明确授权删除无用项目App；四个旧Probe/Fault/Atomic/HLE Interlocked探针卸载exit0。build/air-cleanup-probes-receipt.json；完整游戏及acceptance runner保留，未删除其他App |
| 完整App | build/air-keyboard-touch/ReFrozenIOS.app：已编译、已链接、已签名、现已安装。build/air-after-probe-cleanup-install.{json,log}，exit0，3.88秒；未重建或更改固定依赖/生成代码 |
| 启动 | devicectl非调试器启动成功；build/air-after-cleanup-launch.{json,log}；实际截图air-after-cleanup-launch.png已审阅，真实中文主菜单可见，菜单无悬浮按钮 |
| 数据 | 更新安装保留沙盒；最新存档清单build/air-after-cleanup-saves.{json,log}；此清单仅证明存在，不证明冷读成功 |
| 当前测试 | 单项DVT camera测试build/air-after-cleanup-camera.summary.json判定INCOMPLETE：停在enabling automation mode后连接终止，无case结束或附件；外层退出0不代表通过。已请求设备端Touch ID认证，不重复同条件运行；当前无后台测试 |
| 验收限制 | 新版真实手势、冷读bs30ab、正常完整对局、指定DotA及全游戏优化SEH仍未通过；历史菜单/地图证据不替代这些验收 |

## 持续目标阻塞检查点

连续三轮同一真机验收阻塞仍在：新完整App安装被系统以Insufficient storage拒绝；UI Automation触控ID认证尚无完成确认。本轮只读复核AmountDataAvailable=97214464（build/air-keyboard-disk-audit3.log），其他disk_usage字段语义仍未对齐，不能据此推翻实际安装拒绝。没有再次安装或启动测试。

- 已保存代码8f497d1及签名产物build/air-keyboard-touch/ReFrozenIOS.app；用户三项未提交修改保持原样。无运行中的构建/测试，daemon保持human。
- 获准清理周期截图为0，未找到授权删除的RedAlert名称；不扩大删除范围。仅需用户腾出约1GB并完成Air上的UI Automation认证后恢复。
- 恢复从当前App安装开始，不重新生成游戏代码或重建依赖；单项DVT命令见scripts/ios/run_dvt_acceptance.py，使用新输出前缀。随后验证真实手势、bs30ab冷读和普通正常对局，再推进指定DotA。
- 本机键盘/触摸修复与证据工具已提交验证；既有跨16字节未对齐原子访问仍是独立未关闭的核心问题，未冒充解决、未重跑原超时。当前审查未找到新的有证据支持的局部修复候选。最终目标未完成，阻塞状态不免除任何验收。

## 当前有效状态 — 键盘/触摸共存修复，安装空间阻塞

| 项目 | 当前证据与限制 |
|---|---|
| 代码 | 接续ae8c65a；外接键盘仅隐藏虚拟按钮，保留手指手势；UIKit识别器限Direct触摸，鼠标/触控板继续走SDL；既有modal隔离不变 |
| 本机验证 | O2/LTO手势模型、实际初始化边界及SDL emission回归PASS；IOS-KT1/KT2均KILLED，build/keyboard-touch-{green,mutations}.log和keyboard-pointer-filter-green.log |
| 完整App | build/air-keyboard-touch/ReFrozenIOS.app已编译、链接、签名验证；实际iPhoneOS arm64/SDK26.5/min16，O2/无LTO，固定SDL3.4.18与已有生成代码；build/keyboard-touch-build-receipt.json记录二进制哈希和真实编译参数 |
| 安装 | 未安装成功。CoreDevice明确Insufficient storage，TotalDiskSpaceRequired=179139993；build/keyboard-touch-install.{log,json}。不能把旧已安装版当作新修复验收 |
| 可清理范围 | 新鲜只读截图清单中frame_*.bmp为0，其他103项保留；build/air-keyboard-periodic-cleanup-plan.json。未找到名为Red Alert/红色警戒的已安装App；未删除任何数据 |
| 外部条件 | 已一次列明腾出约1GB与完成此前UI Automation触控ID认证；不循环重装/重试认证，不操作其他App。当前无后台构建/测试，daemon保持human |
| 下一命令 | 空间条件改变后，复用现有已签名App执行本轮安装命令；认证完成后单项DVT测试，新证据前缀并检查附件与真实效果；继续bs30ab冷读、镜头、正常对局 |
| 未通过 | 新键盘/手指共存真机结果、真实双指镜头/缩放、30–60分钟普通正常对局、指定DotA完整对局和全游戏优化异常恢复 |

## 当前恢复入口 — DVT 图片证据留存

- 接续30a1b53；完整游戏生产代码和已安装App未变。仅为scripts/ios/run_dvt_acceptance.py增加完成activity时的内联PNG/JPEG附件导出及SHA256索引；不读取设备提供的路径，不绕过认证。不含载荷的延迟附件明确记录payload_unavailable，不能当作画面证据。
- 本机3项附件测试PASS，build/dvt-attachments-green.log；原6项严格结果判定回归PASS，build/dvt-result-attachment-regression.log。缺实现红测试build/dvt-attachments-red.log已保留。真机回调导出尚未执行，不能据此宣称手势或截图验收通过。
- 本轮只读DVT截图build/air-goal-resume-screen.png显示Air主屏；认证弹窗消失不等于认证完成。尚未收到此前触控ID认证请求的完成回复，因此没有重试相同超时测试，没有重装。daemon维持human，无后台构建/测试。
- 下一项：认证完成且其他runner停止后，使用下方已有单项DVT命令、新输出前缀，检查case/plan真实结束与附件实际画面，再继续冷读bs30ab及正常对局。若无内联图片，保留缺失记录并核查传输，不能伪造图片或用CLI零退出替代通过。
- 用户已有Hero测试、IPHONE_DEBUG和run_player_sequence修改保持未提交。完整对局、真双指手势、指定DotA与全游戏优化异常恢复仍未通过。

## 当前恢复入口 — 2026-10-30 DVT 判定与认证

- HEAD bad9d6b 后仅增加可复现的单项 DVT XCTest 启动脚本 scripts/ios/run_dvt_acceptance.py。固定Air/完整游戏/已安装runner，显式tests_to_run，不安装、不自动重试。必须使用pymobiledevice3环境并套现有run_bounded.py外部看门狗（命令见脚本help）。
- 判定器6项单元测试PASS，build/dvt-result-green.log；三份本轮真实失败事件日志在假设CLI退出0时仍全部判为INCOMPLETE，build/dvt-captured-failure-verdicts.json。脚本的真机启动封装尚未运行，不据此宣称传输恢复。
- 后续只读画面显示认证弹窗消失，但无法由此认定已认证；一次显式target复测仍在enabling automation mode超时，build/air-dvt-after-prompt-camera{,-events}.log。停止继续重试，等待已发出的触控ID认证请求。无后台测试/编译进程，daemon保持human。
- 认证完成后的可执行命令：python3 -I scripts/ios/run_bounded.py --seconds 150 --threads 32 $HOME/hermes-agent/.venv/bin/python scripts/ios/run_dvt_acceptance.py --output build/air-camera-authenticated-unique --timeout 120。先确保其他runner停止；输出名需全新；单项PASS仍需检查真实镜头截图。
- 触控真机、冷读、完整对局、DotA、优化SEH仍未完成。用户原有修改保留。

## 当前有效检查点 — 2026-10-30 Air 自动化认证与缩放链路

| 项目 | 最新有效结果 |
|---|---|
| 分支/完整App | port/ios-native；完整游戏仍为 f8e2dcf 的 build/air-backspace/ReFrozenIOS.app；本轮仅测试/文档修改，没有重新安装或改变游戏逻辑 |
| 真机恢复尝试 | 已安装runner、UseDestinationArtifacts绕过安装后进入测试但Mercury连接中断；DVT独立通道进入指定camera测试，终止旧游戏后超时，未执行镜头手势。build/air-dvt-camera-test{,-events}.log。CLI曾在异常后返回0，不能当PASS |
| 当前明确阻塞 | 显式target bundle的DVT尝试在enabling automation mode等待60秒超时；实际截图 build/air-dvt-target-state.png 显示“将触控ID用于XCTest / Enable UI Automation”认证。build/air-dvt-target-camera{,-events}.log；外部看门狗110秒终止本任务。已请求用户设备端认证，不需要密码、不绕过授权、不要求重启 |
| 新鲜本机缩放实证 | test_ios_touch_event_origin.py O2/LTO：正负wheel ticks、原点/窗口、销毁窗口拒绝事件；test_ios_touch_chain.py O2 + 固定SDL3.4.18：真实HLE转换到DirectInput及WM_MOUSEWHEEL，±120单位与非命令来源通过。build/air-pinch-emission-regression.log、air-pinch-hle-chain.log |
| 定点反证 | IOS-ZOOM1/2/3全部KILLED，分别为方向反转、向销毁窗口发事件、漏掉WHEEL_DELTA系数。build/air-zoom-mutations.{log,tsv}。Mac墙钟出现跳变，日志单项elapsed不用于性能结论 |
| 保护范围 | 用户Hero测试、IPHONE_DEBUG与player sequence修改保留。daemon维持human，无竞争运行器、无后台重试；仅Air UDID <DEVICE_UDID> |
| 仍未验证 | Air真实双指缩放/平移与全套触控流畅度、bs30ab冷读、30–60分钟正常对局、DotA AI、完整优化SEH门禁；本机链路PASS不替代这些验收 |
| 可恢复入口 | 用户认证后先只读确认Air状态，再单次重启指定camera测试；若运行器可用，先冷读bs30ab并截图核对，再做正常触控与经济/战斗操作。测试期间仅一个运行器 |

## 当前有效检查点 — 2026-10-30 Air 存档实证与运行器暂挂

| 项目 | 最新证据与限制 |
|---|---|
| 源码/完整游戏 | port/ios-native，f8e2dcf；完整 O2/无LTO App仍为 build/air-backspace/ReFrozenIOS.app。已编译、链接、签名、安装、独立启动和历史真实地图证据继续有效 |
| 保存结果 | Air实际存在 Save/Profile1/bs30ab.w3z，约1.5MB；只读备份 build/air-bs30ab-verified.w3z，SHA256 c443aca3625a87770d7b528efd65e61aad6bcb66cd00919b87921d367c38281f；build/air-current-saves.json。冷读此档尚未执行 |
| 新鲜本机回归 | test_ios_touch_controls.py、test_ios_touch_event_origin.py PASS；build/air-current-touch-model.log、air-current-touch-emission.log；git diff --check通过 |
| 镜头真机诊断 | TouchLiveCameraEvidenceTests新建并编译签名，先保留初始画面再校验地图，不重启游戏；build/air-live-camera-recovery-build.log。执行未到测试代码：运行器bootstrap lost pending connection，exit65，0通过；build/air-live-camera-recovery-20261030.{log,xcresult}与summary.json。不认定缩放通过/失败 |
| 自动化局部BLOCKED | daemon重连后反复无法建立8280服务；项目独立XCTest在停止daemon后仍启动失败。游戏PID2206仍在，build/air-current-processes.json；无对应新crash/Jetsam，air-runner-crash-list.json。doctor通过USB/DDI前检，但提示iOS26.6.2/SDK26.5差异只是候选，不是根因 |
| 最新定点尝试 | 明确arch=arm64仍未进入测试，错误变为安装IXRemoteErrorDomain code6/Connection interrupted，air-arm64-save-camera-20261030.log；独立devicectl安装测试runner在45秒超时，air-runner-direct-install.log。系统日志未发现本轮认证拒绝，不据此要求重复授权。Apple DVT可截图，air-bootstrap-dvt.png显示bs30ab已选中，游戏仍可呈现 |
| 恢复/依赖 | 不重复同条件安装；下一调查是设备安装服务/传输层。相机、冷读、完整对局依赖真触控；本机代码审查/回归不依赖它。设备仅指定Air，daemon已切human停止重试，保留所有用户修改 |
| 未通过 | 全套触控流畅度、真实双指镜头/缩放、30–60分钟正常对局、冷启动完整存读档、指定DotA AI及全游戏优化SEH仍未通过 |

## 当前有效检查点 — 2026-10-30 Air 退格修复

| 项目 | 最新证据与限制 |
|---|---|
| 分支/产物 | port/ios-native；完整 O2/无LTO App `build/air-backspace/ReFrozenIOS.app` 已编译、链接、签名、安装并独立启动；构建2.03秒/峰值23线程，未重生游戏代码 |
| 真机退格 | 指定 Air M4 原版保存输入框 `bs30abc`→`bs30ab`，恰好删除一字符，未改变文件列表；`build/air-bs-insert.png`、`air-bs-deleted.png` |
| 原因/修复 | 单独 WM_CHAR(8) 不触发原版编辑；改用实际 SDL BACKSPACE down/up，经现有游戏事件队列处理。原生弹窗触摸隔离继续保留 |
| 本机回归 | 本轮 touch event origin、touch text、touch controls PASS；文字定点变异6/6 KILLED，`build/air-resume-text-mutations.log`；生产方法由O2/LTO夹具实际编译 |
| 当前设备 | Air 空闲授权后重连，冷读air30touch、菜单暂停；自动化runner一次退出导致outcome_unknown，先截图确认未动作，再恢复，不认定游戏崩溃。`air-resume-paused.png`、`air-after-unknown.png` |
| 资源/续作 | 启动盘50GiB、内存空闲62%，旧7.7GiB限制已失效；无后台构建。继续取消输入回归，再验证镜头/正常游戏；保留用户Hero、player sequence与IPHONE_DEBUG修改 |
| 尚未通过 | 触控完整流畅度、30–60分钟正常对局、完整长局冷读与指定DotA AI、全游戏优化SEH；不以单项修复代替最终验收 |

## 当前有效检查点 — 2026-10-30 Air 原生弹窗隔离

- 用户已确认 Air 空闲；仅操作 UDID <DEVICE_UDID>。完整 O2/无LTO App build/air-modal/ReFrozenIOS.app 已编译、链接、签名、安装、脱离调试器启动；本轮从游戏菜单冷读 air30touch 后显示真实地图，采金继续10450→11620。build/air-modal-loaded.png、air-modal-save-screen.png。
- 原生输入实测 modal30abc 正确进入原版存档名；新版阻止 UIAlertController/键盘触摸进入游戏表面。退格操作未再改变下层列表，但仍未删除字符：build/air-modal-insert.png、air-modal-backspace.png；退格保持未通过，下一假设是游戏需要 VK_BACK 按下/抬起，不能仅发 WM_CHAR(8)。本轮未覆盖任何旧存档。
- 新鲜手势模型测试通过；定点 IOS-TC21 变体 KILLED（build/air-modal-mutation.log/tsv），此前完整App增量构建日志 build/air-modal-build.log。用户 Hero测试、player sequence、IPHONE_DEBUG修改继续保留。
- 当前游戏暂停于保存对话框；当前无后台编译。本机启动盘仅7.7GiB，低于用户10GiB重构建门槛，暂停新增重构建，继续设备测试/轻量检查；不删除用户数据。退格候选需待空间条件恢复后构建实测。镜头手势、完整正常对局及DotA验收仍未完成。

## 只读沙盒证据 — 2026-10-30 c634ceb后续

- 不占用前台、不安装/激活/输入；devicectl只读列出实际覆盖目录 Library/Application Support/refrozen/install：build/air-install-overlay-list.json/log。
- 现有存档 Save/Profile1/{air1,air9f,hle33a,r}.w3z 均约1.4MB；只确认存在，未据此声明新版冷读通过。Replay/LastReplay.w3g 已只读复制到 build/air-20261030-natural-result.w3g，SHA256 83363cc3aeb3495d008e437c759d116a204c38ab52156536f9c8d3853509e6b4。
- 回放头 duration=1325950ms（22:05.950），18块可用zlib.decompressobj解码且逐块长度一致，总文件77068bytes；build/air-natural-replay-header.json。单次zlib.decompress因游戏块未带流终止报truncated，流式解码后通过。不把解码或存在性当作正常播放/完整验收。
- 新鲜回归 test_ios_native_touch_message.py、test_ios_touch_mode.py、test_ios_touch_chain.py全部通过（实际消息来源、选择模式、SDL触控重复/拖动/物理鼠标路径）。设备状态ready、owner=null；前台使用安排仍待恢复，未取控制权。
- 存档路径依据：Entry.mm将XDG_DATA_HOME设为Library/Application Support；DataDir追加game.id=refrozen；kernel32_file.cpp OverlayRoot追加install，保存游戏安装相对路径时写入此覆盖层，原始Documents/Game保留。以后不要再仅搜索Documents/Game断定存档缺失。

## 当前检查点 — 2026-10-30 原生文字输入（本机验证）

- 分支 port/ios-native，接续636aaa5；新增0046文字事件补丁，不改固定基线、SDL3.4.18、生成代码或依赖前缀。
- 新版完整App已编译/链接/签名：build/air-native-text/ReFrozenIOS.app；build/air-native-text-final-build.log（2 jobs/1.79秒/23线程）、air-native-text-sign.log。尚未安装、启动或真机验证此功能。
- 地图内设置→操作与显示→输入文字：先点原版游戏输入框，再用原生键盘输入并确认；只投递WM_CHAR，不注入快捷键或回车。取消不修改；退格一次可用。最多128个UTF-16单元，按游戏936/1252编码无损转换，拒绝控制字符及无法表示的文字。菜单中的回放命名入口尚未接入。
- 新鲜验证：test_ios_touch_text.py、test_ios_native_text_event.py、test_ios_text_mutations.py通过；4/4定点变体KILLED。实际SDL队列测试使用O2/LTO。完整46补丁顺序重放、65文件一致：build/native-text-patch-replay.json。首次重放因嵌套目录发现父Git失败，隔离Git发现边界后通过，未修改实际runtime。
- Air最后切到其他App，已释放自动化owner并暂停设备输入；等待Air空闲安排。不将build/air-camera-after.png作为镜头通过证据。当前本机无后台构建。
- 仍待：文字存档实测、布局冷启动持久化、真实双指镜头与缩放、训练建造战斗、30–60分钟正常对局、冷存读档、指定DotA AI。优化异常核心剩余问题见REMAINING_FAULT_PATHS.md。已有采金采木和22:05自然失败历史证据保留，不能替代最终验收。
- 恢复：Air空闲后检查45580运行器状态/owner，安装上述产物；先保存唯一新名称，不覆盖既有存档，再冷启动验证。用户Hero测试、player sequence脚本、IPHONE_DEBUG修改继续保留，不纳入本次提交。

## Air 当前检查点 — 2026-10-30 任意按钮直接编辑

- 完整 App 已编译/链接/签名/安装/启动；产物 build/air-direct-edit/ReFrozenIOS.app，构建日志 build/air-direct-edit-build.log，安装日志 build/air-direct-edit-install.log。2 jobs，增量2.65秒/峰值24线程。
- 修复编辑模式仅顶部选中按钮可交互的限制。所有按钮预览均可直接点按隐藏/恢复、直接拖动；顶部选择器仅用于提升重叠按钮，不再禁用其他按钮。
- Air UIKit实际验证：顶部仍选攻击，点巡逻 value visible→hidden→visible；直接拖巡逻 rect [1034.866,499.016,63.468,63.468]→[995.366,446.516,63.468,63.468]。证据 build/air-patrol-hidden.json、air-patrol-moved.json；完成编辑后 build/air-direct-edit-game.png。隐藏技能1是既有偏好，未重置。
- 回归：python3 -I tests/test_ios_touch_controls.py、test_ios_touch_event_origin.py、test_ios_touch_persistence.py 全部通过（优化手势、实际SDL事件、实际Foundation持久化）。新位置跨冷启动尚待验证。
- 当时地图 Human Booty Bay，中等电脑，正常通过UIKit菜单启动；当时暂停在原版保存游戏对话框，名称输入缺少软键盘需处理。双指镜头/缩放、训练建造、长局/冷存读档/DotA最终验收仍未完成。
- 用户原有 Hero 测试、player sequence 脚本及 IPHONE_DEBUG.md 修改保留，不纳入此提交。

## Air 真触控证据 — 2026-10-30 c5ac562

- UIKit轻点选中单农民（selected=1）→轻点金矿→实际采金500→750；单指拖框选中其余4农民（selected=4）→轻点树木→实际采木150→420，之后460。截图 build/air-peasant-selected.png、air-peasant-mine-after.png、air-box-peasants.png、air-settings-open.png、air-lumber-evidence.png。
- 原生设置面板 rect=[90,41,1000,713] (1180×820点)，人族蓝金自动模式；编辑攻击按钮原rect=[904.866,473.516,63.468,63.468]→[922.366,356.016,63.468,63.468]，完成保存。原重叠位置已通过普通拖动分开，不重置用户其他布局。build/air-edit-dragged.json。
- 注意编辑器仅当前顶部选择的按钮可交互：直接点击未选中的巡逻无效，尚未验证其隐藏；需顶部选择巡逻再轻点。此限制影响易用性，下一轮优先改进或明确反馈。
- 本轮正常中等电脑进攻，最终失败→原生单击退出→真实统计22:05 (电脑48078，玩家1985)→确认返回。截图 build/air-human-result.png。没有作弊/改状态，但未完成建造训练战斗覆盖与30–60分钟要求，不能标全验收通过。
- 回放列表读取 Documents/Game/Replay 失败（路径需重新查沙盒），未保存命名回放；LastReplay由游戏列表可见。原始错误 build/air-replays-list.log。
- 当前无后台构建或输入脚本；下一项：进入新局，编辑隐藏/保存/冷读、双指拖动/缩放，正常训练建造。设备仍只操作Air。

## Air 触控接续 — 2026-10-30 菜单单击修复

- 分支 port/ios-native，基于 a0e7fe1；保留用户 Hero 测试和 player sequence 脚本修改。
- 复现：旧版菜单新位置第一次轻触仅高亮，第二次触发。菜单禁用了窗口原生手势，走 SDL 同时 motion/down；地图原生手势在按下时先移动，抬起时才点击。
- 修复：菜单保留原生手势输入，悬浮图标仍仅地图显示；菜单明确禁止无选择单指镜头拖动，接键盘仍沿用原输入路径。
- 已验证：O2/LTO 手势模型、实际 SDL 事件发射、选择模式、Foundation 持久化与异常偏好值测试通过；完整 App 增量编译链接通过（2 jobs，2.71s，峰值23线程）。日志 build/air-menu-touch-build.log，现有 UIButton 弃用及重复静态库警告未消除。
- 已签名/安装/启动：build/air-menu-touch/ReFrozenIOS.app，Air UDID <DEVICE_UDID>，保留原沙盒。build/air-menu-touch-install.log。
- 真机 UIKit 一次点击分别进入单人模式、自定义游戏、打开种族下拉及选中人族；截图 build/air-menu-single-once.png、air-menu-custom-once.png、air-human-lobby.png。菜单不显示悬浮按钮。HTTP稀疏树 settle超时不作为失败/成功依据，检查实际截图。
- 当前从人族 Booty Bay / 中等电脑 / 队伍1与2开始新局；采集/镜头/按钮编辑待本轮继续验收。未宣称完整对局或全部触控通过。
- 恢复：python3 build/air_touch_driver.py status NAME；shot NAME；act NAME JSON。仅复用45580已就绪Air运行器，不启动第二个XCTest，不操作其他设备。

## 设备安排更新 — 2026-10-30

用户重新授权指定 Air M4 实机测试，UDID `<DEVICE_UDID>`，iPad16,8/iOS26.6.2/USB。下方 iPhone-only 安排已被本条覆盖；iPhone与Air证据分开保存。现有 nuke-ipad 运行器检查为 owner=null、drivable=true 后复用，未终止或重建其他运行器。UIKit实际点击旧局失败退出按钮已进入12:47统计页，非本轮新对局通过。原始证据 `build/air-resume-20261030-{game,result}.png`、`result-tap.json`。本轮完整触控/长局/读档仍待验证。

## 当前有效状态 — 2026-10-29 iPhone 调试接续

本节覆盖设备安排；保留下方 Air 历史，不把旧认证故障沿用到 iPhone。

| 项目 | 当前证据 |
|---|---|
| 目标设备 | 用户改选 Kevin的iPhone，iPhone 17 Pro Max / iPhone18,2 / iOS26.6.1，UDID `<DEVICE_UDID>`；Air 暂不操作，mini 不再部署 |
| 完整 App | 已编译、链接、签名、安装、启动；完整 runtime + 94,560 guest函数，O2/无LTO；已加入 `66b7ada` 诊断点击先移动再按键修复；当前签名产物 `build/iphone17-debug/native-motion/ReFrozenIOS.app`，旧产物保留回退 |
| 数据 | 本地隔离1.26a输入15项哈希匹配 App stamp；全部数据复制到 iPhone Documents/Game；用户原始安装只读 |
| 菜单 | 已查看真实中文主菜单游戏帧 `build/iphone17-debug/menu-frame.png`，2868×1320；不是 UIKit 全屏截图/主屏图标冷启动证据 |
| 普通地图/短局 | iPhone Booty Bay：真实采金/伐木、训练、地洞与兵营建造；电脑进攻、单位伤亡、建筑摧毁；正常失败→统计0:12:07→返回大厅，录像phone.w3g已备份。SDL脚本正常操作，未通过30–60分钟/UIKit/Air最终验收 |
| iPhone采金链路 | SDL注入普通选择/点击，经真实picker和原版右键命令采金500→620；`phone-gather-points.png`已查看、`phone-gold-evidence.json` PASS。仅游戏内部链路，不冒充UIKit真实触控 |
| iPhone采木链路 | SDL普通点击命中LTlt，原版采木150→210；`phone-lumber.png`已查看、`phone-lumber-evidence.json` PASS。F6已生成QuickSave，原生保存菜单也生成p17；均本地备份，冷读回验收中 |
| 输入自动化 | XCTest 两次在 bootstrap 前退出74、IDE断连；0用例执行。第二次已无其他 xcodebuild 运行，仍失败。不是已证实认证阻塞或游戏崩溃；当前无线连接，已请求 USB 连接继续定位 |
| 测试包 | UIDeviceFamily=1,2；显式设备参数通过 profile 校验；已构建、签名验证；不改变 Air 默认设备 |
| 尚未通过 | iPhone UIKit触控、悬浮控件安全区域、可听音频、主屏独立冷启动、30–60分钟长局、长局冷启动存读档、DotA AI、全游戏优化SEH；已有SDL短局采集/战斗/正常结算及原版菜单冷进程读档证据 |

设备证据独立目录 `build/iphone17-debug/`。周期帧捕获已通过不带环境变量重新启动关闭，防止存储持续增长。当前交互启动命令不带自动输入，地图 `Maps/(2)BootyBay.w3m`。测试期间暂未修改游戏 runtime。

2026-10-29 19:22 更新：原版主菜单读档路径已实测恢复 QuickSave 并继续采木（210→240，500金/5-of-12人口保持），新进程13670无游戏启动参数；`phone-load-selected.png`、`phone-menu-load-result.png`及`phone-cold-menu-load-evidence.json`。直接命令行读同一存档仍黑屏，保留失败。此项仅证明SDL脚本操作的原版菜单冷进程读档路径，不包含UIKit/主屏图标启动/长局存档验收。设备仍无线，XCTest未原样重试；当前F10暂停，有限截图脚本已结束。下一项为正常自定义对局的地图和对手配置。恢复细节见IPHONE_DEBUG.md。

2026-10-29 19:44 更新：已通过原版S/G自定义大厅及S开始游戏，Booty Bay、中等电脑、分属队伍1/2，随机实际为兽族（尝试固定人类未生效，保留大厅截图）。同一进程13680完成苦工采金500→530、训练人口5→6、地洞从脚手架到完工且人口上限10→20；截图及HUD报告见`build/iphone17-debug/phone-normal-*`。这是SDL正常命令的真实游戏链路，非UIKit触控通过；电脑实际战斗/完整对局尚未验证。当前兵营尝试脚本有界至97秒自动F10暂停，无宿主构建进程。续作命令和诊断follow路径见IPHONE_DEBUG.md。

恢复命令和原始日志索引：`reference/ios/IPHONE_DEBUG.md`。保留用户未提交 Hero 测试与 player sequence 脚本，不并入本次提交。

## 本机续作 — 2026-10-29 HUD证据校验

- 用户明确要求暂不操作 Air；停止一切设备安装、激活、截图及输入，继续本机开发。此项是设备使用安排，不是系统授权故障。
- 新增只读HUD截图校验工具，处理XCTest PNG方向、限定顶栏数字、拒绝缺失/歧义/低置信度/损坏字段。报告保存原图SHA-256与原始识别值。
- 对已有Air截图实际运行：训练500→425/人口5→6，采金500→550，采木150→180，农场开工425→345金/150→130木；旧无效建造截图正确返回失败。`build/hud-*-evidence.json`、`hud-invalid-farm-negative.json`。仅为本机重核已有证据，并非新真机测试。
- 单元测试5项通过，Swift优化构建通过；见`build/hud-evidence-{red,malformed-red,final-tests,build}.log`。完整调用与范围见`reference/ios/HUD_EVIDENCE.md`。Vision ROI局部坐标已根据实际输出转换到整图坐标。
- 采集/训练/建造XCTest已新增真实HUD断言；农场要求扣费及人口上限+6，保留截图身份复核。iPhoneOS测试包已构建签名（hud-assertion-acceptance-final-build.log），尚未真机执行。相同原生读取器Swift-O主机验证7项通过，包含损坏图与丢失方向拒绝（hud-native-host-evidence.log）。
- 已编译/链接/安装/启动/地图显示状态沿用；完整可玩、正常结算、冷启动存读档、指定DotA AI、全游戏优化SEH依旧未完成。

## 当前有效状态补充 — 2026-10-29 触控经济与布局实测

本节与紧随其后的有效状态表合并阅读，历史记录保留。

| 项目 | 实际结果与边界 |
|---|---|
| 布局编辑 | Air 拖动、隐藏、重启后恢复、重新显示用例通过；按钮位置由(927.366,486.016)变为(904.866,473.516)，未重置用户布局 |
| 原生训练 | 已查看实际截图：训练农民金币500→425，人口5→6 |
| 建造 | 原 test03 坐标与城镇大厅重叠，仅显示无效预览，不能算建造成功。正常玩家操作在(.74,.53)放置后实际扣80金/20木并出现农场脚手架；尚未确认完工 |
| 测试修正 | test03 改用已观察的空地；test04 改用 test05 实测树干(.1375,.175)。测试包已构建签名；修正后两例尚未重跑 |
| 攻击分流本地验证 | 实际生产 C++ wrapper：自有非工人点敌人进入原版右键 ABI，盟友保留左键选择，物理鼠标不转换；O2/LTO/ASan/UBSan通过，既有上下文变异10/10检出。敌人攻击真机效果未验证 |
| 设备续作 | 农场观察测试约25秒被 signal kill，App进程仍存活；随后截图前台为其他游戏。未判定为游戏崩溃；等待确认可切回 Air 后继续 |
| 总验收 | 完整App已编译/已链接/已安装/已启动/真实地图显示；完整可玩、正常对局结算、iOS冷启动存读档、指定DotA AI、全游戏优化SEH仍未通过 |

证据：`build/air-layout-economy-20261029.{log,xcresult}`及`-attachments/`；`build/air-farm-open-placement-20261029.{log,xcresult}`及`-attachments/`、`-diagnostics/`；`build/air-farm-after-runner-kill.png`；`build/air-evidence-coordinate-build.log`；`build/touch-enemy-production-bridge.log`；`build/touch-context-post-air-mutations.log`（有界180秒，实际22.20秒，peak11受监控主机线程）。所有测试结果均不替代正常对局验收。

## 当前有效状态 — 2026-10-29 Air 自动化重试已执行

此节覆盖下方历史 UI Automation 认证阻塞记录，历史保留。

| 项目 | 实际结果 |
|---|---|
| 设备与构建 | 指定 Air M4，UDID `<DEVICE_UDID>`；当前完整 App 已编译、链接、签名、安装、真实地图启动，源码 `710e159`，O2/无LTO |
| UI Automation | 已成功初始化并执行3个用例；不再受之前身份认证阻塞 |
| 单指直接采金 | 已查看真实截图：选中农民后点金矿，黄金500→550，后续620；原版 picker 命中 ngol，TOUCH_CONTEXT 原版右键分发。test04 PASS仅说明脚本完成，采金结论另有截图支持 |
| 镜头与框选 | camera用例PASS；截图可见单指平移和捏合前后场景变化、实际正数选择；尚不能证明连续手势所有边界与流畅度 |
| 单指直接采木 | 独立重验test05 PASS；已查看截图木材150→180、农民往返；原版picker命中LTlt，TOUCH_CONTEXT原版右键分发。首次即时选择读取竞态改为5秒有界真实正数条件等待，保留原失败证据 |
| 完整验收 | 可玩、完整对局、冷启动存读档、指定DotA AI、全游戏优化SEH仍未通过 |

证据：`build/air-auth-retry-camera-gather-20261029c.{log,xcresult}`，导出截图目录同名前缀 `-attachments/`，`air-auth-retry-final-startup.log`，`air-auth-retry-after-failure.png`。重试160秒有界、单设备串行：`air-tree-selection-ready-20261029.log`。未触及用户 Hero/player-sequence 修改。

## 最新检查点 — 2026-10-29 捏合后换指镜头跳变

- 实际旧状态复现：捏合→抬起一指→另一位置新指加入→平移，继承旧 zoomAnchor 导致从旧中心计算突跳。新手指对重置缩放状态，以新中心/间距开始；继续捏合和最终抬指不触发点击。
- `build/touch-replacement-finger-red.log` FAIL；O2/LTO `touch-replacement-finger-green.log` PASS；IOS-TC20 定向恢复旧缺陷即被检出，全 gate22/22 KILLED：`touch-replacement-finger-mutations.log`。
- 完整 App 已编译、链接核查94560函数、签名、安装到指定 Air；`touch-replacement-finger-{ios-build,link,sign,air-install}.log`。沿用正式 O2/无LTO配置。
- 手势模型证据不能证明 Air 真机流畅度；设备端 UI Automation 认证尚无完成信息，不重复原条件初始化失败。此前同时抬指修复仍有效。完整对局及其余总验收仍未完成。

## 最新检查点 — 2026-10-29 同时抬指末端位移

- 修复 UIKit 同一回调中双指同时抬起的最后一段位移损失：先采样全部结束坐标，再释放原版中键。此前逐指处理会用另一根手指的旧坐标计算中心；保持单指点击、取消及非同时抬指语义。
- `build/touch-simultaneous-end-red.log` 实际旧路径失败；新 `endMany` O2/LTO PASS，`touch-simultaneous-end-green.log`；两种手指次序、重复结束、未知指及单指点击均覆盖。定向变异 gate21/21 KILLED：`touch-simultaneous-end-mutations.log`。实际 Objective-C++ SDL 发送测试 PASS：`touch-simultaneous-end-emission.log`。
- 完整当前 App 已编译、已链接、已签名、已安装到 Air；`touch-simultaneous-end-{ios-build,link,sign,air-install}.log`；94,560 guest 函数，iPhoneOS平台2。当前产物 `build/ios-game/ReFrozenIOS.app`。
- 新版已通过 devicectl 无调试器附加启动真实 Booty Bay；`touch-simultaneous-end-air-map.png` 已查看、`touch-simultaneous-end-air-startup.log` 保存。不是主屏图标冷启动证据。真机同时抬指、平移流畅度和采集尚未验收；此前 UI Automation 认证阻塞未获新的授权证据，未重复运行相同失败测试。普通地图完整对局、完整优化 SEH、冷启动存读档、指定 DotA AI仍未通过。

## 当前有效状态 — 2026-10-29 Air 已连接及直接地图启动

本节覆盖下方历史设备离线状态，保留历史证据。

| 项目 | 最新状态与证据 |
|---|---|
| 设备 | Air M4 `<DEVICE_UDID>` 已连接；仅操作该设备 |
| 完整 App | 已编译、已链接、已签名、已安装；`build/ios-game/ReFrozenIOS.app`，正式 O2/无 LTO；`ios-launch-delimiter-{build,link,sign,air-install}.log` |
| 真实地图 | 已启动 Booty Bay，截图 `build/ios-launch-delimiter-air-map.png` 已查看：真实地形、人类农民和 HUD；不代表可玩或完整对局通过 |
| 启动修复 | 仅移除 devicectl 传入 argv1 的独立 `--`；保留后续 guest 分隔符及 host 参数拒绝。O2 测试通过，2/2 定向变异 KILLED |
| 镜头回归 | 连续平移/捏合模型 20/20 变异 KILLED；真实 SDL HLE 120 次小位移累计测试 O2 通过、6/6 变异 KILLED；真机手势尚待验收 |
| 自动化 | 两次 XCTest 在执行任何用例前均因启用 UI Automation 认证超时；`air-continuous-camera-auth-evidence.json` 有系统提示证据。已请求设备端认证，无运行中的测试，不重复原条件重试 |
| 未完成 | 当前 Air 采金/采木、敌人攻击和镜头验收；完整优化 SEH、正常完整对局、冷启动存读档、指定 DotA AI |

恢复：设备端 UI Automation 认证完成后，串行运行 camera、test04 采金、test05 采木；使用独立 xcresult，300 秒/128 线程 watchdog。用户 Hero 测试及 player sequence 保持未暂存。

## 最新检查点 — 2026-10-29 双向连续手势

- 在上一节修复基础上，已修复捏合后无需抬手即可恢复双指拖动；切换使用上次缩放位置作为基准，方向占优阈值阻止轻微漂移误触发。
- `build/touch-zoom-pan-red.log` 先复现缩放状态锁定；修复后 O2/LTO PASS。最终 `touch-zoom-pan-mutations-final.log` 20/20 KILLED，包含锁定、错误基准及无阈值3项反例。初次变异运行的2项脚本匹配/编译无效结果保留在 `touch-zoom-pan-mutations.log`，不算通过；修正变异注入文本后最终全通过。
- 当前完整App：`build/ios-game/ReFrozenIOS.app`，已编译/已链接/已签名；`touch-zoom-pan-{ios-build,link,sign}.log`。真机测试包编译签名成功 `touch-zoom-pan-acceptance-build.log`；框选验收改为必须读取真实正数选择数量。
- Air M4仍 unavailable；本轮未安装、未启动、未证明真机流畅度。下一可执行设备任务为安装当前App，再执行镜头、原生采金、单次点树三项测试。不能将此前已安装版本当作当前修复。
- Mac完整游戏采金/采木实证继续有效；完整优化SEH、敌人攻击、长时正常胜负、冷启动存读档及指定DotA AI未通过。

## 当前有效状态 — 2026-10-29 连续镜头手势修复

此节优先于历史；设备与完整游戏验收仍未完成。

| 项目 | 当前证据 |
|---|---|
| 连续手势 | 修复长距离双指平移后无法直接捏合，以及首指抬起丢失最后一段中心位移；保留慢速捏合累计、原版中键路径和立即释放，无延时惯性 |
| 回归 | 先红后绿：`build/touch-pan-pinch-red.log`、`touch-multi-end-red.log`、`touch-pan-pinch-green.log`；O2/LTO PASS；`touch-pan-pinch-mutations.log` 17/17 KILLED |
| 完整App | 已编译、已链接、已签名：`build/ios-game/ReFrozenIOS.app`；`touch-pan-pinch-{ios-build,link,sign}.log`；94,560生成函数、iPhoneOS平台2、签名前Mach-O175,128,016字节。正式游戏仍O2/无LTO |
| 安装/启动 | Air M4 `<DEVICE_UDID>` 当前unavailable；本轮未安装/未启动，未切换其他设备 |
| 采集 | 同份上下文修复在Mac完整游戏实际采木150→210、采金500→650；Air采木与本轮采金待验，见下一节 |
| 未完成 | Air新镜头/敌人攻击、完整优化SEH、长时普通地图经济战斗及正常胜负、冷启动存读档、指定DotA AI |

恢复：设备在线后安装当前App，运行TouchLayoutAcceptanceTests/testCameraGesturesAndRealSelection、TouchNativeRoutingTests/test04ContextualGatherWithoutOrderButton、test05ContextualTreeTrunkTargets。保留用户Hero测试和player sequence文件未暂存。

## 当前有效状态 — 2026-10-29 真实采木路径修复

此节优先于历史。Air 未连接，不能声称本轮真机验收完成。

| 项目 | 当前证据 |
|---|---|
| 镜头 | 已提交 `45e8ad0`；原版中键直接位移，保留细小移动和抬手末端坐标，取消/缩放释放；14/14定向变异KILLED。Air流畅度未验 |
| 采木根因 | Mac真实生成代码/完整runtime记录左拾取0x236、右拾取0x212，相差0x24；旧候选仅清0x20留下bit4。限定原生触控、选中己方农民、普通模式，在原版picker中临时清0x24，并恢复原值 |
| 真实采木 | Mac BootyBay：native-tap选农民→点树，原版命中LTlt / vtable6f92eaf4，TOUCH_CONTEXT；木材150→210，砍树和交付截图已查看。`game/attempts/context-tree-full-filter-mac/{run.log,input.txt,shots/}`；70s watchdog正常停止测试，峰值35线程，不是对局结束 |
| 真实采金回归 | Mac同份修复完整runtime：金币500→650；`game/attempts/context-gold-full-filter-mac/`，52s/35线程，截图已查看。Air旧采金证据保留但本轮待验 |
| 主机回归 | O2/LTO/ASan/UBSan生产桥接 PASS；先红后绿`touch-tree-flags-{red,green}.log`；10/10上下文变异KILLED，CTX10精确复现只清0x20的旧缺陷。`touch-tree-flags-mutations.log` |
| iOS产物 | 完整App已编译/已链接/已签名（94,560生成函数、iPhoneOS平台2），沿用固定SDK/依赖和缓存；最新结果以`touch-tree-full-filter-{ios-build,link,sign}.log`为准。Air仍是旧安装版本 |
| 总门禁 | Air采木/敌人攻击/新镜头、完整优化SEH、长时经济战斗、正常完整胜负、冷启动存读档、指定DotA AI均未完成 |

Mac树木反例保留：`context-tree-current-mac`及`context-tree-canopy-mac`均原版返回ground2；`context-tree-right-oracle`使用pointer与click分隔1秒，光标被游戏重置，不能作为有效右键坐标证据。修正为goto后的`context-tree-pick-mask-mac`记录真实右键flags212和LTlt，支持定点过滤修复。诊断日志新增TOUCH_PICK并限64行，不改变游戏判断。

## 当前有效状态 — 2026-10-29 直接位移镜头修复

本节优先于后面的历史记录，完整游戏验收仍未完成。

| 项目 | 有效结果 |
|---|---|
| 分支 | `port/ios-native`；本轮移除镜头方向键脉冲，改用原版中键拖动。保留用户 Hero 测试及 player sequence 修改，不纳入本轮提交 |
| 镜头原因 / 实现 | 旧方向键量化丢失位移并延时120ms释放；现保留逐次坐标和小数位移，松手/取消立即释放；单指转双指重置中心，捏合先释放中键。未加入游戏状态改写 |
| 真实原版路径 | Mac 真实 BootyBay：120×1px / 60Hz 中键拖动，场景右移约120px；`game/attempts/camera-middle-oracle-window/`，28s / 峰值42线程。证明方向与原版路径，不能证明Air流畅度 |
| 主机测试 | O2/LTO手势、指针几何、模式、Foundation偏好、原生事件、对象命令桥接 PASS；`build/touch-direct-pan-*.log`。手势定向变异14/14 KILLED，包含微小位移丢失、错误按钮、未释放 |
| 完整 iOS App | 本轮已编译、已链接、已签名；`build/ios-game/ReFrozenIOS.app`，iPhoneOS平台2，94,560生成函数，175,127,736字节签名前Mach-O；`touch-direct-pan-{build,link,sign}.log`，完整游戏仍实际O2/无LTO |
| 安装 / 真机 | 本轮安装失败：Air M4 `<DEVICE_UDID>` unavailable，CoreDevice error1011，`touch-direct-pan-install.log`。未转测mini/iPhone；Air仍为此前版本，本轮未启动/未验证 |
| 已有与未验 | 此前Air轻点金矿500→550有效；树木采集、敌人攻击及本轮镜头真机待验。完整优化SEH、10分钟经济战斗、完整正常胜负、iOS冷启动存读档和指定DotA AI仍未通过 |

恢复入口：Air重新在线后，先安装本节产物，再运行 `TouchLayoutAcceptanceTests/testCameraGesturesAndRealSelection`、`TouchNativeRoutingTests/test04ContextualGatherWithoutOrderButton`及 `test05ContextualTreeTrunkTargets`。观察拖动过程中、松手后镜头及正常采集；不能用脚本退出当作完整对局。

## 当前有效状态 — 2026-10-29 触摸对象命令整合

此表优先于历史追加记录；完整游戏验收仍未完成。

| 项目 | 当前有效结果 / 证据 |
|---|---|
| 分支 | `port/ios-native`，功能提交 `9216c2d`（基于 `ceea032`）；对象命令与编辑器已提交；用户 Hero 测试和 player sequence 文件保持未暂存 |
| 最新完整 App | 已编译、已链接、已签名、已安装 Air M4；`build/ios-game/ReFrozenIOS.app`；`touch-context-tree-{build,link,sign,install}.log`。实际 O2、无 LTO；94,560 生成函数与静态注册器核查通过；最终树木补丁未完成真机测试 |
| 原生轻点金矿 | Air 真游戏实证金币 500→550、矿藏 12500→12450；无需先按“命令”。`air-context-cached-branch-20261029.xcresult` / 同名 attachments，关键截图 `5C456CA7-282F-42F7-9D82-0B7408421A36.png`。后续树木 mask 修改需补回归 |
| 编辑与镜头 | 同一 Air 结果实际执行 3 测试 PASS，157.84s / 峰值21 session线程；图标拖动、隐藏、冷启动位置恢复；未选单位单指反向移镜头、框选5单位、双指缩放截图已查看。相互重叠图标通过编辑选择器选定后编辑 |
| 树木 / 敌人 | 分类与生产桥接 O2/LTO/ASan/UBSan 测试 PASS；9/9 定向变异 KILLED。树木左拾取过滤候选修复已安装；Air测试因设备连接中断未完成，不能称采木/攻击真机通过 |
| 设备 | 唯一目标 Air M4 `<DEVICE_UDID>`；11:31测试期间失联，`touch-context-current-devices.log` 显示 unavailable；未转测 mini/iPhone |
| 生成代码 | fresh lift 11模块 HARD PASS，58.95s / 2线程；仅移除079/080两个诊断函数后缀；表与其余cpp一致。`touch-context-final-adoption.json`、`touch-context-final-lift.log`，原始/生成代码保持忽略 |
| 未决总门禁 | 完整优化SEH跨16字节原子故障、10分钟经济战斗、正常完整离线胜负、iOS冷启存读档、指定DotA AI完整对局均未通过；既有Mac、分析器和基础探针结果按影响范围复用 |

立即恢复命令：Air连接恢复后，运行 `TouchNativeRoutingTests/test05ContextualTreeTrunkTargets`，导出截图并核对原始 picker 与木材增加；再复测 test04 金矿、友军选择、敌人正常攻击、主屏启动。runner 已重建，xctestrun 路径见下方既有命令。不要把最后两次失败当作游戏逻辑通过：`air-context-final-tree-20261029` runner signal kill；`air-context-tree-mask-20261029` remote process通信失败。

# 当前有效状态（2026-10-29，Air M4 真机恢复验证）

## Madeira 参考样式接续（2026-10-29）

- 按用户指定对话中的 WinTouchIOS `IwinWarcraftIcon` 原始实现只读参考；全部悬浮操作、设置、收起、编队/技能/物品入口共用原生缓存绘制：金属渐变边框、深色内凹、种族色径向光、浅色粗图形及独立底部标签，不显示快捷键。仅修改本项目。
- 完整 App 编译/链接/签名/安装 PASS；94,560 生成入口保留。构建 `bash scripts/ios/build_game.sh --certificate build/ios-host-startup-observation.json`，2 jobs，2.36s、23 session线程。证据 `build/madeira-art-{build,link,sign,install}-20261029.*`；实际编译明细 `build/ios-game-build.log`。
- `air-madeira-map-20261029b`：实际执行 TouchHeroAcceptanceTests/test14MenuHiddenThenMapControls，43.62s/20线程、PASS；地图截图 E58A9389-1097-4854-AC80-FC56FFD6E2FB.png 已审阅。新样式仅地图出现。`air-madeira-map-20261029a` 选错方法，0 tests，不作成功证据。
- `air-madeira-art-20261029a` 因安装后 App 未运行而在前置条件失败（0.03s），不归为界面缺陷；建立真实地图后 b 轮 PASS：83.43s/17线程，4手动种族×中英文，共17截图；已审阅 Human 中文地图、Undead 英文暂停地图和 Human 英文居中设置。此项不证明四种族自动识别。Foundation 本地化回归 PASS（build/madeira-art-preferences-20261029.log）。
- 既有布局 c 轮失败已定位为攻击按键中心被物品4覆盖；稳定 application 坐标不能解决编辑模式遮挡，仍待处理。上一轮 b 拖动/隐藏/重启恢复通过不能代表任意重叠布局均可编辑。
- 上轮 native economy 测试 exit0，截图显示人口5→6、金币500→425并出现农场建筑；当前只将其记为训练/建造视觉证据，不等同长局或完整对局。
- 整体优化SEH、真机存读档、正常完整离线对局及指定DotA AI对局仍未通过；本次美术验收不解除相关门禁。


最新源码检查点8a956a4，生产Mach-O沿用db3a941；本轮修正链接核查器并新增真实UIKit诊断测试。
主设备固定Air M4 / <DEVICE_UDID>。用户已恢复真机授权；mini 6证据不混用。
完整App已编译、链接、签名、安装、启动，真实菜单与Human BootyBay地图已目视确认。
自动上下文采集/攻击仍未完成，整体优化SEH未通过；地图出现不等于可玩或完整对局通过。
用户原有TouchHeroAcceptanceTests.swift和run_player_sequence.py改动继续保留。

## 本轮恢复证据

- 最新检查点：9b276d8（精确链接入口计数修复，2回归通过、完整App重新核查及codesign --verify --deep --strict通过）。build/air-startup-enabled-identity-20261029.json绑定Mach-O、输入seal、签名资源、profile哈希，非仅二进制哈希。
- Air主屏独立启动：air-presentation-layout-cold-20261029a中GameAcceptanceTests/test01HomeIconColdLaunch通过；terminate→Home→SpringBoard图标轻点→真实中文TFT菜单，A90FB1DE截图已查看。不是app.launch替代。四种族×中英展示测试也通过，17截图；已查看人类英文大面板和暗夜英文地图，人工选择主题不代表自动识别已覆盖四种族。
- Air正常触控采金：air-explicit-gather-20261029a exit0，45.955s测试；选择农民→命令→金矿，原版button4/target ngol，20s后截图玩家黄金500→540、金矿12500→12460；真实游戏操作成立。不是自动上下文命令，也不是完整对局。after-return-cycle截图2DD90012已查看。
- 布局第一轮失败：同一测试依赖移动中的button-relative XCTest终点，45pt拖动实测18.5pt，未达到20阈值；保留air-presentation-layout-cold-20261029a失败。只加几何和截图的诊断轮air-layout-diagnostic-20261029b通过（42.22s/18线程），实际31pt横移，隐藏、完全重启后位置及隐藏状态持久化通过。现改测试端为稳定application坐标，不削弱阈值、不改runtime；air-layout-camera-20261029c正在重验并验证镜头手势。

- 首次安装发现默认打包seal仍为pending，guest被正确阻止；air-reconnect-menu-map-20261029a失败不能认作菜单通过。随后使用已有、哈希重新核对有效的ios-host-startup-observation.json重新打包资源，非手工关闭门禁。scope=bounded-startup-observation，full_resource_acceptance及whole_game_seh仍false。
- build/air-startup-enabled-{build,link,sign,install}-20261029.*：完整App链接核查/严格签名/安装成功；产物build/ios-game/ReFrozenIOS.app。
- build/air-startup-enabled-menu-map-20261029b.{log,xcresult}：真实中文菜单无悬浮按键，Human BootyBay地形/农民/金矿/HUD及人类蓝金触控样式。44.50s，21 session线程，exit0；截图已查看。这是XCTest启动，独立主屏启动另验。
- build/air-native-routing-20261029a.{log,xcresult}：真实UIKit按键/两次轻点，30.27s，18 session线程，exit0。startup日志candidate/accepted=1/1、2/2；picker先hpea(68706561)，再ngol(6e676f6c)，对象地址不同。截图显示金矿被选中，尚无自动采集；不是命令语义通过。
- 链接核查旧build/native-coordinates-ios-link.log实际因94563失败，纠正此前PASS表述：多出的3项为Clang .cold.1片段，不是生成入口。精确完整定义符号计数94560，排除undefined/lifted/data/cold；2项回归PASS、旧前缀匹配变异KILLED。build/air-startup-enabled-link-20261029.json为有效核查。
- 正在执行串行Air UI验证：build/air-presentation-layout-cold-20261029a.{log,xcresult}，300s/128 session线程外部上限；主屏启动、布局隐藏拖动持久化、四种族×中英文显示。完成后需导出截图审阅，不以测试退出码代替画面证据。

本表优先于下方历史记录；旧轮次安装/运行结果不归给本轮二进制。

| 项目 | 当前状态 | 证据 |
|---|---|---|
| 分支/源码 | port/ios-native，恢复分页见下方本轮记录、缓存保护2fe06aa/0913bbb；完整事务6743a71、私有复制d9c1e4e；用户原有两项改动保留 | Git状态 |
| 本轮完整iPhoneOS App | 已编译/链接/签名/安装/启动，菜单可见、普通地图显示；可玩/完整对局未通过 | 本轮air-startup-enabled及air-native-routing证据 |
| 链接完整性 | iPhoneOS platform2，94,560生成函数及所列静态注册器保留；图形依赖沿固定前缀 | build/ios-native-message-final-link.json；DEPENDENCIES.md |
| 结构校验 | 既有11模块HARD PASS复用；reachable unimplemented0，documented-unreachable744sites/10functions；本轮重新生成仅四定义更名、完整11模块HARD PASS | game/generated/ios-touch-queue-repeat-20261029/validate.txt；ANALYZER_FINDINGS.md |
| Analyzer两处诊断 | 定点分析器数据解释问题，既有结论复用；未放宽ERROR门禁 | ANALYZER_FINDINGS.md |
| Mac基线 | 当前源码完整重建/链接PASS，4 workers、150.80s、实际峰值24 session线程；真实Human Booty Bay普通地图已启动，原版右键采金500→560；90.19s看门狗停止、峰值36线程。242生成TU实际O2、无LTO、FAULTABLE_MEMORY=OFF；非完整对局/优化SEH验收 | build/macos-current-build-session.log；build/macos-current-build-report.json；game/attempts/host-current-linked-20261029/ |
| Mac存读档 | 当前Mac完整程序正常保存、结束进程、冷启动菜单读档后继续采金560→680；主动退出可到结算并返回菜单；不是完整对局，iOS尚未验收；直接-loadfile存档黑屏另列未决 | SAVELOAD_FINDINGS.md；game/attempts/host-load-menu-20261029/ |
| 优化异常恢复 | 未通过整体门禁；现已在真实生成代码/完整runtime确认跨16字节故障SIGBUS/BUS_ADRALN10/1 | build/atomic-boundary-diagnostic-final/report.json及lldb.log |
| 构建资源统计 | 旧PGID看门狗会漏算Ninja独立进程组；旧编译退出码有效，历史峰值2线程不代表完整编译树。现按私有session统计并清理，合成小进程测试及WD1–3变异3/3 KILLED | build/watchdog-session-{red.log,green.log,mutation.log,identity.json} |
| 主机回归 | 资源7测试、实际Foundation桥、5项资源变异、9组触控/音频缓冲/参数/签名脚本测试通过；此前触控11变异有效 | reference/TEST_COVERAGE.md；build/host-final-regression.log |
| 真机验收 | Air菜单/地图及真实UIKit→原版picker本轮确认；自动命令、冷启动存读档、30–60分钟普通完整对局及指定DotA完整对局未通过 | 本轮证据及下方历史限定范围 |
| 偏好持久化 | 实际生产保存/读取/校验/重置，独立Foundation存储跨进程O2/LTO PASS；PS1/2变异2/2 KILLED；非真机生命周期验收 | build/touch-persistence-green.log、touch-persistence-mutation.log |
| 独立待开发项 | 上下文采集/攻击目标识别、跨边界统一原子协议；导入已接App但Files提供商/真机验收未做；不能标为全部完成 | TOUCH_CONTROLS_GUIDE.md；REMAINING_FAULT_PATHS.md |



## 2026-10-29 无真机：修正host原生轻点坐标并识别实际对象

- 补丁0044让专用native envelope在Mac也使用按钮自带坐标；iOS既有触摸绝对坐标、Mac普通鼠标虚拟光标行为不变。原因是0043原生测试入口已携带位置，但旧按钮分支只在SDL_PLATFORM_IOS应用它。生产HandleSdlEvent解码前导现也由测试直接提取，避免手写副本漂移。
- `tests/test_ios_touch_chain.py --host-native`红灯精确失败host native tap owns position；修复后host及既有iOS SDL真实事件链均PASS，物理按钮保留guest cursor。parser14断言、queue108断言、target observer enabled/disabled及异常清理回归PASS。44补丁在已验证43补丁scratch上顺序重放后64文件全相同：build/native-coordinates-patch-replay.json。
- 实际完整Mac BootyBay，无LLDB，token1/button1拾取ngol(field30=6e676f6c)，token2/button1拾取hpea(field30=68706561)，对象地址不同；夹在中间普通click token0且维持旧光标。game/attempts/host-native-target-position-20261029/run.log及identity.json，截图after.bmp已查看，外部exit0、24.54s/35线程，game受控-15。此前坐标失效的证据保留，不能混为新结果。
- 完整iOS重新链接/静态核查/严格签名PASS：build/native-coordinates-ios-{build,link,sign}.log，产物build/ios-game/ReFrozenIOS.app。未安装、未真机启动、未验证完整对局。当前仍只观察原版选择/拾取，不会自动把轻点变成采集或攻击；下一项为原版D0003资格检查和取消左键选择后的原版右键路径设计。整体优化SEH及跨16字节原子问题保持未通过。


## 2026-10-29 无真机：原版按钮处理与新鲜picker观察层

- TouchGameTarget.cpp经manifest replace保留原6F3983E0/6F397900体，仅REFROZEN_TRACE_TOUCH_TARGET=1时在原handler词法作用域跟踪原picker返回。不改变按钮、寄存器、游戏命令、目标引用所有权。默认关闭时无额外guest读取；最多64输出。O2/LTO+ASan/UBSan shim测试正常/异常/清理/禁用6断言各通过，精确2行来源检查通过；红灯日志touch-target-bridge-red-behavior.log。该测试的callee是shim，不是整个runtimeSEH验收。
- fresh lift完整11模块HARD PASS，reachable0、documented-unreachable744sites/10func。49.64s/2线程；生成仅gen_game_082.cpp两个定义更名，函数表不变。原缓存备份ios-touch-target-before-20261029，逐字节归一化记录build/touch-target-bridge-adoption.json。Mac受影响TU实际O2/noLTO，iOS同样；新增包装和原体符号均保留。
- Mac真实地图host-native-target-20261029无调试器启动：token1/2确实到达原按钮处理及picker，普通click token0。24.12s/37线程、外部exit0、game受控-15；非完整对局。发现native-tap在Mac未应用自带坐标，两次不同坐标皆为相同旧光标下目标；这只能证明来源连续，不能证明不同对象识别。下一项修正测试入口的坐标差异并重验。
- Mac链接3.90s/23线程；完整iOS链接4.35s/23线程，构建脚本已刷新输入seal。platform2/94560函数/注册器、4新符号及签名检查日志build/touch-target-bridge-ios-{link,sign}.log，参数证据build/touch-target-bridge-compile-symbols.json。无设备查询或操作，仍未安装/真机启动本轮App。


## 2026-10-29 无真机：实际地图原生轻点来源诊断

- 新增固定runtime补丁0043，仅为既有TEST_INPUT增加`native-tap x y`。普通click不变；该命令生成与UIKit一致的专用SDL envelope，按下沿completed、释放沿不携带资格。坐标严格解析并拒绝非有限值。固定上游/SDL/生成代码不变，43补丁完整重放64文件逐字节一致：build/native-test-input-patch-replay.json。
- 生产parser提取测试O2/LTO通过14断言，红灯确认为缺少native-tap的行为失败；origin/release两项变异均按预期运行时断言KILLED。build/native-test-input-{red,green,final,mutations}.log。输入环108断言回归PASS：build/native-test-input-queue-regression.log。
- TouchGameQueue新增显式REFROZEN_TRACE_TOUCH_QUEUE=1诊断，默认关闭，最多64行，只使用已有局部值，不额外访问guest。实际Mac BootyBay独立启动，无LLDB，原生两次candidate/accepted=1/1、2/2；普通click=0/0。真实日志game/attempts/host-native-tap-20261029/run.log；外部exit0、24.35s、峰值36线程，game按脚本SIGTERM -15。三截图及二进制/输入/源码哈希保留在该目录，不是完整对局或正常退出验收。
- Mac重新链接PASS1.37s/24线程；完整iOS重新链接PASS3.29s/23线程，platform2、94560函数、静态注册检查及既有profile严格签名PASS。产物build/ios-game/ReFrozenIOS.app；日志build/native-test-input-{mac-build-final,ios-build,ios-link,ios-sign}.log。没有查询或操作任何设备。
- 下一项：在同一已证明token的词法生命周期核对6F3983E0真实按钮处理和6F397900新鲜picker，不能把来源标记当命令授权。资源/敌军资格、跨边界原子及整体优化SEH仍未完成；用户两项原改动保留。


## 2026-10-29 无真机：真实游戏输入环包装接入

- 固定manifest replace接入四函数6040/60B0/6720/631490，原生成体完整保留。元数据锁不跨guest访问/调用，队列所有权、票据、epoch、输出地址/快照、调用栈和guest线程均检查；消息泵重入/异常及分发只消费一次。来源不是发令授权，实时目标/资格仍未完成。
- 实际原始入出队体O2/LTO+ASan/UBSan测试108断言PASS（含重复栈检查）；7/7行为变异以预期断言KILLED。发现并修复同宿主线程切guest线程继承来源、外层异常遗留嵌套pending两处生命周期问题。完整runtime替换fixture25/25 PASS，仍限scalar prototype，不解除全游戏SEH门禁。
- 初次lift成功后validator因旧game/symbols缺失中止；改为明确第三参数选既有完整分析缓存并增加输出前预检。validator原先漏认_lifted，新增红绿回归后保留原审计要求并识别其原始体。两次fresh lift的242cpp完全一致；与旧atomic缓存仅2TU/4定义名变化，表不变。完整11模块HARD PASS，reachable0、documented-unreachable744sites/10functions。旧缓存4文件完整备份后仅替换受影响文件以复用编译缓存。
- 完整iOS编译链接PASS，最终增量1.25s/23线程；Mac最终0.96s/24线程。iOS platform2、94560入口、8个包装/原体符号及注册器检查PASS，授权profile严格签名PASS。未查询/操作真机。完整说明/命令/限制见TOUCH_QUEUE_INTEGRATION.md。
- 初次Mac包装地图运行但LLDB附加55s超时，外层65.53s/46线程exit1，game受控-15，无内部跟踪成功主张。随后核对实际参数发现Mac包装未优化；已为该源固定O2，同时修复iOS编译数据库导出。最终独立O2运行44.23s/36线程外层exit0，真实BootyBay/选中农民/金币500→540截图已核看，game受控-15，非完整对局。证据host-touch-ring-o2-20261029；两端3个受影响TU实际O2、无LTO，build/touch-game-queue-compile-config.json。


## 2026-10-29 无真机：固定 lifter 的 replace 生命周期验证

- 接入路线收敛为已有manifest replace，不添加全局Dispatch观察器、不升级或修改lifter。原生成体保留为f_*_lifted，直接/间接调用及表入口仍指向项目包装函数。
- tests/test_ios_fault_runtime.py新增--wrapped-functions及--output-dir隔离证据目录。自编PE叶/非叶包装在实际Mac runtime O2、生成代码O2/LTO、scalar prototype下25/25 PASS，覆盖显式回调来源、异常handler屏蔽、修复返回、逃逸GuestResume、第二次故障和ExitThread信号栈清理。build/native-ring-replacement-isolated.log，6.51s/3session线程。未包装对照25/25 PASS，build/native-ring-original-runtime.log，7.86s/3线程。
- 两份生成cpp比较：只有两个函数定义加_lifted后缀；归一化后逐字节一致，table.cpp原样一致。build/native-ring-replacement-identity.json。独立scratch驱动移除叶观察作用域，成功编译后25/25在WRAPPED覆盖计数断言失败；build/native-ring-skip-observer-mutant.log，12.82s/3线程。首次预期计数遗漏bit64主动第二次调用，已依据fixture原汇编修正，原失败保留，不计通过。
- 这证明已有替换机制可用于输入环接入，不代表真实游戏已接入；未改game.manifest或真实生成代码，未重新构建App，未操作设备。下一项是围绕实际enqueue/dequeue/pump/dispatch的输出地址、调用激活及重入生命周期接入sidecar；不可用全局“最后一次触摸”猜测输入身份。


## 2026-10-29 无真机：native MSG 与真实回调异常生命周期

- 0042在标准28字节guest MSG之外保存队列本地单调身份、导出地址及七DWORD快照；重复peek保持身份，复制地址、观察到修改、未知消息覆盖及32槽淘汰失去资格。只对显式原生轻点WM_LBUTTONDOWN经DispatchMessage传入WndProc。读取/写入guest内存在元数据锁外完成。
- 重要限制：地址与当前快照不能观察“guest写入后恢复原字节”；这不是写入审计，不能单凭token自动发出游戏命令。guest16槽输入环、实时目标和命令资格尚未接入。
- CallGuest原ABI保留；新增显式CallGuestWithNativeTouch，默认嵌套回调以0屏蔽外层，作用域在正常/C++异常/逃逸GuestResume时恢复。TLS由process.cpp唯一持有，跨DSO调用不再依赖头文件inline TLS。首次完整runtime25用例中16/17来源丢失，原失败build/native-message-full-runtime-provenance.log保留；修复后25/25通过。
- 实际Mac runtime process.cpp编译参数O2、无LTO；自编PE生成代码O2/LTO，使用已有opaque scalar-memory prototype，非正式全游戏异常门禁。实际guest叶函数、SEH handler、Resume继续及真实ExitThread备用信号栈恢复/释放25/25 PASS：build/native-message-full-runtime-stack-release-final.log。mode16顺序41→handler0→恢复41，mode17逃逸继续为0；原25用例回归亦PASS。
- 固定上游及前41补丁重放0042后5文件逐字节相同：build/native-touch-exports-final-replay.json。完整App中央TLS修复后增量构建2.57s、峰值24session线程；platform2、94560函数及指定注册对象检查PASS；本地profile签名及deep/strict验签PASS。没有查询、安装、启动或操作真机。
- 最终变异门禁25/25 KILLED，全部为预期断言，所有源文件哈希及scratch恢复检查PASS：build/native-touch-exports-single-owner-mutation-verified.log、build/native-touch-mutation/identity.json。先前线程测试缺少switch作用域导致编译失败，以及断言顺序导致KILLED-OTHER，均保留原日志且不计正式通过。


## 2026-10-29 无真机：专用 native 轻点事件封装

- 0041补丁使用SDL_RegisterEvents独立事件类型携带原生按钮，完成轻点与普通SDL触摸模拟/物理鼠标明确区分；框选、取消、右键命令不标为上下文候选。原HLE鼠标处理器继续生成标准消息；队列Msg保存native_completed_tap，guest MSG仍为28字节。
- 固定SDL3.4.18真实事件队列、实际ObjC++发送方法、实际HLE按钮链及Post/TakeMessage/PutMsg提取测试PASS；事件及消息测试O2/LTO，消息另加ASan/UBSan。13项标准变异最终14/14 KILLED。首次TO3为编译错误，已修正变异表达式并重跑，不算有效通过。日志build/native-touch-{event-current,message-current,origin-final,chain-final,mutation-final}.log。
- 固定上游ad1b16b的41补丁对两个受影响文件重放后逐字节一致，build/native-touch-patch-replay.json。首次在仓库子目录重放被git路径前缀跳过，后设置仓库发现边界重跑通过。
- 完整App实际O2重新编译/链接5.18s、峰值23session线程；platform2、94560生成函数及注册对象PASS；原授权profile签名及deep/strict验签PASS。build/ios-native-envelope-{build.log,link.json,sign.log}。未安装、未启动、未操作真机。
- 尚未完成：MSG导出缓冲身份与Dispatch传递、guest队列侧栏接入、实时目标/资格与上下文命令。此封装不代表自动采集/攻击完成；优化异常/跨边界原子及完整对局门禁仍未通过。

## 2026-10-29 无真机：触控回归与现有App复核

- 源码9bceb99：9组主机回归全部退出0（手势模型、语言、偏好校验、实际Foundation跨进程持久化、模式/选择、坐标路由、事件来源、固定SDL真实事件链、队列来源）。日志和逐项耗时见build/offline-touch-regression-20261029/results.json；每组外部120s/32线程上限，串行执行。无设备查询/操作。
- 现有完整App静态复核PASS：platform2，94,560生成函数，指定HLE注册对象与函数表在链接图中，系统动态依赖边界正常；codesign --verify --deep --strict PASS。build/offline-touch-regression-20261029/app-{link.json,link.log,signature.log}。未重新构建App；来源仍为0d4c24f产物，来源候选层尚未接App。
- 当前可继续的无设备工作：完成显式native消息身份经Peek/Get/Dispatch传递（含重复peek、过滤、未知覆盖、MSG复制/编辑失效）；再接生成函数入口与真实Resume生命周期。不能用候选层通过替代生产上下文命令验收。跨边界原子故障仍按REMAINING_FAULT_PATHS.md暂挂，禁止原样重复已知SIGBUS诊断。


## 2026-10-29 无真机：嵌套分发来源候选层

- TouchDispatchProvenance 为同队列/同线程显式上下文；未知嵌套输入必须以 token=0 遮蔽外层，返回或同步 C++ 异常后恢复；禁止复制/移动作用域。24项 O2/LTO+ASan/UBSan 检查通过，含相同输入载荷下的触摸/物理/触摸入队顺序，TQP1–9 全部 KILLED。iPhoneOS arm64 iOS15 O2 编译通过。
- build/touch-dispatch-{red,green-final,mutation-final}.log 保存证据。第一次变异启动被16线程上限停止（20线程），未计通过；测试链接器改用 Xcode ld_classic，保留 O2/LTO，最终串行门禁11.58s、峰值9总线程。此选项仅测试程序，未改变正式 App 链接器。
- 只证明同步 C++ 生命周期候选层；未接SDL/Win32消息与生成函数入口，不证明GuestResume完整路径或自动采集/攻击。当前 GuestResume 用 C++ throw/Resume 循环实现，但本测试没有调用实际 Resume。生产App未改动、未安装/操作真机。后续需完整消息来源载体及生成函数hook，在实际运行时重验。


## 2026-10-29 无真机：输入队列生命周期与来源候选层

- Mac真实游戏只读三点跟踪28行/11组入出队，6次左右按键1/4交替，观察slot15→0；同槽前4字段一致，第5时间字段全部改写。30.42s/80线程、调试器0退出后主动SIGTERM，非完整对局。原始x86与只读Ghidra确认16槽、有效容量15、满时丢最旧事件。证据host-touch-ring-trace-20261029及TOUCH_TARGET_FINDINGS.md。
- 新TouchQueueProvenance.h为未接App的候选来源侧表：固定容量、未知输入覆盖清理、一次消费、溢出/重置失效；14项O2/LTO+ASan/UBSan主机检查PASS，TQP1–6标准变异6/6KILLED。不能以此标记自动采集/攻击已实现。
- 下一项：把SDL明确轻点token经过实际Win32消息分发传入guest入队，再在消费/嵌套回调期间绑定；需要真实生成代码hook与有序来源链测试。原子跨边界/优化异常仍未修复。生产App沿用既有签名产物，本轮未操作真机。


## 2026-10-29 无真机：原始左右键实际到达游戏

- 新button诊断记录原版6F3983E0入口，按400500C8类读取+14键掩码及+24/+28坐标，不混入悬停目标。Mac完整游戏12条严格交替1/4，单guest线程、零错误、无hover字段；44.99s/80线程、debug0、诊断后主动SIGTERM，非完整对局。
- 43检查PASS，RB1–3与此前32变异共35/35 KILLED。实际输入消费栈不在WndProc期间；后续需正确追踪原版guest事件队列及新的picker结果，不能用临时标记或旧hover转换命令。见TOUCH_TARGET_FINDINGS.md，原始证据host-touch-raw-buttons-verified-20261029。
- 生产App/runtime没有改变，沿用0d4c24f已编译/链接/签名产物；本轮未操作设备。上下文自动命令、跨边界原子协议和整体优化异常仍未完成。


## 2026-10-29 无真机：点击诊断布局修正

- 新click只读入口记录active/normal模式；第一次Mac左右点击实验只捕获4个右键样本，55s调试超时，已清理。不能据此宣称左键丢失或功能通过。
- 原始x86独立反汇编确认1A0065目标+38，先前共享+30的诊断假设错误；已修正并以不同有效对象回归，red失败/green39检查通过，标准32/32变异KILLED。生产App/runtime不变。证据及限制见TOUCH_TARGET_FINDINGS.md最新节。
- 新Mac定点采样4条1A0066及调用栈；构造代码表明是悬停进入/离开，不能作为左键选择已确认。详见TOUCH_TARGET_FINDINGS.md。
- 只读Ghidra6.46s/29线程完成；不重跑提升或放宽结构校验。当前仍需验证guest原始左键目标路径、触控来源有序传递与跨边界原子协议，均不是只等待真机的问题。


## 2026-10-29 无真机：整合回归检查点

- 生产提交0d4c24f。19项触控/偏好/导入事务/音频/签名/构建配置/看门狗主机测试，以及6项审计/输入绑定/故障报告/主机StormLib/目标采样/资格采样测试通过，共25项。逐项退出码见build/no-device-regression-20261029.json及no-device-extra-regression.json；首批清单误含test_ios_game_import_ui.py，无--simulator参数退出2，未执行、不算通过。未为此操作其他项目正在使用的模拟器。
- 实际生产BC解码器另以-O2 -fsanitize=address,undefined -fno-sanitize-recover=all通过同一手算像素及边界测试；build/bc-decode-sanitized.log。这是CPU主机结果。
- Mac目标在build/macos-baseline完整构建PASS，1.82s/4峰值线程；共享gfx库已刷新，未启动这次游戏。此前误用上游示例build/main路径因目录不存在退出1，最终正确缓存构建见build/macos-bc-fallback-build-final.log；保留首次日志，不重新配置项目。
- 轻点来源边界复核：Msg/Post/PutMsg仅传标准28字节数据，DispatchMessageA只以原四个参数调用WndProc。当前没有可靠的guest消费方来源协议，不得以坐标/时间猜测或扩展guest MSG实现。原版6F398646调用picker后构造1A0064/65事件是下一条值得验证的路径；仅静态线索，尚未证明左键目标可直接转成命令。
- 当前没有本轮构建或测试后台进程；用户两项既有修改保留。本轮未查询或操作物理设备。恢复入口：当前分支port/ios-native，App build/ios-game/ReFrozenIOS.app，身份build/ios-bc-fallback-artifact.json。无需真机的核心开发尚未全部完成：统一原子协议/优化异常和guest触控命令来源与资格链路仍需实施，不能把它们归为仅等设备验收。

## 2026-10-29 无真机：BC压缩纹理兼容回退

- 新增0040补丁：采样纹理在设备不支持对应BC1/2/3格式时CPU解码到BGRA8；支持时保留原压缩上传。覆盖DXT1–5、mip及立方体；DXT2/4保持存储的预乘通道。压缩渲染目标不转格式，避免管线格式不匹配。没有更换SDL或依赖版本。
- 手算像素/透明度/两种alpha插值/奇数边缘/输入pitch/输出容量测试，以及提取实际GPU创建和更新方法的记录接收器测试，均在-O2/LTO通过。后者不执行GPU绘制。IOS-BCF1–6标准变异6/6 KILLED；固定基线全部40补丁顺序重放成功，两个受影响生产文件逐字节一致。
- 完整App构建3.58s、峰值24 session线程，链接94560生成函数及注册对象、iPhoneOS platform2通过，原有profile签名及严格验签通过。仍有既有FFmpeg重复静态库链接警告，未影响链接。证据build/bc-{decode-green,upload-green,all-patch-replay}.log、build/bc-fallback-mutation-final.log、build/ios-bc-fallback-{build.log,link-report.json,sign.log,artifact.json}。
- 复现：`/opt/homebrew/bin/python3 -I tests/test_ios_bc_decode.py`、`tests/test_ios_bc_upload.py`、`tests/ios/bc_fallback_mutation_gate.py`；完整构建`/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 64 cmake --build build/ios-game --target ReFrozenIOS --parallel 2`，随后按既有verify_game_app.py/sign_probe.py流程。
- 没有操作设备；实际不支持BC的iOS设备画面、性能和内存开销仍待验证。上传接口只提供指针与pitch，无法证明调用者源缓冲长度；解码器检验格式、尺寸、行距和目的容量。上下文命令与统一原子协议仍未解决，不能标记所有无真机开发已完成。

## 2026-10-29 无真机：触控配置跨进程持久化

- 新测试提取实际save、初始化读取、validatePreferences和resetSettings方法，使用独立真实NSUserDefaults suite；两个独立进程分别写入和读取。O2/LTO，外部10s/8线程看门狗，位置、隐藏、语言、左右手、尺寸/透明度、人类主题、绑定/组显示、恢复后再编辑及重置保存均PASS。没有替换Foundation存储，也没有UIKit/设备操作。
- IOS-PS1/PS2标准变异2/2 KILLED，分别检测保存丢失和版本键错配。既有偏好校验及中英文测试回归PASS。证据build/touch-persistence-{green,mutation,validation-regression,language-regression}.log；复现 /opt/homebrew/bin/python3 -I tests/test_ios_touch_persistence.py 与 tests/ios/touch_persistence_mutation_gate.py。
- 本项仅增加测试和修正状态记录，生产App仍为3217e83的已编译/已链接/已签名产物，未安装/启动。恢复目录分页、日期及居中滚动面板已在1982f3f实现，旧历史“最多20项待改善”已过期，保留历史但不得再作为待开发项。
- 无真机核心待办仍为上下文轻点命令接入、跨边界原子/优化异常修复；持久化通过不代表真实触控或完整对局通过。


## 2026-10-29 无真机：真实对象命令资格结果

- 原版6F420DC0入口/返回只读采样已实现，16检查PASS，新QA1–4+原PK1–7标准11/11 KILLED；target33检查回归PASS。build/touch-qualification-final-*。
- Mac Human BootyBay正常F8及右键：同一选择容器/玩家0/smart D0003，友军hpea和基地htow返回DC，金矿ngol和树LTlt返回0；4记录/1guest线程/零错误，29.15s/80峰值线程，调试器0退出后主动SIGTERM游戏。game/attempts/host-touch-qualification-targets-20261029/，原始源码哈希一致；不算正常结算。
- 首次采样被runtime SIGUSR2截停且无资格样本；修正调试器信号传递后完成control和targets两次不同目标验证。独立原指令确认非零资格可能退回地面命令，详见TOUCH_TARGET_FINDINGS.md。不能把任意非零结果当可发对象命令。
- 本项仅修改诊断脚本/测试，iOS App沿用3217e83已链接/签名产物；未操作真机。下一步仍需在guest线程接入当前坐标目标和原版资格，覆盖友军选择/HUD/技能模式；优化跨边界原子问题仍未解决。


## 2026-10-29 无真机：完成轻点输入来源前置层

- Gesture仅在单指完整轻点结束后标记tap；框选、拖动释放、取消、多指路径不标记。原生SDL使用clicks=1/0保留区别，未接入自动采集/攻击转换。
- 实际生产ObjC++发事件方法以-O2/-flto在Mac Foundation运行PASS；纯模型同配置PASS；固定SDL3.4.18和提取的真实HLE处理器-O2链测试PASS，确认0/1均为普通Win32按下/抬起、坐标不变，外接鼠标双击不变。日志build/touch-tap-origin-{bridge-final,chain}.log。
- 新IOS-TO1–3变异3/3 KILLED，既有TC1–9/TP1–2共11/11 KILLED；build/touch-tap-origin-{final-mutation,prior-mutation}.log。新测试统一使用固定SDL3.4.18头文件。
- 完整iPhoneOS App重新编译/链接PASS，3.06s/23峰值线程；94560生成函数、HLE注册对象及iOS平台2检查PASS；既有授权profile签名及严格验签PASS。build/ios-touch-tap-origin-{build.log,link-report.json,sign-final.log}。第一次签名命令误将嵌入profile作为复制源产生SameFileError，已改用原始profile，不改签名脚本掩盖失败。
- 本轮没有查询、安装或操作真机；新版App未启动/未验菜单。原子跨边界优化异常、上下文自动命令、完整对局依旧未完成。产物身份build/ios-touch-tap-origin-artifact.json绑定3217e83与最终签名后SHA256；compile_commands不含该ObjC++项，实际编译参数取Ninja对应对象命令，确认-O2/无LTO。


## 2026-10-29 无真机：诊断重装与对象命令 ABI

- 目标sampler重装先禁用旧断点再重置计数；red复现重复回调风险，green33检查PASS，TD1–4/TS1–7/TR1–6标准17/17 KILLED；picker11检查PASS。日志build/touch-target-reinstall-*。只改变诊断工具，完整App无需重建。
- 原始x86独立反汇编确认6F381F30对button4调用6F381060；对象资格6F420DC0/6F4212D0需要ECX选择容器和四个栈参数，ret10。不得按Ghidra误推省略ECX或参数。只读分析7.27s/37线程，详见TOUCH_TARGET_FINDINGS.md。
- 尚未实现上下文自动采集/攻击；优化异常整体门禁依旧未通过。没有真机查询/操作，没有新增游戏运行或对局验收。原有用户测试文件及脚本保留。


## 2026-10-29 无真机：正常右键实际分发路径

- Mac真实普通右键确认1A0064→6F381F30→6F381060，对象分支6F37C660；先前候选1A0065没有命中，50s诊断超时已保留且进程清理。新证据改变下一步路线，详见TOUCH_TARGET_FINDINGS.md。
- 新dispatch只读采样按事件类型读取字段；实际12样本/单guest线程/零错误，28.86s/79线程，四次button4+ngol目标；坐标是world float，不能套用屏幕归一化坐标。game/attempts/host-touch-dispatch-typed-20261029/与当前source hash一致。
- 32检查PASS，TD1–3及TS/TR原有13项标准变异16/16 KILLED；picker11检查回归PASS。未接生产自动命令、App不变、无设备操作；下一步6F420DC0/6F4212D0资格及有序接入。

## 2026-10-29 无真机：触控回归与命令路径收窄

- 修复诊断器重复安装丢失旧断点句柄的问题；red明确失败、green11检查通过，PK1–7标准变异7/7 KILLED。七组离线触控测试全部exit0，日志build/offline-touch-final-regression.{json,log}。
- 只读原版路径收窄至6F37AC00→6F420C10/6F339DD0；资格集合及下游分发还需独立原指令和正常右键实测确认，未按Ghidra猜测参数接入生产。详见TOUCH_TARGET_FINDINGS.md新节。
- App产物仍为d19f16f，未重编/安装/操作真机。自动采集/攻击及优化异常整体门禁仍未完成；不宣称所有无真机工作已经完成。

## 2026-10-29 无真机：原版拾取入口/返回

- 新增只读picker入口/返回诊断，查询结果在调用方清理前读取；不调用guest、不写内存。10检查及PK1–6标准变异6/6 KILLED；显式关闭返回断点解决首次采样重入误触发，保留原失败日志。
- 最终Mac真实12返回/单线程/零错误，30.71s/峰值78 combined线程；同金矿坐标不同flags返回1或2，不能任意挑查询参数。当前工具hash与receipt一致。query+08仅原始field_08，旧reference_index命名不成立。
- 证据host-touch-picker-fixed-20261029、build/touch-picker-*；自动采集/攻击仍未接入；完整App/runtime未改，无真机操作。下一步原版参数/命令资格及guest线程有序接入。

## 2026-10-29 无真机：当前Mac正常菜单冷读档

- 新存档off29b经正常保存、结束原进程、新进程菜单Load，真实地图恢复并采金560→680；存档哈希前后相同。主动Quit Mission出现结算页并可返回单人菜单，不能当完整胜负对局。
- Save110.12s/35线程，Load150.26s/36线程；外层exit0，游戏由诊断期限SIGTERM(-15)停止，进程均结束。原始输入/截图/日志和复现命令见SAVELOAD_FINDINGS.md。
- 直接-loadfile存档黑屏是另一入口的未决问题；普通UI加载成功。Mac FAULTABLE_MEMORY=OFF，不能清除iOS优化异常门禁；App产物未改，无设备操作。

## 2026-10-29 无真机：目标归属和已初始化盟友关系

- 独立原指令核对6F41B420返回[player+38]，IsUnitAlly再加38；引用表解析包含高位分表、slot清高位、FFFFFFFE槽标签和代次检查。诊断代码拒绝空指针/越界，只读已初始化数据，不调用lazy guest accessor。原始反汇编均留本地，详见TOUCH_TARGET_FINDINGS.md。
- sampler新增relations阶段；29检查PASS，TS1–7/TR1–6标准变异14/14 KILLED。Mac真实BootyBay采样12条/单guest线程/零错误，mask8001，ngol金矿owner15且盟友位为true；再次证明资源分类不能只按敌我。30.72s/峰值84线程，主动SIGTERM结束，不是正常对局结算。
- 产物game/attempts/host-touch-relations-20261029/绑定实际sampler hash；App/runtime未变，不需重编。自动采集/攻击及优化原子门禁仍未通过；本轮无真机操作。

## 2026-10-29 无真机：世界事件真实命中时序

- 新增只读world阶段采样，精确挂6F39C010入口，记录guest坐标原始float32位、frame原字段及目标身份；保留12样本/32命中、错误即停，不调用或写guest。13项主机回归PASS，标准TS1–7变异7/7 KILLED。
- Mac完整游戏最终采样12条/单guest线程/零错误，32.67s/峰值80 combined线程；hash绑定当前工具。先出现(.47,.415)+空目标，下一次世界更新入口才有同坐标+ngol金矿，直接证实入口引用会落后于坐标。证据game/attempts/host-touch-world-identity-20261029/；不是正常退出/完整对局。
- 更正frame+240为未定性原始辅助字段，实际出现指针形态值，不能称为类型枚举；world参数+08同样不套用选择事件类型。TOUCH_TARGET_FINDINGS.md保留旧命名原始证据及更正。自动采集/攻击尚未实现，下一步需要guest线程同步命中/分发方案；复杂picker有全局scratch和引用状态，不能直接在UIKit调用。没有真机操作或App源码变化。


## 2026-10-29 无真机：目标事件与坐标拾取边界

- Mac完整游戏只读复验12样本全部event+8=1a0066，单guest线程、零读取错误；34.20s/峰值83 combined线程，调试器正常detach后主动SIGTERM，不是完整对局/正常退出。game/attempts/host-touch-event-kind-20261029/绑定实际工具hash。
- sampler新增事件类型字段；red明确event-discriminator失败，green9检查通过，标准TS1–4变异4/4 KILLED。没有改变游戏runtime/生成代码，无需重编既有App。
- 真实栈证明悬停由世界更新产生，不能以WM_MOUSEMOVE同步派发完成推断目标已刷新。原字节独立反汇编/生成代码证实世界事件使用float32坐标，6F397900为ECX世界frame+5栈参数/ret14的拾取候选；坐标范围、query输出所有权和guest线程接入尚未证明，未添加猜测性自动右键。详见TOUCH_TARGET_FINDINGS.md。未操作真机。


## 2026-10-29 无真机：选择状态完整字边界

- 修正只读localSelectionCount两处指针上限：32位guest中完整4字节读取最大起点fffffffc，故player+34上限ffffffc8、selection+10上限ffffffec。旧上限分别多放行3字节；错误范围不再尝试字段读取，而是返回未知状态，不触发无选择镜头模式。实际EvalGuestExpr还有独立读取保护，本项不宣称已观察到真机越界崩溃。
- O2主机red明确FAIL player-word-wrap，green通过六项非法边界/两个合法末端及原有mode/selection/handler检查。标准IOS-TSB1/2变异2/2 KILLED。日志build/touch-selection-bounds-{red,green,mutation}.log；用户原有修改保留，无真机操作。


- 完整App增量编译/链接PASS：4 worker上限、2.43s、峰值23 session线程；platform2、94560函数及静态HLE保留，现有合法Extended VA profile签名/严格验签PASS。build/ios-selection-bounds-artifact.json绑定d19f16f及二进制SHA。原有UIKit弃用/重复静态库警告保留，无新增错误。触控模型回归PASS。

## 2026-10-29 无真机：主机StormLib查找及worker定性

- 实际map_check/native_install导入失败：仅kit/Homebrew路径，漏查已有tools/macos-stormlib/lib/libstorm.dylib。新增纯路径解析器，顺序kit→本项目macOS前缀→Homebrew，只接受文件，缺失列出路径；不查iOS库。两个Mac打包脚本同步包含helper。未修改依赖版本或资源。
- 回归10项PASS：解析优先级/目录排除/错误诊断、真实主机安装工具--help、最小kit复制+真实库加载--help、两个打包脚本helper/syntax；HS1–3标准变异3/3 KILLED。build/host-stormlib-{red,green,mutation}.log。没有完整kit生成或重新安装游戏。
- 固定隔离副本War3Patch.mpq只读提取Scripts/common.j成功，hash见build/touch-target-common-identity.json；UNIT_TYPE_PEON=16。原始PE跳转表6F3C7FB4索引16→6F3C7FA5，助手6F3B2EB0的9项flag/enum表中16→0x10，再与unit+248相与，生成代码一致。这证明原生worker分类位；尚不证明可对任意资源采集，未接入自动命令。
- 目标事件6F383360读取event+8，0x1a0066→6F37AEC0、0x1a0067→6F37B2E0；原字节/独立反汇编/生成代码及只读Ghidra一致。当前没有安全的坐标命中及顺序交付实现。Ghidra两次JDK路径选择失败保留原日志，使用既有tools/jdk25/jdk-25.0.5+8/Contents/Home后正常5.08s/4.13s、峰值29线程；未升级工具。

## 2026-10-29 无真机：当前Mac运行及真实目标采样

- Mac完整程序由4b7aa81源码/当前runtime重建链接；实际Apple Clang21.0.0 (clang-2100.1.1.101)、242生成TU均O2且无LTO。生成代码及输入seal未变化；本次不是FAULTABLE_MEMORY=ON异常验收。正常无调试运行90.19s，真实Human地图、单位/HUD及原版右键采金500→560已检查截图；没有正常退出/完整对局结论。game/attempts/host-current-linked-20261029/identity.json绑定二进制/命令/生成seal/runtime差异hash。
- 独立父进程持有游戏、同步LLDB continue后，只读采样真实生成6F37AEC0：12条/6组目标进入离开，均在同一guest线程，mode/active/normal一致。进入前retained为空、随后离开前指向相同event+30对象；观察到ngol金矿和hpea农民。它是事件驱动悬停引用，不能直接当成UIKit安全实时命中测试。详见TOUCH_TARGET_FINDINGS.md。
- scripts/ios/touch_target_sample.py读取实际已加载g_guest_base符号，跳过未定义动态导入；不写目标内存、不求值表达式、不调用guest。最多12样本/32hits，读取或输出错误停止目标。合成测试8项PASS，标准TS1–3变异3/3 KILLED；真实工具复验33.54s、峰值82线程（游戏+LLDB+debugserver合计，专用上限96）。所有子进程结束，未操作真机。
- 第一轮附加时root游戏短暂由debugserver持有，旧父进程waitpid/cleanup与调试附加不兼容的解释仍为HYPOTHESIS；不得把exit0当作游戏正常退出。换独立父进程、附加期间不轮询被调试game的退出状态后，不再提前终止。第二轮符号读取失败已确定命中未定义导入，工具已修复。前述原始失败日志保留。
- iOS App仍对应1525037，hash未变；本轮复核严格签名、platform2/94560函数及注册器依赖检查PASS（build/ios-current-resume-{sign.log,link-report.json}）。新Mac结果不归为iOS启动/可玩。上下文自动采集/攻击及跨边界统一原子协议仍未完成。

## 2026-10-29 无真机：构建看门狗完整session

- 现场发现Ninja为编译器创建不同PGID，旧脚本仅计cmake组，239s中报告peak2属于漏算；主动SIGINT只停本项目Ninja后，已确认没有残留编译器。
- 按Popen新建POSIX session统计子进程，发信号前重新核对session；超时、线程超限、主进程正常退出、监测错误均执行清理。子进程忽略TERM时3秒后KILL。主动setsid脱离的daemon不在受信任构建runner的契约内。
- 小负载原复现出现4处FAIL；修复后三条路径清理与无关session保留通过。NaN/Inf/非正超时在启动前拒绝。标准WD1–3变异3/3 KILLED，scratch源码恢复身份已核对。没有高线程/内存耗尽实验。
- Mac完整缓存续建4 worker、1800s/64线程上限，日志build/macos-current-build-session.log；本段记录时尚在运行，不标成功。

## 2026-10-29 无真机：命名原生函数识别

- 固定game.dll的8个JASS函数已由字符串、注册引用和独立原始指令交叉定位，详见TOUCH_TARGET_FINDINGS.md。单位/可破坏物转换类型已获得命名链条佐证。
- 敌对关系并非owner不等；资源数量也不是直接单位字段。未据此添加猜测性自动右键。目标引用寿命、命中测试、采集资格及事件顺序仍需推进，可用Mac继续定位。
- 本轮只读Ghidra120s/96线程上限、maxcpu1/2GiB；实际4.04s/峰值29JVM线程。没有真机查询或操作。

## 2026-10-29 无真机：单指镜头模式保护

- 仅在普通选择模式且无选择单位时启用单指镜头；非选择模式、空/无效/变化状态均交给原游戏输入。既有HUD、显式命令和框选排除保持；双指/缩放不改。固定126a原指令证实CGameUI+214为堆对象指针、+1B4为活动模式，未调用guest函数或新增自动命令。
- O2主机测试先FAIL other-mode，修复后PASS；覆盖读取失败、指针变化、地址溢出及原选择计数。实际handler接线检查、标准TM1–4变异4/4 KILLED，normal/scratch hash不变/恢复；build/touch-mode-{red.log,green.log,mutation.log}。新test driver也使既有选择计数测试进入该回归路径。
- 全App一worker增量build/link PASS，2.41s、峰值2线程；platform2、94560函数及HLE保留、严格签名PASS。build/ios-touch-mode-{build.log,link-report.json,sign.log,artifact.json}。未安装/启动/验收真机手势。
- 目标识别新证据及排除候选记TOUCH_TARGET_FINDINGS.md；资源/敌我/worker可采集判定仍未完成。优化原子门禁未解除。

## 2026-10-29 无真机：已验证数据直接开始

- 显式打开导入页时传入既有完整校验结果；已验证活动数据无需重复导入即可开始。API默认false，未验证输入仍禁用；返回Entry后的完整校验保持不变。
- 真实UIKit合成测试先复现FAIL initial-verified-entry（build/import-existing-semantic-red.log），修复后baseline PASS；GUI1/GUI2/GUI3/RC4标准变异4/4 KILLED，均为命名失败而非超时：build/import-existing-mutation.log。
- 完整iPhoneOS增量编译/链接PASS，2.54s、峰值2线程；platform2、94560生成函数及所列HLE模块保留，严格签名PASS。证据build/ios-import-existing-{build.log,link-report.json,sign.log,artifact.json}。本轮未安装或启动真机，不代表可玩。

## 2026-10-29 无真机：失败重试保留开始入口

- 复现成功导入后，再导入错误目录导致Start永久禁用；原目录虽未变，但用户被困在恢复页。现捕获尝试前的可用状态，失败或协调拒绝时恢复按钮；缺失/未验证状态仍禁用，成功仍由事务决定。Entry返回后完整校验保持不变，不以UI状态代替资源门禁。
- 真实UIKit合成测试red明确FAIL failed-retry-preserves-start；green中英文iPad模拟器通过，验证成功→错误重试→活动数据完整hash仍匹配、旧存档保留、Start正常返回。无Files picker及真机操作。
- 标准GUI2/GUI1/RC4变异3/3 KILLED，分别命中失败重试、同步主线程交付、恢复翻页；build/import-retry-mutation.log与identity.json。完整iPhoneOS增量编译/链接2.15s、峰值2线程；platform2/94560函数及HLE注册器检查和严格验签PASS：build/ios-import-retry-{build.log,link-report.json,sign.log,artifact.json}。本轮App未安装/启动。

## 2026-10-29 无真机：保留目录恢复分页

- 取消静默20项上限；按最近修改时间排序，每页12项，显示本地日期和完整目录标识。排除符号链接及非常规目录；读取错误明确反馈，恢复仍走完整新副本校验事务，不删除数据。
- 启动前同步RunLoop下，UIAlertController分页转场回调两次不同配置均不推进（diag/noanimation日志保留）；改为居中滚动面板直接翻页，底部上一页/下一页/取消始终可见。
- O2 Foundation合成25目录测试PASS；RC1–3标准变异3/3 KILLED。真实UIKit中英文iPad及英文iPhone模拟器PASS，三页导航、取消、导入、旧存档保留与Start同步返回检查通过；恢复面板居中、不溢出、底栏48pt以上，截图人工检查。标准GUI1/RC4变异2/2 KILLED，normal/scratch身份恢复。证据build/import-recovery-{final-zh,final-en,final-phone}/及build/import-recovery-*-mutation-final.log。
- 完整iPhoneOS App增量编译/链接PASS，单worker、2.91s、峰值2线程；platform2、94,560函数及静态HLE保留；官方既有Extended VA profile刷新签名并严格验签PASS。证据build/ios-recovery-{game-build.log,link-report.json,sign.log,artifact.json}。本轮未安装、未启动真机，不代表游戏可玩。
- 仍需推进上下文目标识别与跨边界统一原子协议；Files提供商/真机生命周期未验证。历史记录保留原时间状态，不将旧失败视作当前失败。

## 2026-10-29 无真机：构建缓存保护

- 原生资源恢复页提交c06c6eb；完整App身份已保存build/ios-import-ui-artifact.json，二进制对应此提交，严格验签通过。本轮没有真机操作。
- 修复build_game.sh无参数重配时将当前ios-126a-atomic/FAULTABLE_MEMORY=ON覆盖成旧目录/OFF的问题。现在先读取现有CMakeCache，显式冲突或不完整缓存在stamp/configure之前拒绝；新缓存默认atomic/ON。此变更不代表异常门禁通过。
- 配置解析6项主机检查通过；标准IOS-BC1/BC2变异2/2 KILLED，normal/scratch恢复确认。旧KILLED-OTHER日志保留，最终证据build/ios-build-settings-mutation-final.log。bash -n通过；实际缓存只读解析为ios-126a-atomic和ON；未为测试重配真实缓存。
- 项目自建测试模拟器已关闭；未停止其他项目进程。下一项：继续跨16字节原子协议/上下文目标识别。用户两项原有修改保留。

## 2026-10-29 无真机：原生资源恢复页接入完整App

- Entry保留host preflight/固定manifest门禁；缺失或不匹配数据进入中英文恢复页，Files选文件夹→security scope/NSFileCoordinator→后台单worker完整导入事务。成功后才启用开始，返回同步guest路径前再次校验。可用REFROZEN_IMPORT_DATA显式进入恢复页；正常已匹配输入直接启动。
- 进度/取消/重试、保留目录恢复入口、地图hash JSON回执已接入；后台到期取消并释放assertion，不做自动删除。恢复目录可能含未完成副本，恢复一律新候选复制及重新校验。保留目录列表当前最多20项，日期标签/分页尚待改善。
- 真实UIKit合成测试：iPad Air13 M4 simulator中/英通过，iPhone17 simulator英文通过；地图复制、旧存档保留、Start handler与同步恢复、居中/无重叠/44pt目标检查。窄屏隐藏无效取消按钮，简化状态文案。均不是物理设备或真实游戏验收；Files picker/provider权限路径未自动操作。
- 暴露并修复主队列重入死锁：原dispatch-main完成块被同步恢复循环阻挡，改CFRunLoopPerformBlock主线程交付；标准IOS-GUI1通过显式FAIL捕获旧实现，不以timeout充当kill。日志build/game-import-ui-mutation-final.log。资源GD/GI/GP/GT/GM回归19/19 KILLED。
- 完整iPhoneOS App已增量编译/链接/严格签名，生成函数94560与HLE注册器保留、GameImportUI.mm.o在linkmap；实际Entry/UI命令O2、无LTO，记录build/ios-import-ui-compile-flags.json。产物身份build/ios-import-ui-artifact.json；本轮未安装/启动真实游戏。
- 继续工作：优化跨16字节原子/故障正确性、上下文采集/攻击目标识别；资源导入还需真机Files提供商/生命周期及同版本游戏启动验收。原有两项用户修改保留；本轮无后台游戏/构建留下运行，项目测试模拟器完成后关闭。

## 2026-10-29 无真机：完整资源导入事务及地图复制

- 新GameDataMaps.h：只复制Maps下w3m/w3x，保留子目录和SHA256；拒绝symlink/非常规文件，深度8、总条目4096、相对路径1024bytes及共享字节预算硬限制。其他文件跳过，缺Maps允许；不宣称地图兼容性通过。
- 新GameDataTransaction.h：复制核心→复制地图→最后取消边界→校验并原子激活Documents/Game；statvfs预留空间估算/溢出保护，实际IO失败仍返回失败；旧目录整体留在私有candidate。取消边界之后最终校验/rename需完成并报告实际结果。
- 11项O2合成事务测试PASS，19/19标准变异KILLED，normal/scratch身份全部恢复；iPhoneOS arm64/iOS16/O2编译PASS。日志build/game-data-transaction-{red,green,mutation,ios}.log。
- 尚未接App/Files UI；本次完整App产物身份不变（7593670）。下一步：实现guest启动前主线程导入控制器，后台串行复制/协调与取消、重试、备份入口；完整构建签名后仍不操作真机。

## 2026-10-29 无真机：私有核心复制准备层

- 新 GameDataPrepare.h：固定15输入、只读源、私有独占候选目录、64KiB缓冲、短写/EINTR、取消/进度、调用者字节预算、真实写入错误传播、逐文件fsync和复制后完整hash校验。失败不调用激活，不触碰活动Game；不删除不合并，失败候选保留，重试需新名字。
- 8项合成测试PASS，含真实RLIMIT_FSIZE写失败、错误版本、符号链接、路径逃逸、取消、容量限制和原文件内容/mtime不变。iPhoneOS arm64/O2编译PASS。标准资源GD/GI/GP共14/14 KILLED；首轮无效注入导致SURVIVED保留原日志，修正后全部通过。证据build/game-data-prepare-{red,green,ios}.log与build/game-data-prepare-mutation-final.log。
- 尚未接入App。字节预算不是可用磁盘预留；尚未实现可选Maps、Files安全作用域/协调、进度取消UI和备份恢复入口。最终hash阶段暂不能中断。完整App仍是7593670源码对应已签名产物，本次新头文件不在App调用链。
- 本轮没有查询或操作真机。下一可执行工作：将准备/激活连接到guest启动前的Files导入控制器，明确后台单worker与UIKit主线程边界；继续优化原子问题和上下文目标识别。原有两项用户修改保留。

## 2026-10-29 无真机：可靠导入事务核心

- 新GameDataImport.h：完整校验私有准备目录之后才使用Darwin原子rename；首次RENAME_EXCL，替换RENAME_SWAP；旧目录含存档/地图完整保留在准备位置，无删除及非原子回退。允许App私有准备父目录与Documents活动父目录分离，同一文件系统。只在guest启动前、无并发写者时调用。
- ValidateGameData增加受控directory fd参数，默认AT_FDCWD维持原入口；导入以持有的父目录fd验证相对leaf，拒绝路径逃逸/符号链接及候选目录替换。并不宣称防御调用者违反无写者前提或断电持久性。
- 9项合成导入测试PASS，含真实EACCES失败后原目录保持、错误版本/缺文件不激活、私有到Documents原子替换和完整旧存档保留；资源7测试回归PASS；标准GD/GI共10/10变异KILLED，源码身份恢复确认。iPhoneOS26.5/arm64/O2编译通过，完整App因校验头调整增量编译/链接PASS（build/ios-game-import-core-build.log）。
- 当前仅事务核心完成，尚未接入实际App；私有复制、空间/取消/进度、Files安全作用域与重试UI仍须实现。设计与明确范围见GAME_DATA_IMPORT.md，不把跨编译当导入界面完成。已刷新签名并严格验签PASS；build/ios-import-core-artifact.json绑定7593670和当前二进制哈希，link报告94,560函数；未安装/启动本轮产物。


## 2026-10-29 无真机：完整 App 资源校验收尾

- Entry 启动校验改用独立只读校验器：固定15项完整清单/小写SHA256、逐级openat与NOFOLLOW、常规文件类型、分块读取、区分缺失/版本/路径/读取错误；保留host preflight门禁。Foundation适配保留字符串字节长度，拒绝NUL截断、非法Unicode和错误类型。没有修改用户游戏文件，也未实现事务式Files导入。
- 合成资源7项测试及实际Foundation入口测试PASS；标准变异5/5 KILLED，源码恢复哈希确认；此前GD5误读正常源码导致SURVIVED的日志保留，已修正测试隔离后重验。`reference/TEST_COVERAGE.md`记录命令入口及证据。
- 完整iPhoneOS增量构建/链接PASS：`build/ios-game-data-final-build.log`（1worker，峰值2线程）；`verify_game_app.py`报告iPhoneOS平台2、94,560生成函数及必需静态注册对象，`build/ios-game-data-final-link-report.json`。参数和输入stamp回归PASS。编译/链接已验证，当前版本未安装、未启动、未验证可玩；签名将在最终产物上刷新。
- 触控指南已纠正：自动种族主题、独立文字条不显示快捷键、外接键盘隐藏、当前镜头手势和待实现的上下文自动采集/攻击。模型通过不等于真机视觉或手势通过。
- 本轮不操作或查询Air；继续保留原有TouchHeroAcceptanceTests.swift与run_player_sequence.py未提交改动。优化原子跨16字节问题仍未解决，后续独立推进，不用资源门禁掩盖。

## 2026-10-29 无真机：触控偏好恢复与变异门禁

- 实际修复 validatePreferences：已知动作/分组/键绑定白名单、嵌套可变字典重建、数值/非有限值/坐标范围校验、非法语言回退、非法手动种族回退自动。正常自定义布局、显隐、绑定及中英文均保留；只处理本项目偏好，不改游戏数据。
- 新测试 `tests/test_ios_touch_preferences_validation.py` 直接编译实际方法及实际动作表：旧实现 RED、新实现 GREEN；原 `test_ios_touch_preferences.py` 和触控模型测试 PASS。
- 发现 TC1/TC3/TC6 变异替换字符串过期（INVALID3），已按当前实现更新，并增加 TP1/TP2；最终标准协调器11/11 KILLED，源码及隔离副本恢复哈希确认。证据 `build/touch-controls-mutation-validated.log` 和 `reference/TEST_COVERAGE.md`。
- 完整 iPhoneOS 增量构建/链接 PASS，1worker、峰值2线程，`build/ios-preferences-validation-build.log`。这是主机验证，未安装或运行真机；后续 Entry 资源检查正在独立修改，签名需在最终产物生成后刷新。

## 2026-10-29 无真机开发检查点：语言重置修复

- 本轮遵照用户要求不操作真机；沿 port/ios-native、固定依赖和生成缓存继续，保留原有两项未提交文件。
- 修复“恢复默认外观、布局与按键”意外清除界面语言：保留显式中文/英文；自动语言保持自动。实际 Objective-C 方法经 Foundation 主机测试，先观察旧实现 FAIL，再修复 PASS；全部中文 UI 文案的英文转换（语言选择器自身“中文”除外）同时检查。
- 可复现：`/opt/homebrew/bin/python3 -I tests/test_ios_touch_preferences.py`；`tests/test_ios_touch_controls.py`、`test_ios_touch_chain.py`、`test_ios_touch_pointer.py`、`test_ios_game_arguments.py`、`test_ios_input_stamp.py`、`test_ios_wave_stream.py` 本轮全部 PASS。仅主机验证，不等同真机手势、音频或视觉验收。
- 完整 App 本轮已编译、已链接、已签名；未安装、未启动本轮产物。命令：`/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 64 cmake --build build/ios-game --parallel 1`。日志 `build/ios-touch-preferences-build.log` exit0、峰值2线程。
- `build/ios-touch-preferences-link-report.json` 核实 iPhoneOS platform2、系统依赖、静态注册对象和94,560生成函数。产物 `build/ios-game/ReFrozenIOS.app` 已更新，不能再用旧 atomic-preflight-artifact.json 的二进制哈希描述当前磁盘产物；设备安装仍为上轮版本。
- 沿现有已授权 profile/certificate 重新签名，显式启用该 profile 已授权的 extended-virtual-addressing；严格 deep 验签 PASS，日志 `build/ios-touch-preferences-sign-authorized.log`。首次普通签名命令被脚本正确拒绝并保留日志，没有更改 entitlement 绕过限制。
- 未完成：跨16字节未对齐原子操作的优化 runtime 修复、上下文自动采集/攻击、真实触控缩放和键盘热插拔验收、同构建冷启动存读档、30–60分钟普通对局及指定DotA完整对局。没有把这些记为通过。下一项无需真机任务仍是跨16字节原子故障的有界实现实验，现有最小复现见 REMAINING_FAULT_PATHS.md。

## 2026-10-28 当前验收入口受Air锁屏阻挡

- 当前port/ios-native / b0839b7；最新完整App为0039 runtime候选，已编译/链接/严格签名/安装，build/ios-game-atomic-preflight-artifact.json绑定二进制SHA256。没有后台构建/测试。
- devicectl只读lockState实际返回passcodeRequired=true、unlockedSinceBoot=true，Air CoreDevice C5CA8947-3880-593B-84D6-B57DE642A8FD；build/air-lock-state-20261028T232003.json保存本轮命令结果。此前多轮Locked仍未发生外部状态改变，不重复失败启动或绕过锁屏。
- 恢复条件：用户在指定Air本机解锁并保持屏幕亮起。先再次只读核实锁定状态；可用后用现有devicectl启动已安装App，正常菜单读取r.w3z；先验真实地图新版中英文/种族图标，再正常玩家操作、新版保存、结束进程/独立冷启动/读档继续及30–60分钟普通对局；之后指定DotA完整对局。若自动loadfile未加载save则走原版读档菜单，不以命令exit0替代读档证据。
- 指定DotA地图本机已存在，路径game/ios-input-126a/Maps/Download/DotA v6.78c AI 1.4e.w3x；既有哈希证据可复用，未运行。跨16字节原子操作仍是独立未解决问题，不能将锁屏或资源检查当作其修复；复现、对照、采样、反汇编及后续实现约束见REMAINING_FAULT_PATHS.md。
- 本轮属于无进展后的外部阻塞复核，不将状态追加或既有资源查找算作新验收通过。用户原有两项未提交文件保留。

## 2026-10-28 新完整App已安装；发现16字节边界原子失败

- 完整0039候选已实际安装到指定Air M4，build/ios-game-atomic-preflight-install.log确认成功。仍未取得此候选的启动/地图/完整对局证据，最近启动因Locked拒绝；不以安装代替运行。
- 扩展tests/test_ios_atomic_runtime.py偏移范围，保持16KiB reservation内的8字节读回安全。真实生成inc32、-O2/-flto、完整runtime、mode256（预提交RW，期望零故障）在offset15看门狗超时；build/atomic-cacheline-boundary-red.log及目录保留。目录名cacheline是历史命名，实际观察边界是16字节，不是已测缓存行大小。
- 采样定位f_00401100+164反复进入_sigtramp，反汇编对应ldar w0,[x20]（优化文件地址100001c2c），后续另有casal。权限预检查已经执行，故0039不能解决该硬件对齐约束。SIGBUS类型/码未直接采集，不把采样推断写成已证实信号码。看门狗15秒/32线程、实际峰值2线程，已清理本项目进程。
- 配对控制offset11（同样未对齐但不跨16字节）mode256 PASS，build/atomic-16byte-boundary-control.log，进一步将差异缩小至操作数位置；不代表所有地址/硬件已测。
- 该问题尚未解决：不能用继续重试权限修复、改成普通memcpy、只锁未对齐操作或关闭优化宣称修复；需统一考虑与已对齐/重叠原子及普通访存的并发语义。下一实验是受控的跨16字节/页边界访问实现与统一同步协议。它不阻挡布局、资源及普通地图探索，但在最终正确性验收前仍须解决。

## 2026-10-28 0039 完整iPhoneOS链接和签名通过

- 5bff840之后重查无残留构建进程，I/O已恢复；沿同一缓存降至1 job增量构建完成（exit0，4.63秒、峰值2线程），日志 build/ios-game-atomic-preflight-single-build.log。此前2 jobs恢复构建再次因open()等待而停止，不计成功；采样 build/refrozen-io-recurrence-sample.txt。
- 最终App build/ios-game/ReFrozenIOS.app已通过verify_game_app.py平台/依赖/注册器检查，94,560生成函数保留，新增EnsureUnalignedAtomicAccess符号存在；报告 build/ios-game-atomic-preflight-link-report.json。使用已授权Air profile签名，codesign --verify --deep --strict通过；build/ios-game-atomic-preflight-sign.log。新产物尚未取得启动/地图/对局证据。
- 不宣称修复所有优化SEH；0039仍是未对齐原子同步RW权限和写异常分类修复，Mac432项与aligned112项复用，跨页/并发与真机仍待验证。触控外观沿用34e209a；最近Air启动仍为Locked。

## 2026-10-28 触控重设计续作与构建恢复

- 当前分支 port/ios-native，续作基于 baa8535；触控外观实现仍为34e209a。host触控模型回归再次PASS（峰值1线程），未覆盖真机视觉和键盘热插拔验收。
- 上一轮iOS增量构建因外置APFS open()停滞而中断；已确认并终止残留的本项目cmake/ninja/clang进程。磁盘读取恢复后沿用同一缓存以2 jobs重启，1800秒超时、64线程上限；日志 build/ios-game-atomic-preflight-resume-build.log。旧“正在执行session24330”记录已失效，保留为历史。
- 恢复证据保存在系统盘 $HOME/.cache/refrozen-ios-recovery/20261028-io-checkpoint.json，诊断 /tmp/refrozen-clang-io-sample.txt 与 /tmp/refrozen-volume-diagnostic.log；未做强制卸载、修复或删除。当前没有磁盘损坏结论。
- Air本轮仍被Locked拒绝启动，原始日志 build/refrozen-touch-resume-launch.log；不重复相同条件测试。保留用户原有TouchHeroAcceptanceTests.swift修改与run_player_sequence.py；完整普通对局、DotA、全游戏优化SEH继续未通过。

## 2026-10-28 0039 同步写检查候选正在整合

- 在1b36f20红证据后添加0039，未对齐32/64bit fallback先检查整个操作数的guest RW权限，再执行原有原子算法；不改变已对齐assembly，不移除HLE全局信号门禁。
- Mac候选初验：offset1/3/7 ×8ops ×14modes=336项PASS；offset1 guest READONLY/NOACCESS修复/展开32项PASS；旧aligned112项与CS focused回归PASS。正式可复现 `tests/test_ios_unaligned_atomic.py` 432/432 PASS，runtime前后哈希一致，独立输出 `build/unaligned-atomic-preflight/report.json`。
- 隔离旧头文件负对照仍FAIL，access=0地址20000001；原始 `build/atomic-preflight-red-isolated/inc32-offset1/prototype-lto-1.log`。不覆盖旧/新证据。
- 完整iOS App重编正在执行，日志 `build/ios-game-atomic-preflight-build.log`，工具session24330；2jobs/1800秒外部超时/64线程上限。尚未链接或签名新候选；Air仍安装34e209a外观版本。正式统一矩阵session65178已exit0。其他之前任务已终结。
- 39补丁固定基线重放PASS，`build/patch39-replay-report.json`；Mac有效-O2/thinLTO与iOS-O2/LTOoff参数已从实际命令捕获。跨页原子性、重叠并发、并发VM和全游戏SEH仍未接受。下一步先收取两项运行结果、审计Mach-O和签名，然后Air解锁后实机验证；不宣称完整对局通过。

## 2026-10-28 未对齐原子最小失败已定位

- 分支 `port/ios-native`，本轮在787a2ce后扩展真实提升atomic测试，新增偏移与选择mode；所有生成物继续忽略。旧有未提交TouchHero测试与player sequence脚本保留。
- Air正确启动再次被Locked拒绝，`build/air-goal-resume-launch.log`；完整对局与新版图标真机验收仍未执行。不重复安装、不绕过锁屏。
- offset=1八种操作：提交RW控制全部PASS，GuestResume故障全部FAIL；异常地址20000001正确但access=0，期望RMW写access=1。INC32 continue也失败。证据 `build/atomic-offset1-matrix-report.json`、各operation日志；优化IR在`build/ios-atomic-boundary/inc32-offset1/guest-o2.ll`。这是定位结果，不是修复通过。
- 新夹具全量对齐回归112/112 PASS，含原14modes×8ops；`build/atomic-offset-fixture-aligned-regression.log`、`build/ios-atomic-boundary/host-report.json`。正式runtime未修改；独立测试峰值3线程。
- 暂挂范围：未对齐原子的异常边界/写分类/跨页与重叠语义；不能只用私有锁或直接调用aligned assembly宣称修复。详见REMAINING_FAULT_PATHS.md的新red证据。全游戏SEH继续不通过。
- 当前本轮无后台测试/构建。下一可执行项：设计并验证完整范围的同步写检查与统一原子边界；Air解锁后优先恢复r存档、真实地图外观及主动普通对局。尚无30–60分钟普通局或指定DotA完整局证据。

## 2026-10-28 CriticalSection 第一页覆盖续作

- 触控新版实机外观仍受 Air 锁屏阻挡，最后一次确证日志 `build/touch-redesign-launch-resume.log`；未重复安装或扰动存档。
- 扩展真实提升 CS 夹具布局3/4，覆盖 guest/host 页边界的第一页保护；保留原216项。360项矩阵全部PASS（新增144项第一页保护/修复/展开），runtime执行前后哈希一致；原始日志 `build/hle-critical-section-first-page-verified.log`、结果目录同名去掉.log。仅Mac优化配置的完整runtime/import路径覆盖，不计真机或全游戏通过。
- 首次旧Python语法拒绝；使用 `/opt/homebrew/bin/python3`。随后控制例SIGBUS揭示本地runtime库早于当前头文件；2 jobs同步重编runtime成功，`build/hle-critical-section-runtime-refresh.log`（5.15秒，峰值2线程）。此为Mac测试库刷新，不修改已安装iOS产物。
- 更新夹具后控制例和4KiB第一页修复通过；host边界初试选错guest页已修正。所有失败保留在first-page及first-page-control目录，不计通过。已有focused完整重验PASS：`build/hle-critical-section-focused-refresh.log`。全游戏SEH及未对齐atomic仍未验收。

## 2026-10-28 简化触控图标：当前恢复点

- 最新复核：HEAD `34e209a`；`python3 -I tests/test_ios_touch_controls.py` exit 0，峰值1线程。正确参数重试启动仍被系统明确拒绝：`build/touch-redesign-launch-resume.log`，FBSOpenApplicationErrorDomain 7 / Locked。没有新版地图外观或外接键盘验收结果；不将安装成功计为外观通过。

- 分支 `port/ios-native`；本轮修改全部触控动作/工具按钮为单一中心符号、独立18pt底部标签、低亮度种族色底/细边。去掉位图背景、角标和所有按钮快捷键文字；技能/物品仅显示功能槽位编号。中文英文及原有位置/隐藏偏好保留。外接键盘由 `GCKeyboard.coalescedKeyboard` 检测，切换时释放输入并禁用触控识别器；实际外设连接未验证。
- 完整runtime/生成游戏 App 编译、链接通过：`build/touch-redesign-build.log`（2 jobs，峰值3线程）；签名 `build/touch-redesign-sign.log`；产物 `build/ios-game/ReFrozenIOS.app`。host `python3 -I tests/test_ios_touch_controls.py` PASS；UIKit runner build/sign PASS。
- 新外观首次签名安装成功 `build/touch-redesign-install.log`。尚无新版真实地图外观通过证据：h轮外观测试等待地图控件失败；查日志发现错误传入额外 `--`（`-- -loadfile Save/Profile1/r.w3z`）。修正命令后系统拒绝启动，明确报Air锁屏（`build/touch-redesign-launch-corrected.log`）。j轮遇到同一锁屏条件，属于未执行验收，不计通过。已一次性请求解锁，不绕过系统限制。
- 正确启动命令：`xcrun devicectl device process launch --device <DEVICE_UDID> --terminate-existing --timeout 30 -- org.refrozen.local.kevin.game -loadfile Save/Profile1/r.w3z`（选项终止符位于Bundle ID之前）。若此路径未被游戏自动读取，先走正常菜单读档；不得把启动命令成功等同读档成功。
- 安装前通过正常游戏保存了新档 `r.w3z`，没有覆盖已有air9f/hle33a/air1；备份 `game/attempts/air-before-touch-redesign-r.w3z`，SHA256 `81d920deb5c9f1d3ee502289110bf6cc81b37ac7d947d584890f745af089d23f`。`air-redesign-save-name-20261028g.xcresult`截图确认输入r，saved轮退出保存对话框；设备文件已实际导出。新普通Human/Easy局此前持续空闲，不计30–60分钟主动完整对局通过。altar f轮只是无法放置的预览（提示不能在那里建造），不能计建成。
- 下一项：解锁后运行 `TouchPresentationTests/test01RaceAndLanguageLabels`，真实地图检查四种族×中英文、取消仅显示功能名、最小44pt目标，并恢复自动种族/中文。测试源 `platform/ios/game-acceptance/Tests/TouchPresentationTests.swift`；命令沿用现有xctestrun和Air明确UDID，独立结果目录。随后恢复正常地图主动经营/保存/对局。总体完整对局、DotA及优化SEH总门禁仍未通过。
- 保留此前未提交的 `TouchHeroAcceptanceTests.swift` 与 `scripts/ios/run_player_sequence.py`，本轮提交不夹带它们。不修改mini证据、固定依赖或生成代码。

## 2026-10-28 镜头改动后真实运行复核

- 提交 `e1cde00` 保留选择计数/反向移动/批量双指事件检查点，未修改固定依赖和生成代码。
- `air-current-20261028c.xcresult` 实际截图：五名农民选中，金币500；`air-gather-20261028c.xcresult` 输入命令模式并点金矿后金币580，截图随后显示敌方亡灵部队实际攻击、农民死亡、基地燃烧，40秒截图为正常失败提示。此诊断局之前持续空闲，未记录完整时长，不计30–60分钟正常经营对局通过。
- 两项 runner 均 exit0；采金观察46.71秒/峰值21线程。原始截图在 `build/air-current-20261028c-attachments` 与 `build/air-gather-20261028c-attachments`。
- 失败框仍显示触控操作栏；命令模式右键不能点击退出按钮，已切换选择模式重试。需明确处理游戏模态对话框输入，不以runner绿色推断结算返回成功。
- 已复查 `air-result-20261028d.xcresult`：选择模式左键退出成功进入真实结算页，时长12:49，玩家资源分80、总分1045，AI总分23376，悬浮栏自动隐藏。`air-lobby-20261028c.xcresult` 正在确认返回大厅。该局不满足30–60分钟要求。
- 当前无后台构建；主设备Air在线。下一项为普通菜单新局的主动经营、战斗及实际保存；上下文点按与缩放距离仍待验。

## 2026-10-28 选择与镜头手势检查点

- 真实生成 TFT 1.26a 的 `GroupEnumUnitsSelected` 注册/实现（6F3CE590、6F421A80）确认 player+0x34 为 selection，selection+0x10 为数量。UIKit 只读且复核对象指针；未知状态不启用单指移镜头。
- 无选择时世界区域单指反向移镜头；有选择时保留框选；“选择”按钮可从零选择强制框选。双指移动按同一事件批量更新，避免顺序更新造成假缩放；手势结束、取消与第二指加入均释放输入。
- 完整 App 已编译、链接、签名、安装 Air。`build/air-camera-gestures-20261028b.log` / 同名 xcresult PASS，32.14 秒、峰值19 host runner线程。地图截图确认手指向右时镜头向左；随后框选的实际选择计数为5。
- a 轮截图尚处加载界面，不能证明移镜头；仅复用 b 轮实际地图证据。b 轮 pinch 已执行并未退出，但尚无可靠距离测量，缩放正确性仍未验证。
- Host `tests/test_ios_touch_controls.py` 与 `test_touch_selection.cpp` 编译/执行通过。上下文采集/攻击尚未自动化；当前仍通过命令按钮发送原版右键操作。
- 下一步：核实实际缩放/目标分类，继续普通地图正常游戏与保存。完整30–60分钟对局及指定DotA完整对局仍未通过；优化SEH总门禁仍未解除。

## 2026-10-28 触控编辑检查点

- 完整 App 已编译、链接、签名、安装到 Air M4；本次编辑验收为真实地图 UI 测试，不代表完整对局通过。
- `air-layout-persistence-20261028a.xcresult` PASS，37.28 秒，峰值 21 个 host runner 线程：拖动不隐藏、轻点隐藏、结束编辑不可点击、结束进程后重启保持隐藏与位置、编辑恢复显示均通过。
- 证据：`build/air-layout-persistence-20261028a.log`；同名 xcresult 的 attachments；`build/air-layout-startup-20261028a.log` 两次 `player-race-theme=0 mode=auto`。截图确认人类蓝金图标。四种族 host lookup 测试通过；其他种族真机与录像玩家选择仍未验。
- 入口：设置 → 编辑布局；编辑时所有动作按键可见，隐藏按钮以淡化预览显示；轻点切换隐藏/恢复，拖动及隐藏即时保存，完成再次保存。设置/完成保留固定入口以防无法退出。
- 本次重新启动了诊断地图，之前正常对局未保存，不能作为连续完整对局证据。此前 worker 截图已复查：农场建成、人口 10/18、训练队列存在、金币 765；未证明新农民采木。
- 声音：用户已反馈正常；音频中断及蓝牙仍未验。
- 下一项：选择与目标状态只读识别，按用户要求实现上下文命令、选择相关单/双指移镜头与缩放；随后恢复正常对局验收。此前优化 SEH 总门禁仍未解除。

# iPad port evidence — 2026-10-28

Branch: `port/ios-native`. reFrozen baseline:
`c35e24bef1c6a34b4d715aa85a4952005811489e`.

## 当前有效状态表（2026-10-28 本轮校准）

此表优先于下方历史记录；保留历史失败和过期状态用于追溯。

| 项目 | 当前有效状态 | 原始证据 |
|---|---|---|
| Mac 完整 refrozen | 已编译、已链接、真实中文菜单可见；Booty Bay 地图实际画面、F8 选择、右键采金500→530→560、农场建成及农民训练队列；未完成对局 | `game/attempts/ios-mac-zh.log`、`ios-mac-booty.log`、`ios-mac-controls3.log`、`ios-mac-buildtrain.log` |
| 完整结构校验 | 11 模块 HARD PASS；本轮复核通过 | `build/ios-provenance-audit.log`，exit 0 / 11.59 s |
| 指令分类 | 94,560 functions；2,805,958 instructions；reachable unimplemented 0，documented-unreachable 744 sites / 10 functions | `game/generated/ios-126a/validate.txt` |
| 两处 analyzer findings | 定点分析器伪边／数据解释问题，未发现对应提升缺陷；未豁免其他 ERROR | `ANALYZER_FINDINGS.md` 及 `build/ios-analyzer-*` |
| iPhoneOS 依赖 | 图形库、SDL 3.4.18、FFmpeg 8.1.1、独立 LLVM Demangle 已编译安装 | `DEPENDENCIES.md`、目标构建日志 |
| 完整 iOS runtime/game | 新atomic完整App已编译/链接/签名/安装/启动Air；真实中文菜单及正常Human vs medium AI Booty Bay地图可见。0034已安装启动，明确状态冷读档与继续采金已验证；正常战斗后14:00失败结算并回大厅，不满足30–60分钟 | `build/ios-game-link-report-atomic-signed.json`、`ios-game-install-atomic-air-after-cleanup.json` |
| 四种族触控与双语 | 完整App已编译/链接/签名/安装；Air八组主题/语言切换、居中宽面板、标签页、四列按键选择及英文入口断言通过；主菜单自动隐藏、地图 HUD 就绪后显示已在 Air 验证；原生2360×1640全屏，触控选中及移动截图确认 | `air-race-themes-20261028c.xcresult`；`air-native-display-20261028c.xcresult`、`air-native-target-20261028a.xcresult`；`ios-native-display-link.json` |
| Air 触控整合 | 0036修复relative mouse吞绝对触控坐标；UIKit层已编译/链接/签名/安装并真机执行。实际截图确认单击选中农民、框选五农民、命令目标后移动；设置大小/透明度、布局拖动、分组展开均执行成功；新修复首tap目标滞后、Ctrl编组和菜单目标模式，真实Farm6/18/训练/编组召回/小地图与菜单点击已观察；test06又确认框选四农民采金、祭坛建成，500→1100金币及150→100木材。大法师训练/F1/学习水元素/虚拟W实际召唤已验；收起后地图触控也已修复并真机复验。双指镜头、其他技能/物品和完整触控对局仍未验 | `build/ios-game-acceptance/air-touch-controls-20261028a.xcresult`、同名`-attachments/` |
| 游戏音频0038 | 已编译/链接/签名/安装Air；Miles排队缓冲更新被提前复制，改为临近播放读取；实际地图PCM交界跳变集中消失，稳态欠载无新增；最终源地图自动化复验PASS，扬声器听感未直接确认 | `AUDIO_FINDINGS.md`、`build/audio-pcm-comparison.json` |
| 0035 HLE CriticalSection | 实际生成代码216项、Interlocked67项host回归通过，3/3定点mutants killed；新完整App含0035/0036；不解除全游戏SEH门禁 | `CRITICAL_SECTION_FINDINGS.md`、`build/hle-critical-section-final/report.json` |
| 静态保留 | 94,560 guest 函数、HLE 对象保留；Air 实际四项注册查询全为 1 | 链接 map、nm 审计和启动日志 |
| -O2 原始故障复现 | 仍失败；Release 总门禁未解除 | `build/ios-root-original-o2.log` |
| 优化异常候选 | 实际 lifting 的 25 项 guest/runtime 用例通过：generated -O2/-flto，runtime -O3/thin-LTO；仅 opt-in | `FAULT_RUNTIME.md`、`build/ios-root-fault-verify.log` |
| 清理语义 | HLE callback 深度恢复已修；0030备用栈RAII通过；0032信号栈host/real-runtime生命周期通过，物理设备清理仍待验 | `build/ios-root-stack-verify.log`、`ios-root-signal-stack-resume.log`、`ios-tests/signal-stack-real-runtime.log` |
| 真机目标 | Air M4 / iPad16,8 / iPadOS 26.6.2；官方Extended VA开发profile（历史probe仍普通签名） | UDID `<DEVICE_UDID>` |
| Air 压缩纹理 | BC1/BC2/BC3 支持查询和实际上传/绘制/回读像素全部通过 | `build/device-air-bc-pixels/probe-report.json` |
| 真机故障矩阵／待验 | 完整runtime严格25项scalar及112项aligned atomic通过；真实HLE Interlocked严格67项也通过；全游戏SEH、未对齐原子路径、可听音频、外设和完整触控对局待验；ebaae12完整App已由主屏图标独立冷启动进入真实菜单 | `build/ios-fault-runtime/air-strict-summary.json`；不替代游戏验收 |
| 资源预检 | 五核心哈希、已安装 key 校验/形状、patch 脚本和 1,160 native 名称匹配通过；官方 key readme 缺失，资源版本仍 PARTIAL | `ANALYZER_FINDINGS.md`、`build/ios-local-data-certificate.json` |
| 首次游戏失败点 | 已用显式 zh-CN/CP936 通过原版语言检查；保留 en-US 原始失败日志 | 两次 Mac 原始日志 |
| 真实菜单／地图／对局／DotA | Mac 正常选择/采金/建造已观察；Air真实菜单/Booty Bay及正常输入采金已观察；前版13:16及0034恢复局14:00正常失败→结算→大厅已观察；30–60分钟／完整新局／DotA待验 | 按菜单→普通地图→离线对局→存读档→DotA 顺序继续 |
| 扩展VA签名 | 已解除旧profile阻塞：portal正规profile已下载且EVA/Air/cert匹配；同一完整App跨过旧映射失败点 | `build/ios-extended-va-signing/downloaded-profile-report.json`、`ios-game-air-eva-startup.log` |

校验覆盖 war3、game、storm、mss32、msvcr80、ijl15、mp3dec_asi、
mssfast_m3d、msseax2_m3d、mssdolby_m3d、reverb3_flt。完整执行命令、
清单版本和定点分析依据见 `ANALYZER_FINDINGS.md`；不从结构校验推断可玩。

## 历史记录范围

以下按时间保留原始检查点，包括已被顶部表和最新检查点取代的 NOT RUN、首次失败及未实现描述。历史 probe/fixture 仅证明各自设备、构建和覆盖范围；不升级为完整游戏验收。

## Source/build lock

| Component | Version |
|---|---|
| x86recomp | `ad1b16b30b3cc049e47a1ebbf96e8066b32191e1` |
| Original patches | 0001–0022 unchanged; patched tree `329a4d866160e1e4c226138fd0d7fa8f87c1e6d1` |
| iOS addition | 0023, ARM64 same-thread alternate stack |
| SDL3 probe | release-3.2.24, `a8589a84226a6202831a3d49ff4edda4acab9acd` |
| Zydis host lifter | `a2278f1d254e492f6a6b39f6cb5d1f5d515659dc` |
| Xcode / SDK | 26.6 (17F113) / iPhoneOS 26.5 (23F81a) |
| Target | arm64 iPhoneOS, deployment 16.0, iPad landscape |

SDL probe pin differs from the upstream full-runtime release dependency (3.4.18).
Do not infer runtime API compatibility from the probe. Mac and iOS configure trees
are separate. Full game target/static registrar integration remains unimplemented.

## Observed mini 6 results

Physical iPad14,1, iPadOS 27.0.1 (24A446). Ordinary development signing,
no extended virtual address capability. Unique ID `org.refrozen.local.kevin.ipadprobe`.
Local raw evidence: `build/device-probe-stack/probe-report.json` and stderr.

- VERIFIED: 4 GiB PROT_NONE reservation, bounded touches, protection call,
  decommit/recommit zeroing and release. This is virtual address capacity,
  not a 4 GiB physical memory allocation.
- VERIFIED: 16 KiB host page; two adjacent 4 KiB guest pages retain independent
  runtime metadata and sibling contents. Guest protection metadata does not
  imply hardware-enforced 4 KiB read/write permissions.
- OBSERVED: footprint 5,080,712 bytes before/reserved, 5,129,912 after touches,
  6,260,384 after stack probe; sample while rendering 23,283,456. These are
  task phys_footprint samples, not peak RSS or a long-session memory result.
- FALSIFIED: usable iOS ucontext. Compilation/link succeeds, getcontext returns
  errno 45 / ENOTSUP. Replacement callback runs on the original main thread
  inside a 256 MiB virtual alternate stack and returns.
- VERIFIED: SDL_GPU Metal device, checkerboard texture upload/render API path,
  touch events and background/foreground observation. BC1/2/3 unsupported.
- OBSERVED: audio opens/resumes and queue accepts data; audibility unverified.
- UNRESOLVED: guest SEH/fault redirect, keyboard/mouse, lock/audio interruption,
  Xcode debugger launch, home-screen cold launch and physical visual inspection.
  devicectl launch without debugger alone does not satisfy the cold-launch gate.

Initial debug build crashed because the debug dylib was unsigned. Disabling
ENABLE_DEBUG_DYLIB gives one signed executable. Existing Xcode-managed wildcard
profile could not be selected by manual xcodebuild signing; explicit post-build
codesign with the matching existing profile works. Signing inputs stay local.

## Game inputs and status

Owner installation remains read-only. `scripts/ios/prepare_local_game.py` creates
a new ignored copy and checks exact SHA256 for war3/game/Storm/msvcr80/Mss32.
Correct cores came from the owner's converter ZIPs, not the newer root EXE/DLLs.
MPQ data compatibility/key data is UNRESOLVED; no key bypass implemented.
Local manifest: `game/ios-input-126a/input-manifest.json`.

Host lifter compiled successfully. Eleven modules generated 94,560 functions,
2,827,564 instructions, 242 files (~346 MiB), 744 unimplemented sites reported.
The mandatory structural audit FAILED before classification because pinned
symbols do not include development-only `instructions.tsv` / `noncode.tsv`.
Do not waive this check or assume those sites are unreachable. Ghidra analysis
and original-binary coverage evidence are required. Generated output stays local.

| Acceptance state | Result |
|---|---|
| Resource-independent iOS probe compiles/signs/installs | VERIFIED |
| Complete physical probe gate | PARTIAL |
| macOS full-game baseline compiles/runs | NOT RUN |
| iOS full-game compilation | NOT RUN |
| Real menu | NOT RUN |
| Ordinary map playable / 10 minutes | NOT RUN |
| Offline match / cold save-load | NOT RUN |
| DotA complete match | NOT RUN |

## Remaining work

Obtain Ghidra instruction evidence and HARD PASS; build pinned Mac runtime deps
and reproduce baseline. Split target-only CMake, retain all HLE registrars and
generated function tables in static linking; build all target deps with iPhoneOS.
Add correct BC decoding fallback and iOS MSL target. Validate signal/SEH on device,
then sandbox resource/import transactions, real menu, keyboard/mouse and touch.
Full gameplay, save/load and DotA follow the user's acceptance order.

Latest probe adds bounds/backtrace/escaping C++ exception instrumentation and
builds successfully. Installation/signature verification succeeded; launch on
2026-10-28 06:38 was rejected because the mini 6 was locked. Those new device
checks are NOT RUN; the earlier report does not contain their results.


## Active target: iPad Air M4

User switched the target to iPad Air on 2026-10-28. Device: iPad16,8, M4,
iPadOS 26.6.2 (23G90), 2360×1640 reported render pixels. Existing ordinary
profile permits this device. Separate evidence `build/device-air-first` and
`build/device-air-fault`; do not combine mini and Air results.

VERIFIED on Air: reservation/sibling-page checks, same-main-thread stack,
callback bounds, 21-frame backtrace, escaping C++ exception and stack release.
Metal capability queries report BC1/BC2/BC3 true (actual compressed-texture
render test pending). Audio API opened/resumed; audibility still unverified.

VERIFIED prerequisite signal test on Air: protected-page write raises fault,
ReadFaultContext decodes write/address/PC, SA_ONSTACK handler runs on 64 KiB
signal stack, RedirectToCall resumes outside handler and exception is caught
on the 256 MiB alternate game stack. Handlers/signal stack restored. This is
NOT full guest SEH dispatch/filter/nested-fault validation.

Mac fault probe initially terminated with omitted leaf frames. With upstream
RECOMP_FAULT_FRAME_FLAGS, catch passes. Darwin also rejects restoring an unused
alternate stack with size zero (ENOMEM), so the probe provides MINSIGSTKSZ
when restoring SS_DISABLE, retaining disabled state. No runtime SEH semantics
were changed. Raw logs/reports remain local.

Visual capture VERIFIED on Air using explicit-UDID pymobiledevice3 DVT screenshot:
`build/device-air-fault/probe-screen.png` shows full landscape Metal checkerboard
and UIKit probe text. First capture showed another foreground app and was not
accepted as probe evidence; probe was explicitly activated and captured again.

UNRESOLVED OPTIMIZED BUILD BLOCKER: the self-contained signal redirect test
catches at -O0, but Apple clang -O2 infers the faulting local function cannot
throw and removes its caller's catch path (IR changes invoke to call).
`python3 -I tests/test_ios_fault.py --optimize` reproduces termination.
-fnon-call-exceptions and -mllvm -disable-nounwind-inference did not fix it;
-fasync-exceptions is reported unused on this target. Do not claim Release
SEH correctness. Need a solution tested against generated functions, callbacks,
leaf/nonleaf faults and optimized exception dispatch, without weakening checks.


## Attached debugger and instruction audit tooling

VERIFIED on Air: LLDB attached to the installed development probe, stopped in
SDL_AppIterate on com.apple.main-thread, and recorded the SDL display-link /
QuartzCore / UIKit call chain. It detached successfully, leaving the process
running. Evidence: build/air-lldb-attach-evidence.txt. This does not establish
Xcode UI debug startup or a user home-screen cold launch.

Ghidra 12.2 official archive SHA-256:
2c2cd776db3c1f6a097ba418922378ac3649cadd5e844a6f5f088ae628a7be67.
Temurin JDK 25.0.5+8 archive SHA-256:
36dc14d797aaff6d89aab302cd053fdba6207dfdcf772052fa7b023a94b0e857.
The official archive omits macOS native components. First audit attempt logged
missing mac_arm_64/decompile despite a zero headless exit; its output under
game/ghidra-ios-evidence is incomplete and MUST NOT be accepted for lift signoff.
That attempt was stopped and retained. Built the bundled ghidra_opt sources
with Apple clang, arm64, macOS minimum 13.0, two make workers (36.19 seconds,
7 observed process-group threads). Installed locally under Decompiler/build/os.
Native decompiler SHA-256:
a9f197c309e72668df1d9f1da359cf258ffd355b8022765e84d1b89e27fdb780.
New audit directory: game/ghidra-ios-native-evidence. Completion and full
validate_lift HARD PASS still require observed results.

The audit wrapper now rejects missing native decompiler before output creation,
zero-exit ERROR logs, analysis timeouts and missing exports. Five fixture tests
pass; before the change three tests failed (native/error/timeout). These fixtures
verify the gate, not the accuracy or completeness of Ghidra's disassembly.

Mac baseline configure was attempted in build/macos-baseline: FAILED at missing
glslangConfig.cmake. No game build or run occurred. The discovered Homebrew
FFmpeg versions were libavformat 62.12.101, libavcodec 62.28.101, libavutil
60.26.101 and libswscale 9.5.101; these are host libraries only.


## Baseline dependency recovery

VERIFIED: Mac graphics dependency builds (SPIRV-Headers/Tools, glslang16.6.0,
SPIRV-Cross Vulkan SDK1.4.363.0) and LLVM Demangle23.1.4 compile; Mac baseline
CMake configure and recomp_runtime/recomp_opengl build succeed (353 steps,
22.69 seconds, two workers). SDL3.4.18 is from Homebrew for this Mac-only
baseline; FFmpeg host versions above. Reproducible commands/pins are in
DEPENDENCIES.md. Full game compilation is a separate pending result.

The fresh Ghidra native analysis completed war3 and game; the gate rejected
game's EHDataTypeUtilities errors at6f506f50. That address lies one byte inside
the listing's MOV at6f506f4f (length6); the generated code has the same MOV.
Supplementary analysis completed Storm/Mss32/msvcr80/ijl15; the gate rejected
ijl15's decompiler p-code error at6002d1c1, three bytes inside a listed LEA at
6002d1be (length7). These are HYPOTHESIZED analyzer metadata/control-flow
artifacts, not established lift defects or waived errors. Preserve all logs.
Remaining Miles module listings were collected separately. Full structural
validation runs independently; analyzer error review remains a separate gate.

Ghidra12.2 uses GHIDRA_HEADLESS_MAXMEM, not the older MAXMEM environment name.
The wrapper now sets the correct6G cap. Initial fresh war3/game runs actually
used Ghidra's2G default (still within the intended6G ceiling); supplementary
runs use6G. Five audit gate tests still pass after this correction.

## Full host compile and iPhoneOS graphics libraries

VERIFIED: the Mac arm64 refrozen executable compiled and linked all generated
modules (bounded exit 0, 541.13 seconds, peak two measured threads). This is
compilation only; no game launch/menu/map was performed.

VERIFIED: all eleven modules passed the complete structural validator with
HARD: PASS (19.19 seconds). The two Ghidra analyzer findings above remain
UNRESOLVED; a structural pass does not waive them.

VERIFIED: separate iPhoneOS arm64 SPIRV-Headers/Tools, glslang and SPIRV-Cross
static libraries built and installed. Initial glslang configure failed because
iOS CMake package re-rooting omitted the target install prefix. Explicitly
setting CMAKE_FIND_ROOT_PATH to that prefix resolved the missing package; no
Mac library was substituted. otool LC_BUILD_VERSION platform checks on every
object in SPIRV-Tools, SPIRV-Tools-opt, glslang and spirv-cross-msl archives
reported only platform 2 (iOS). Full iOS runtime/game linking remains pending.

Checks: five audit-wrapper tests PASS; shell syntax, Python compilation and
git diff whitespace checks PASS. Optimized fault exception handling remains
a blocker as recorded above; no Release SEH acceptance is claimed.


## 持续执行检查点 — 2026-10-28 09:02 PDT

- 当前分支 port/ios-native，提交基点 2863974；本轮补丁0024–0028、App/fixture、脚本及测试尚待逻辑提交。
- Mac 菜单与 Booty Bay 实际截图已检查：build/ios-mac-zh-10500.png、build/ios-mac-booty-4800.png。90秒由 watchdog 终止，非正常对局结算。
- Air 完整 App 原生入口/四真实注册查询通过。沙盒隔离游戏副本已复制，原安装未修改。
- Air full-runtime fixture 首轮25项报告通过，位置 build/device-air-fault-runtime-baseline；review发现fault address/access-kind断言不足，强化后必须重跑，不以旧弱断言作为最终证据。
- 正在构建完整游戏候选：session78207，日志 build/ios-game-driver-candidate.log、ios-game-build.log，2 jobs，RF_FAULTABLE_MEMORY=ON，generated -O2。候选只允许有界启动观察，完整SEH/资源兼容/Release验收仍未通过。
- 本地观察证书 build/ios-host-startup-observation.json 绑定15输入hash及Mac菜单/地图证据，scope bounded-startup-observation，full_resource_acceptance=false、whole_game_seh_accepted=false；不等同正式验收。
- A代理正在强化真机fixture的异常record/build身份断言；B代理负责iOS合成触摸坐标最小修复0029；root统一设备操作。
- 下一项：完成严格fixture物理复核→完整App候选链接审计/签名安装→Air有界真实启动→依据首个失败继续修复。
- 余下局部门禁：原始-O2注入复现仍fail；原子/rawHLE fault路径、signal-stack生命周期和全部嵌套语义未验收。优化候选默认OFF，最终验收前必须收尾。

## 持续执行检查点 — 2026-10-28 09:12 PDT

- 完整候选 build session78207 与增量76328均 exit0；generated -O2、IPO OFF、RF_FAULTABLE_MEMORY=ON。链接审计使用 ReFrozenIOS.linkmap；最初误写 .map 的审计失败日志已由正确命令重跑覆盖，正确审计 exit0。
- App build/ios-game/ReFrozenIOS.app 普通签名验证通过，明确Air UDID安装与devicectl无调试启动通过。启动JSON build/ios-game-launch-candidate-air.json，PID14501。没有主屏冷启动证据。
- 完整真实资源15项hash通过、zh-CN生效、四项真实HLE注册均1，进入RunProcess。第一实际失败 FATAL pthread_create failed；generated game→msvcr80→CreateThread→StartHostThread。原始日志 build/ios-game-air-candidate-startup.log。未出现真实菜单；未验证可玩。
- B代理定点调查SpawnHostThread大栈/iOS限制；A代理继续严格异常record与构建身份测试；review代理记录87原子站点缺口并实现限定guest启动参数转发。设备由root串行操作。
- 输入封印测试与实际-O2/-flto触摸映射测试重新通过：build/ios-root-input-stamp-final.log、ios-root-touch-final.log。
- 下一项：取得pthread实际错误码/参数→保持大栈语义修复→增量构建/部署/有界启动；并重跑严格25项Air异常fixture。

### 后续检查点 — 09:18 PDT

- 已提交 7f9cba0（完整集成与首个真机guest启动）；未完成最终验收。当前A继续增强严格fixture/build身份，B继续线程大栈适配，review继续原子边界。
- Air精确pthread诊断：attr_init/setstacksize/getstacksize均成功，requested=effective268435456；pthread_create rc35/EAGAIN，errno0，hostpage16384。日志build/ios-game-air-thread-diag-startup.log。保留256MiB，未用缩栈掩盖问题。
- iphone-use现有外部runner状态offline、drivable=false、target_configured=false、无UDID；未尝试接管该外部runner。该UI工具暂不可用，不影响明确UDID的devicectl构建/安装/启动/取日志。后续可使用项目自己的有界输入工具/XCTest，仍须正常玩家操作。

### 严格异常与大栈续作 — 09:26 PDT

- Air完整runtime严格25项全部实际通过；buildID fad2286786bbab435147155620e067cabc19630b347dd240efaf70efefd4cc2e，原始reports build/device-air-fault-runtime-strict，汇总build/ios-fault-runtime/air-strict-summary.json。generated O2/thinLTO；runtime默认O3、dispatch/HLE/process实际O2/thinLTO。精确地址/读写检查；whole_game_seh_accepted=false。
- 0030 iOS普通pthread bootstrap+显式256MiB受保护mmap大栈候选完成；生产stack_ios.S真实pthread正常/throw清理测试与释放mutation均通过，root重跑build/ios-root-host-thread-stack.log。root严格collector回归build/ios-root-fault-reports.log通过。
- 全部固定补丁0001–0030从原始ad1b16b成功应用于build/patch-chain-check-v4，process.cpp与当前源码精确一致；0031原子候选尚未定稿。
- 完整App正在重编session24362，build/ios-game-driver-worker-stack.log、ios-game-build.log，2jobs；包含0030和当时可编译原子header候选，但游戏generated尚未重新lifting，不能宣称已覆盖全部87原子站点。
- Mac玩家goto测试未通过选择/采集：homing过程触发镜头边缘滚动，截图仅迷雾；B正以新假设F8+有界relative正常输入定位，旧失败保留game/attempts/ios-mac-controls.log。
- 下一步仍为最新App完成后重新审计/签名/安装Air→观察线程候选能否越过原EAGAIN→首次菜单。


## 当前执行检查点 — 2026-10-28 09:40 PDT

- Air最新单次VM诊断位于 `build/ios-game-air-vm-diag-startup.log` 最后一个ios-entry会话：attempt1–10累计10次映射成功，current/peak active9（一次已释放）；attempt11–17在PROT_NONE mmap阶段ENOMEM。task_threads从失败时26至32，RSS约253–255MB。task_vm约427.5GB含系统预留，不可解释成可用地址空间、实际已用内存或物理压力。后续worker信号栈安装也ENOMEM。
- 256MiB主/worker栈和4GiB guest预留未缩减。新证据将局部阻塞定位于普通签名下额外虚拟映射容量/布局；尚未测出精确VA上限，也不能仅凭线程数认定异常过量spawn。原pthread EAGAIN属于旧构建历史；0030已越过它。禁止无变化重复真机启动。
- 正规Extended Virtual Addressing签名harness三次bounded自动签名均exit65：当前wildcard profile不包含能力和entitlement。`build/ios-extended-va-signing/report.json` result=blocked-profile-capability，未安装、未改游戏或默认普通签名。没有账户认证失败证据，不将它误报为登录故障。
- 下一可执行外部步骤：在Xcode Signing & Capabilities / Apple Developer为现有explicit App ID启用官方Extended Virtual Addressing并重新生成匹配开发profile；先重跑隔离harness，验签entitlement/profile匹配后再对完整App做有界映射/菜单实验。该步骤需要账户侧能力变更；当前设备游戏菜单门禁局部BLOCKED。
- 本地仍可执行：正常玩家Mac普通地图建造/训练、保存加载证据；严格fixture和原子边界测试；文档/补丁一致性检查。这些不解除Air菜单、全游戏SEH、完整对局、DotA门禁。
- Mac controls3实际正常输入采金成功：32s530gold、50s560gold，来源500gold；截图build/ios-mac-controls3-status.png / later.png，log60.13s/peak35threads/exit-15。watchdog终止非正常退出和完整对局。早期三张截图目录错误未保存，后两张实际已检查；不重复试验掩盖缺失。

### Mac正常建造/训练观察 — 09:42 PDT

- 资源预检：18CPU/64GiB，load3.17，memory_pressure free67%，swap0，启动盘125GiB可用；单独一个Mac游戏进程，无构建任务由本代理启动。沿用已有Mac executable，未改runtime/原始安装/地图/资源状态。
- `game/attempts/ios-mac-buildtrain.input` 使用正常F8选农民→B/F农场菜单→relative move(-148,-55)→左键放置；随后relative move(-10,140)左键选城镇大厅→P训练农民。脚本未写内存或调用特殊guest命令。
- 23s截图 `build/ios-mac-buildtrain-start.png` 显示农场施工架、选中农民施工、420gold/130wood（初始500/150）。32s `build/ios-mac-buildtrain-queue.png` 显示城镇大厅“训练中”及农民队列，345gold/130wood，6/12人口。
- 60s `build/ios-mac-buildtrain-complete.png` 显示完整农场、“已完成：农场”、6/18人口；城镇大厅训练队列已消失且未退还训练费用。82s `build/ios-mac-buildtrain-later.png` 保持同一状态。新训练农民未在画面上单独定位/选中，因此严格证据是正常建造完成、训练进入并离开队列；不将人口预留本身当作新单位产出的独立证明。
- 本次完整截图BMP位于 `game/attempts/ios-mac-buildtrain-shots`；日志 `game/attempts/ios-mac-buildtrain.log`：watchdog90.13s，peak35threads，exit-15，timeout90s。完整命令同controls3，改TEST_INPUT/SHOT_DIR为buildtrain路径，watchdog `--seconds 90 --threads 64`。外部终止不代表完整对局或正常退出；不是iOS游戏验收。


## 最新有效突破 — 2026-10-28 Air官方Extended VA

此检查点更新顶部当前表并取代09:40的局部BLOCKED结论；此前ENOMEM与harness profile失败作为普通签名/旧profile的历史对照保留。

- 正规portal profile标识9CKX69N7A8、名称 `reFrozen Air M4 Extended VA 20261028` 已经Xcode缓存下载。`build/ios-extended-va-signing/downloaded-profile-report.json` 确认explicit game App ID、extended_va=true、Air UDID与开发证书匹配。仅公开能力/profile元数据，签名材料保持本地。
- root使用该profile对同一完整App签名、安装并启动；链接保留审计 `build/ios-game-link-report-eva.json` 确认94,560guest函数及HLE对象，状态LINK_VERIFIED_NOT_GAMEPLAY。设备启动记录 `build/ios-game-launch-eva-air.json` 与 `build/ios-game-launch-eva-booty-air.json`。
- 菜单启动最新诊断跨过旧attempt11失败点，27次累计成功、26active/peak，task_threads45；Booty Bay启动也达到27次成功/26active，task_threads42。这证明当前匹配官方EVA签名解除已观察的映射阻塞，不表示测出系统VA上限或完成长时间资源验收。
- root已实际视觉确认 `build/ios-game-air-eva-menu.png` 的真实中文菜单，以及 `build/ios-game-air-eva-booty.png` 的Booty Bay地形、5农民与HUD。原始日志分别为 `build/ios-game-air-eva-startup.log`、`build/ios-game-air-eva-booty-startup.log`。菜单与加载地图画面有效，不能推断已完成正常玩家选择、移动、采集、建造、音频或对局。
- 当前未验收：Air正常玩家输入/触控、可听音频、用户主屏冷启动、保存加载、完整离线对局与DotA、完整游戏SEH和未覆盖原子路径。下一项是root独占设备下正常玩家操作的有界截图/日志证明，再按原菜单→普通地图→离线对局→存读档→DotA顺序推进。
- 提交0ca85af记录0030–0032及对应测试/FAULT_RUNTIME文档；签名脚本当前仍未提交。host证据与旧mini/Air probe结果仍限各自构建和设备，不将它们合并为最终验收。


## 恢复检查点 — Air正常输入采金

- root实际检查 `build/ios-game-air-eva-controls2-status.png` 金币530、`build/ios-game-air-eva-harvest-later.png` 金币560，初始500。这将Air证据从仅菜单/地图画面扩展到正常玩家命令触发采金与资源递增；不以此代替真实手指触控、其他操作或完整可玩验收。前一检查点“玩家输入待验”已由这次有限操作证据部分更新。
- 该证据来自当前已安装的旧完整App/EVA签名。包含新原子emitter全部游戏缓存的完整App仍在重建，不能把本次采金归因于尚未安装的重建结果，也不能将host原子fixture通过升级为该游戏版本的物理验收。
- 0032信号栈生命周期已经具备host O2/LTO helper与25模式真实runtime ExitThread证据（`build/ios-root-signal-stack-resume.log`、`build/ios-tests/signal-stack-real-runtime.log`），不再标为完全未验。物理设备实际恢复/释放、进程退出等未覆盖范围仍按FAULT_RUNTIME.md限定。
- 继续未验收：10分钟普通地图运行、完整离线对局、存读档与DotA、whole-game SEH、真实手指触控与可听音频、用户主屏冷启动。下一项先完成新App构建/保留审计/签名并重新确认版本，再继续正常玩家操作与有界长时测试；设备仍由root独占。

## Air normal construction / training observation — 2026-10-28 10:00

Current installed pre-atomic-relift App, official EVA profile, Air M4 only.
Normal F8/B/F/left-click built a farm; town hall selection/P queued a peasant.
Actual screenshots `build/ios-game-air-eva-training-queue.png` (345 gold,130 wood,
6/12 supply and visible training progress), `ios-game-air-eva-built-trained.png`
and `ios-game-air-eva-buildtrain-later.png` (completed farm,6/18 supply, queue gone).
These show construction and training-queue progression, not independent visual
identification of the new peasant or a completed match. Raw append-only startup
log copied to `build/ios-game-air-eva-buildtrain-startup.log`; launch JSON is
`build/ios-game-launch-eva-buildtrain2-air.json`. Capture interval set to0,
explicit named real presented-frame captures only. First launch lacked the
SHOT_EVERY variable and was replaced before acceptance. No debugger attached;
this is devicectl foreground launch, not verified home-screen cold launch.

Build driver now accepts RF_GENERATED; commit c56dfce. Syntax check,
input-stamp regression (1 test), and diff check PASS. New atomic fullgame
rebuild remains in progress and these old-install results do not validate it.

## Atomic full App link / install checkpoint — 2026-10-28 10:06

New full iPhoneOS App compiled and linked successfully (675.27 s,2 bounded
build workers). All242 new atomic generated objects,94,560 linked functions
and opaque atomic boundary symbols retained. Actual generated flags O2/g0,
faultable-memory ON, non-call exceptions/frame pointers, LTO OFF.
`build/ios-atomic-build-report.json` and actual compdb/map/symbols retain evidence;
root post-sign verification `build/ios-game-link-report-atomic-signed.json` PASS.
EVA signing/strict verification PASS. Current executable SHA256
79fb4ee28e1b6afc899d2b9812a43bcbcc36cb401890a62ade949b4179641ce9,
UUID470C7DC5-5633-315C-B1B6-FA3565874A7D,175211200bytes. The agent report's
unsigned label predates root signing; actual hash was read after signing.

Installation has NOT passed: `build/ios-game-install-atomic-air.json` reports
IXUserPresentableErrorDomain11:175216419 bytes needed,44415776 available,
additional130800643 required. Old installed App/data preserved. Permission
requested to remove only project-generated periodic frame_*.bmp captures,
consistent with user's explicit deletion rule; named key screenshots preserved
on Mac. Current capture inventory has174 files of mostly1440054bytes each.
New device tests use REFROZEN_SHOT_EVERY=0 and explicit named captures only.
No deployment claim for new atomic binary. Independent new-generated Mac
baseline build and normal opponent-lobby investigation continue.

## Air matrix partial / storage blocker — 2026-10-28 10:20

Atomic fixture ed5016a compiled/linked, ordinary-profile signed, and actually
installed (install CLI timed out, subsequent installed-App query and real
launch confirm installation). Air buildID d1a3fdb919c84d7aa6b89689c123b22c51b2b4edad462304031ac8f553a17657.
First17 independent launches returned0 and emitted finished/pass JSON; raw
`build/device-air-atomic-runtime-partial`, launch logs and script under
`build/ios-atomic-runtime/air-matrix-20261028`. This is NOT112-case acceptance.
Case18(dec32/mode3) failed initial JSON write with NSCocoaError640/ENOSPC28,
BEFORE guest START. Console waiting then timed out20s; overall bounded runner
stopped36.19s with no retry. Remaining95 cases unexecuted. No conclusion
about dec32/mode3 exception correctness can be drawn. Both project Air
processes were terminated explicitly; no device tests remain running.

Old installed game used normal S/G/S lobby with medium computer/team2; actual
Air lobby/map screenshots `build/ios-game-air-normal-{lobby,match}.png`. Normal
F10/S and AIR1 typing/save click produced sandbox save1,423,930bytes at
Library/Application Support/refrozen/install/Save/Profile1/air1.w3z. Local
ignored backup game/attempts/ios-air1-save.w3z SHA256
0d53d9422d45baad13386a021f44e63d2fd62f662fbcf3855682b29a33be88b2.
This is save-write observation only, no cold-load acceptance. Further normal
peon/right-click mining screenshot `build/ios-game-air-normal-harvest.png`
shows530gold; no battle/AI-behavior/match acceptance. Screenshot label
air-normal-ten-minute was a diagnostic scheduled name, not proof of10minutes
of simulation, and is not accepted as duration evidence.

Device blocker: free storage has reached ENOSPC. No unchanged install or matrix
retry until space is restored. Permission to clean only our periodic frame BMPs
is pending. Never remove Game, Save, named captures or other Apps. After
permission: back up remaining periodic captures if practical, precisely remove
only inventory-matched frame_*.bmp via app-container service, verify free space,
install signed atomic full App, query actual data path, start normal lobby.
Independent new-generated Mac menu/Booty baseline now observed; raw identity
`build/macos-atomic-identity.json`, logs/screenshots `ios-mac-atomic-*`; actual
Debug/OFF flags do not establish iOS O2 faultable correctness.

## Storage restored / new App installed — 2026-10-28 10:36

User explicitly authorized project periodic capture cleanup and Red Alert removal.
Only bundle com.raport.redalert uninstalled on fixed Air; log
`build/ios-air-uninstall-redalert.json`. Exactly162 inventory-matched frame BMPs
(233288748bytes) backed up individually with SHA256 verification to ignored
`build/ios-air-periodic-backup-20261028`, then removed via app-container AFC.
Per-file audit `build/ios-air-periodic-cleanup-result.json`; named captures,
Game and saves preserved. No other Apps or data removed.

New signed atomic completeApp installation now SUCCESS:
`build/ios-game-install-atomic-air-after-cleanup.json`, installedbundle
0D810DB2-C454-47F6-BE5C-F361B61D16F1. New App run not yet accepted.
XCTest external-App target source commit97185dc; generic arm64 compile/link
and nested-code signing/deepcheck PASS. Physical run now in progress,
`build/ios-game-acceptance/air-first-20261028T1734.xcresult`, log
`air-first-run.log`, bounded600s/Xcode orchestration128threads. These tests
only assert UI execution/foreground; real system screenshot review is required
to accept menu or touch selection. Device remains root-exclusive.

Map hashes (local isolated copy):BootyBay125180bytes SHA256
3180a12a1df1cbacc3c11da9260e35fff2a3fe53314f63155e5f0735b2408b9e;
DotA v6.78c AI1.4e7400670bytes SHA256
cc034fbf29ed9866b5c4b0aaa1b867a5b43f696668e097e7742e672fdac74364.
DotA remains NOT RUN. Atomic112matrix still17valid/95remaining; storage
restoration permits next fresh matrix after game UItest completes.

2026-10-28 continuation: external-game XCTest first run FAILED before any test case: enabling automation mode timed out (exit65,67.48s,peak19threads), build/ios-game-acceptance/air-first-run.log and air-first-20261028T1734.xcresult. This is a local UI automation blocker, not game startup evidence. Direct devicectl startup of newly installed atomic App is next.

## New atomic App actual Air startup — 2026-10-28 10:45

New signed executable79fb4ee... installed bundle0D810DB2... launched PID14718
via devicectl foreground without debugger (not Home Screen cold-launch acceptance).
Current app data container53E4A74B-CDE7-4658-8D81-DEE2609FAEDC.
Actual rendered Chinese menu `build/ios-game-air-atomic-menu.png`, normal
S/G lobby `ios-game-air-atomic-lobby.png`, observed race dropdown
`ios-game-air-atomic-race-goto.png`, normal Human selection and S started
real Booty Bay `ios-game-air-atomic-human-map.png`. Medium AI opponent
was visibly configured on team2. Append-only copied startup log
`build/ios-game-air-atomic-startup.log`; launch identity
`build/ios-game-launch-atomic-menu-air.json`. Player actions are normal
TEST_INPUT events, not win-state manipulation. Build/train/harvest sequence
is running; named checkpoints only, SHOT_EVERY=0. No completed match yet.

UI acceptance is separately BLOCKED: runner launchedPID14715 but automation
mode enabling timed out, zero test cases ran. Independent review
`build/ios-game-acceptance/air-first-readonly-review.json`. Underlying AX/service
cause not established; no game code change justified. Next retry requires
observed readiness change and service logs, after this active game session.

## Air normal match / full atomic matrix / HLE033 — 2026-10-28 11:15

New atomic fullgame binary79fb4ee... reached normal Booty Bay Human vs medium
AI defeat then real score (in-game elapsed13:16), normal single-player screen
and main menu. Explicit captures build/ios-game-air-atomic-{training-relative,
build-relative-result,gold-mining,barracks-construction,post-match-score,
post-match-single-player,post-match-main-menu}.png. Farm completed6/18; peasant
queue consumed; gold345→405→905. Barracks attempts were blocked; no barracks
or footman success. Initial goto-based gameplay injection scrolled camera and
failed to build; cancelled then relative movement succeeded for farm.
The shot named match-10min was already defeat screen, not 10min combat proof.
Normal defeat/score is a real short match, not the required30–60min acceptance;
no full combat sequence captured. This was devicectl foreground, not home icon.

After normal main-menu return root terminated only ownPID14718, then ran all
112 atomic fixture processes:97.58s/peak6threads,all exit0. Strict collector
passes112 reports from build/device-air-atomic-runtime-full, sealed buildID
d1a3fdb919c84d7aa6b89689c123b22c51b2b4edad462304031ac8f553a17657.
`build/ios-atomic-runtime/air-strict-full-summary.json`, five collector testsPASS.
These reuse controlled full-runtime fixture, not whole-gameSEH acceptance.

Patch0033 addresses actual HLE Interlocked imports using synchronous guest
committed/read/write preflight and existing real SEH; global HLE-depth gate
retained. Host before fix3/5 controlsPASS+2targetFAIL; expanded67/67PASS after
fix, existing25realExitThread scalar modesPASS. Sources/tests, red/green evidence
are in tests/ios/hle_interlocked_fixture/README.md. Fresh patchchain0001–0033
193/193files identical. Device HLE fixture is being built, not yet tested.

Full iOS App rebuilt44steps9.99s/2workers with0033, signed EVA and installed
Air. New executableSHA256ef592a3e2d181c6a5fe50f99201897ccade24f70bff9f27d0590e153492324e4,
UUID81C2585E-A1D0-38AF-8A52-7ACEC52F53C3, platformIOS/min16/sdk26.5.
`build/ios-game-hle033-build-report.json`, strict link check
`build/ios-game-link-report-hle033-signed.json`, install/launch
`ios-game-install-hle033-air.json` / `ios-game-launch-hle033-save-air.json`.
Prior signed match binary preserved build/ios-game-pre-hle033/ReFrozenIOS.
New app data484579F4-BA24-4350-A775-964D08C40D92. Currently active new
BootyBay save run uses Documents/AirHle033Save.input+AirHle033Follow.input,
no periodic captures. Need inspect save dialog, normal save, terminate/relaunch,
normal menu load, further player command. DeviceHLEfixture pending next slot.

## Air HLE033 strict physical matrix and actual save — 2026-10-28 11:39

All 67 separate Air processes exited0 in57.89s, watchdog sampled peak1 host
thread (not device game threads). Fresh device reports copied to
`build/device-air-hle-interlocked-20261028`; strict collector PASS:
`build/ios-hle-interlocked-runtime/air-strict-summary.json`. BuildID
019fda7cdb6a28ec27353da26c157cb0b9c55d8d86abd381163212d6ad3cf310,
real five lifted functions / actual kernel32 imports, full cached iOS runtime
O2/noLTO; generated O2/thinLTO and link O3/thinLTO. Collector7 testsPASS.
Reproduce launches with bounded600s/32threads
`python3 -I build/ios-hle-interlocked-runtime/run_air_matrix.py`; use a fresh
output directory on another run, then `tests/ios/hle_interlocked_collect.py`
with recorded manifest. Narrow aligned32 serialized VM scope only;
whole_game_seh_accepted remains false.

Normal S/L/L cold-load of oldAIR1 displayed initial500gold150wood5/10.
This is not yet proof of correct saved-state restoration. Save dialog
filename hle33a was visibly present; Return actually created
Save/Profile1/hle33a.w3z. Device listing and Mac copy:
`build/ios-air-save-list-hle033-return.json`,
`build/ios-air-hle33a-backup.json`; localignored
`game/attempts/ios-air-hle33a-save.w3z`, SHA256
6efaef760138aa98bec8b33fdaf8659c794bfe05965594558928bc66075aa6bc.
`build/ios-game-air-hle033-normal-save-name.png` confirms typed name.
List entries still render icons without names. No old save overwritten.
Root terminated only own gamePID14844 before matrix. Next distinguish
actual restoration with completed farm/resource changes across fresh process.

## Air actual distinctive-state cold restore — 2026-10-28 12:07

Patch0034完整App SHA711a574d...已编译/链接/签名/安装/启动。
Airloadlist现明确显示air9f/hle33a/air1，截图
`build/ios-game-air-hle034-load-list.png`。此前选择第二/三行实际分别
hle33a/air1（Orc初态），不能归因存档恢复失败。

普通Human局正常完成farm，420gold130wood5/18后Return保存air9f。
保存文件SHAa8c18631ed801d4040adc40d29c83c3e44198e39e27e6d638d3037090635fd15；
Mac备份game/attempts/ios-air9f-save.w3z。原gamePID14913被terminate，
此后新安装/新进程经普通S/L菜单选择明确air9f加载。
`build/ios-game-air-distinct-farm-completed.png`对照
`build/ios-game-air-hle034-air9f-restored.png`实际保留同一farm、420/130、5/18。
再正常F8/右键采金，gold420→460，
`build/ios-game-air-hle034-restored-command.png`。这是明确状态跨进程
恢复和继续操作证据；保存由0033产生、读档由0034执行，当前0034
同版本新保存/再读仍可补充。并非Home图标启动或完整长局/DotA验收。

0034root独立HLE locale两组PASS和fresh34patch193file一致性PASS。
代码提交0799816，实际iOS构建/签名/link/install证据
`build/ios-game-hle034-build-report.json`。当前Air数据container
BE5B5C63-CD31-4481-ACAF-AC21D34534BD，activePID见
`build/ios-game-launch-hle034-load-air.json`，appendinput
Documents/AirHle034Follow.input。开始正常兵营验证，不制造胜负。

## 2026-10-28 12:26 Air current checkpoint

- VERIFIED: user-authorized Red Alert uninstall (`com.raport.redalert`), `build/ios-air-uninstall-redalert.json`; own periodic BMP cleanup is backed up/hash-verified. No unrelated App data cleanup.
- OBSERVED: 0034 restored Human Booty Bay continued into enemy combat and normal defeat, followed by the game score screen at **14:00** and return to a new-game lobby. Evidence: `build/ios-game-air-hle034-current-outcome.png`, `ios-game-air-hle034-normal-score.png`, `ios-game-air-hle034-new-game-lobby.png`. This is a restored short game, not the required 30–60 minute new full match. Barracks attempts in this run did not establish successful construction/training.
- IN PROGRESS: same installed 0034 App/PID14923, The Crucible eight-player 4v4 normal lobby configuration. Player Human, seven medium AI; player side includes three AI allies. Main combat may be AI-led; player control must be verified separately. Map local SHA256 `395c6663fb1d05c1ea5b4ef0ab0909501d2e6e54057bd47d11050b1b863a9338`.
- Performance snapshot (menu only): resident 410812416 bytes, physFootprint438519872; virtual size432305324032 is not resident memory. Raw `build/ios-air-game-metrics-menu.jsonl`; not FPS/peak match acceptance.
- UI automation still requires device authentication; pending prior single user request. Real touch/Home cold launch/audio remain unverified.

## 2026-10-28 Native touch integration checkpoint

Full App with patches0001–0036 and native TouchControls installed successfully on
Air M4; bundle/org.refrozen.local.kevin.game, install record
`build/ios-game-install-touch-controls-final-air.json`. Complete generated/game
link retained94560functions (`build/ios-game-link-report-touch-controls.json`).

UIKit XCTest test03 executed successfully,81.04s/18peak host threads. Root visually
reviewed real system screenshots: stage08 single farmer selected (portrait/green
ring),09 five farmers selected,11 farmers moved to clicked destination. The
first stage has no selection; these are actual changes, not only XCTest actions.
Settings sliders, edit/drag/finish, groups2/3/4 also executed. Attack position
changed x1063.39→1048.39,y203.54→212.04points; gesture's requested36/20delta is
not claimed as exact final movement. Extended harvesting/menu/persistence test
is next. Two-finger camera and full skill/item/gameplay acceptance pending.

Host model + actual SDL chain tests PASS; focused model mutations5/5KILLED
(`build/touch-controls-mutation-root.log`). User unlock restored UI Automation;
previous authorization failure is historical. Prior Crucible4v4 run was interrupted
for touch repair and has no normal score evidence; it is not a completed match.

### Air extended touch / main-screen launch

Latest signed fullApp `build/ios-game-install-touch-drag-air.json`, platform/link
recheck `build/ios-game-link-report-touch-drag.json` PASS94560functions. test03c
passed132.75s/19hostthreads; stage12 real mining500→650gold; stage14F10opens real
game menu; stage15Escape returns game. Stage16 asserts attackframe x/y/size
persist exactly across process relaunch. Stage05 drag moves(-17,+9.5)points for
requested(-36,+20); deferred-layout loss is fixed with stable anchor regression,
but exact physical finger tracking is not asserted (recognizer threshold remains).
Raw:`build/ios-game-acceptance/air-touch-controls-20261028c.xcresult` + attachments.
Runb crashed test runner withSIGKILL before new stages; reason unproven. Stopped
only this project's old probe/atomic/HLE fixture processes before c; cpassed.

Home Screen cold launch test01 SUCCESS26.78s/18hostthreads; actual SpringBoard
icon tap after termination, no debugger. Root viewed genuine Chinese mainmenu
and touch overlay in attachmentB5420AA4…png. Evidence:
`build/ios-game-acceptance/air-touch-home-20261028a.xcresult`, corresponding
attachments/cold-launch-evidence JSON. Mainmenu touch controls can be collapsed
with upper-right收起; no map/fullmatch claim follows from this cold-launch pass.

### 2026-10-28 touch selection timing investigation

`air-touch-build-20261028a.xcresult` executes successfully but gameplay review
FAILS worker selection/build/group recall: training starts (425 gold,6/12),
TownHall remains selected; no Farm is evidenced. Do not count this test runner
PASS as gameplay PASS.

Isolated `air-touch-timing-20261028a.xcresult` removes grouping: first tap at
(392,220), including after1s, retains TownHall; second same-position tap selects
Peasant. Screenshots `89E460E3…png` / `59029B56…png` under its attachments
prove the before/after. Existing gesture emits Move/Down/Up only at touch end;
new bounded candidate emits Move on contact begin to refresh the actual guest
hover before later click, retaining deferred button semantics for multitouch.
Host regression failed before then passes after (`build/touch-hover-{before,after}-fix.log`).
Signed full App installed (`build/ios-game-install-touch-hover-air.json`);
real test04+05 now running as `air-touch-hover-20261028b.xcresult`.
Menu/Escape/inventory target mode correction also included; item gameplay unverified.
Ctrl assignment synchronous four-edge hazard separately under repair.

`air-touch-hover-20261028b.xcresult`:147.67s/peak15hostthreads, both
test04/test05 executePASS; root reviewed real screenshots: firsttap now selects
Peasant (`C654E831…png`); building construction starts and resources425/150→265/80
(`59B2C14F…png`). This is a Barracks, not Farm: original test coordinate680,486
was row1/col2. Corrected Farm coordinate724,486(row1/col3), new test waits58s.
Do not claim Farm completion from this run. New Peasant visible by base,6/12.
Minimap moves to unexplored terrain (`C6CA8CF8…png`), Space returns own base
(`E18D57CB…png`). Group recall shows worker; chord timing hardening now installed
`ios-game-install-touch-chord-air.json`, test03+corrected04 running
`air-touch-chord-20261028c.xcresult`.

`air-touch-chord-20261028c.xcresult`:247.71s/peak19hostthreads,
test03+04executePASS. Actual reviewed images prove TownHall selected
`717ED8BF…png` then virtual1 recalls Peasant `F15564D1…png`; settings/edit/
relaunch tests pass. Building from724,486 is explicitly **LumberMill**
(completion message 已完成：伐木场, gold425→305, wood150 unchanged),
not Farm. Prior row1/col3 Farm interpretation corrected; Farm candidate is
row2/col1 at638,529. `air-touch-farm-menu-20261028d.xcresult` tests that
with direct ReturnToGame canvas tap after Command→F10.
New targeted model mutation gate:8/8strictKILLED (baselinePASS);
`build/touch-controls-mutation-hover-chord-strict.log`. Earlier6KILLED+
2KILLED-OTHER preserved; matcher now accepts exact causal early assertion
for sharedCtrl owner and mirrored roundtrip, no blanket FAIL matching.

`air-touch-farm-menu-20261028d.xcresult`:133.70s/peak19hostthreads.
Root viewed `F2EE24D1…png`: actual Farm complete,345gold/130wood,6/18
supply (train75g+Farm80g20w), yellow roof and worker present.
`DB42C3AC…png`: ordinary canvas ReturnToGame tap closes menu after Command→F10.
All corresponding raw attachments retained; no screenshot-only runner assertion
claims a full match. Current complete App source includes hover-at-contact,
Ctrl held across number touch and left-target menu/item policy; LINK_VERIFIED
94560functions (`build/ios-game-link-report-touch-chord.json`).
Touch guide: `TOUCH_CONTROLS_GUIDE.md`. Skills/items/physicaltwofinger/longmatch
remain unverified.

## Air touch altar / gather checkpoint — 2026-10-28 15:32

Production source f282b56 already installed, unchanged for this test. Command:
`bash scripts/ios/build_game_acceptance.sh`, then bounded300s/thread128
`xcodebuild test-without-building -only-testing:ReFrozenGameAcceptance/TouchHeroAcceptanceTests/test06TouchBuildAltarAndGather`
using the existing xctestrun and Air UDID. Runner exit0,154.808s, watchdog163.24s,
peak18 host threads. Result `build/ios-game-acceptance/air-touch-altar-20261028a.xcresult`.

Actual exported screenshots reviewed (same-name `-attachments/`):
`2E24C37D-C389-4890-B6B1-8F3831397B6D.png` shows exactly four Peasant portraits
and selected rings; `04158564-1F00-4312-987E-BB59BFCD32B4.png` shows recalled
builder and actual Human build grid; `616000A0-5356-4D82-AF9A-B4B7E41C5429.png`
shows completed Altar of Kings, active gold carriers,1100gold100wood5/12.
Initial500gold150wood. Altar row2col2 canvas680529 is now observed, not merely
candidate. No hero, combat, AI opponent or complete match acceptance follows from this test.

Hero test07a runner completed but actual hero training did not occur: altar grid first row empty;680486 hit empty slot, F1 retained altar and5/12. Preserved `air-touch-hero-20261028a.xcresult`. Actual grid shows Archmage bottom-left638570; rerun changes only that test coordinate. No production fix inferred.

Hero07b began after the old unattended checkpoint had already reached defeat;
all intended hero taps invalid for that state. Preserved result, not a hero pass.
Fresh sequential test06+07c completed233.14s/peak18threads with unchanged App.
`air-touch-hero-chain-20261028c-attachments/DDF533DA-928E-4174-B99E-DA111B492F0D.png`
shows level1 Archmage selected by nativeF1,450HP285mana,10/12food. Actual altar
Archmage icon638570, not680486. This is hero training/selection evidence only.

## Touch skill and collapsed-surface recovery — 2026-10-28 16:20

Unchanged f282b56 production App ran sequential test06+07+08,249.64s/peak17threads:
`build/ios-game-acceptance/air-touch-hero-spell-chain-20261028d.xcresult`.
Actual `...-attachments/9CDEB473-33C3-486F-9D76-5622468BF3C2.png` shows Water
Elemental alongside Archmage, mana162/285 after native W. Learning used original
hero + button764529 and WaterElemental680486. Earlier separately launched08a
ran after defeat and proves no spell; preserved without acceptance.
Old collapsed test `FAA99BFD-3C1D-4FA8-BBA3-3662A896494D.png` only hovered TownHall,
retained Archmage selection, reproducing `!collapsed` gesture gate defect.

Visibility now independent of surface input; panel/edit/native controls still block
surface gesture. Pure production model RED before/GREEN after evidence
`build/touch-collapse-{before,after}-fix.log`; SDL chain PASS. Mutation gate
`python3 -I tests/ios/touch_controls_mutation_gate.py`:9/9 KILLED, scratch restored.
FullApp incremental2worker build/link PASS2.13s; signed/verified94560generatedfunctions
and IOS platform, installed same Air. Artifacts `build/ios-game/ReFrozenIOS.app`,
`build/ios-game-link-report-touch-collapse.json`, `ios-game-install-touch-collapse-air.json`.
Device test09 fresh map47.38s/peak18threads PASS runner, actual
`air-touch-collapse-fixed-20261028a-attachments/CD3AEBA0-1B17-48B9-AD51-CA0E81E044F5.png`
shows TownHall portrait1500/1500 after first collapsed tap, preceded by selected
Peasant screenshot; expanded controls/menu also captured. Result same stem.xcresult.

Reproduce runner via `bash scripts/ios/build_game_acceptance.sh`; bounded
`xcodebuild test-without-building` with existing xctestrun, Air destination,
parallel-testing NO, one worker. `-only-testing:ReFrozenGameAcceptance/TouchHeroAcceptanceTests`
runs fresh06→07→08→09 in lexical order;07/08 alone require live predecessor.
Each test's screenshots still require actual review; foreground assertions alone
cannot assert gameplay success. Full touch match, physical two-finger camera,
other hero abilities/items/audio/lifecycle and final home-icon cold launch remain pending.

### 2026-10-28 当前触控恢复点

生产代码 `ebaae12` 已安装 Air M4。`air-touch-collapse-home-20261028a.xcresult` 的 test01 使用 terminate → Home → 主屏图标点击，未调用 App launch/activate，实际中文菜单截图 `6FF20D09-B7EE-4ED1-B198-A1C680DBD921.png` 已人工查看。此结果证明当前完整 App 主屏冷启动和控件显示，不证明完整对局。

现正重验当前安装包的真实触控祭坛/采金/英雄操作链，结果目录 `build/ios-game-acceptance/air-touch-final-chain-20261028a.xcresult`。游戏结果须查看附件，不能仅按 XCTest PASS 认定。

本次重验 `air-touch-final-chain-20261028a` 未通过：test06 在启动后等待前台期间 runner 被 signal kill，Xcode 重启 runner 后误续 test07；屏幕仍是初始500g/150w、无人选中，故 test07 的 PASS 不算英雄证据。保留已有有效 fresh-chain d 的验收。新增同一 runner 的前置完成标志，重启后依赖步骤必须 SKIP；不再把残留 App 当作有效前序。测试 runner 新构建通过 `build-20261028T234236Z.xcresult`（2.15s/18threads）。新增 test10 只通过真实 UIKit 点击导航普通菜单，不注入游戏按键。\n
本轮 host 复核：`tests/test_ios_touch_controls.py`、`tests/test_ios_touch_chain.py` PASS；`tests/ios/touch_controls_mutation_gate.py` 9/9 KILLED。原始日志 `build/touch-resume-{model,chain,mutants}.log`。

`air-touch-normal-menu-20261028a.xcresult` test10通过（24.43s/18threads），实际附件 `663C203B-C40E-4220-9EE7-049BC9A77EAD.png` 已查看：由主菜单真实轻点进入单人菜单，未注入按键。战斗簇在菜单有遮挡，后续导航先收起；未自动判断地图/对手。

`air-touch-normal-menu-20261028b.xcresult` 通过（28.66s/19threads）；实际附件 `AE26143F-3C42-4619-9F99-C58417F2BF8D.png` 证明收起后可由 UIKit 点击进入原版自定义游戏界面。该2秒截图只有文件夹、尚无地图，不能声称已选图/配置AI。下一次 c 增加20秒观察，并同时验证无前序的07/08确实跳过。当前可执行恢复命令见 `WORKLOG.local.md`，无游戏逻辑/胜负修改。

`air-touch-normal-menu-20261028c` 49.81s/15threads：test10通过，07/08无有效前序时实际SKIP。20秒后实际 `E96E227D-9A6E-4CD1-A4FF-61E7C3413E22.png` 显示Booty Bay和中等电脑队伍2，证实扫描延迟。`air-touch-normal-start-20261028a` 84.58s/16threads通过；`A986AF90-7758-482E-A088-7757A95FA980.png` 人族vs中等电脑大厅，`BE4B8A48-DAC7-4A10-8694-71956A261786.png` 实际北侧出生地图，`21357441-FF2D-404D-95BB-2CBE653DDA37.png` 虚拟F10正常暂停。均已查看。仍未宣称对局完成。

`air-touch-normal-economy-20261028a` XCTest 249.75s/17threads 完成，但游戏语义仅部分通过：实际 `F1DE9A24-1F96-4732-A031-353DE37DC469.png` 金币1280、木材150，四工持续采金；祭坛仍为红/绿放置预览，资源未扣，原510,330点与北侧金矿冲突。`79C58243-1886-4E68-AF5F-B00DB29A241A.png` 金币1920、仍为农民，无英雄/召唤，明确不计英雄通过。修正北侧祭坛落点400,340并保持选择同一点；独立test12从该暂停现场取消预览、召回编队1正常重建，正在执行。旧直接载图的有效英雄/水元素证据仍保留且不受此脚本坐标错误影响。

北侧恢复 a194.15s/19threads 同样没有建成：`F753F2D4-1242-4BBF-B36D-35B02B4EEEA8.png` 400,340放置预览右上角仍红，金币2800/木材150，`3CE4A1CA-086E-4954-A25C-8D39645A02A2.png` 金币3420且仍选农民，无英雄。此为第二个无效落点，不记成功。改为425,400、仅3秒放置后立即暂停检查的短test12，不再等候未发生的训练。真机恢复前始终取消原放置；保留原始失败附件。

### 2026-10-28 四种族触控界面检查点

图集为原创AI生成画作，动作与工具按钮全部应用主题底图及功能徽记；相关动作共享底图，保留动作文字和键位。人类蓝金、兽人赤铁、亡灵幽绿骨甲、暗夜精灵月银翡翠。手动主题选择，不宣称自动识别玩家种族。触控语言支持中文/英文、设置中即时切换与本地持久化；不改变游戏资源语言。双栏居中面板与三标签页替代原窄长面板。

验证：`tests/test_ios_touch_controls.py`、`tests/test_ios_touch_chain.py` PASS；mutation gate 9/9 KILLED；完整App build/sign/verify/install PASS，94560 guest函数保留；Air test13三轮通过，最终c包含翻译断言、快捷键选择网格可点击断言。最新构建日志 `build/ios-race-controls-build.log`。已查看a版夜精灵英文实际截图。用户新增菜单隐藏和原生分辨率适配待推进，不视为当前UI最终验收。

## Native fullscreen and gameplay-only controls — 2026-10-28

Air UDID `<DEVICE_UDID>`, full signed runtime/game App installed.
`air-native-display-20261028c.xcresult` passed (44.07s, 22 host threads):
main menu hides controls; map HUD readiness enables controls. Read-only pinned
TFT singleton + two initialized HUD frames prevent loading-screen controls.
`ios-native-display-startup-c.log` latest launches report source/output
2360×1640 and destination rect 0,0,2360,1640. Actual terrain screenshot reviewed.
`air-native-race-20261028a.xcresult` passed (37.06s, 20 threads), eight
race/language combinations and centered settings assertions under native sizing.
`air-native-target-20261028a.xcresult` passed (14.79s, 20 threads); both
attachments visually reviewed: selected peasant, then moved to ground target.

0037 applies explicit platform registry overrides after persisted values load;
correct game key is Warcraft III\Video, not the parent key. Desktop behavior is
unchanged when overrides are empty. iPhone device family is enabled and display
policy shared; physical iPhone validation remains NOT RUN. In-map F10 menu still
retains the overlay; this gate distinguishes main menus/loading from map HUD.
No new complete match or general optimized SEH acceptance is claimed.

## 2026-10-28 Audio0038 checkpoint

Final full App compiled/linked/signed/installed Air. Final-source test22
`air-audio-map-final-20261028b.xcresult` PASS,60.30s/22hostthreads; actual
map screenshot reviewed. Final60s PCM has1/100largest jumps at seams,
mean seam29.90 versus ordinary29.12, zero clipped samples. Latest launch
requests233→3046, short57/missing214320 unchanged after startup.
Host production winmm-O2 regression PASS;2/2mutants killed. Details and
repro commands in `AUDIO_FINDINGS.md`. Speaker listening and route/interruption
coverage remain unverified. Does not clear full-match or SEH acceptance.

## 2026-10-29 当前Mac程序真实地图复核

- 未重新生成或重编Mac缓存；实际二进制SHA256 d611b54e5604fd37725b8c8aa811d80870fbf54cbe3e2b317af957dcffcc8876，身份、启动命令和compile_commands哈希在game/attempts/host-current-20261029/identity.json。当前仓库HEAD只代表启动时检查点，不伪造旧缓存的构建源码提交身份。
- 复用已知正常玩家菜单输入ios-mac-opponent3.input，隔离游戏副本；GameMain到达，70s/82s真实截图确认亡灵初始地图的地形、建筑、单位、HUD。没有执行额外采集、战斗或结算，不称可玩/完整对局验收。90.11s外部看门狗exit124，峰值34线程；未发生FATAL，但不是正常退出。
- 20s/40s截图因未预建目标目录失败，原始警告保留；70s之前补建目录后两张BMP成功，PNG仅用于主机查看。不能把丢失的早期截图当菜单证据。
- 主机9组回归顺序执行全部exit0：touch_controls/preferences/preferences_validation/pointer/chain、input_stamp、game_arguments、wave_stream、sign_probe，逐组日志build/host-final-*.log；不替代iPad验证。
- 亡灵面板水印从误用叶片改为墓碑十字装饰，保持原幽绿骨甲配色；完整iPhoneOS再编译/链接PASS，build/ios-undead-crest-build.log。此低影响美术修正未新增镜像实现测试，实际视觉仍待真机。

## 无真机续作入口（144e4d0之后）

- 最终当前完整App已重新签名且严格验签通过：build/ios-offline-final-artifact.json绑定144e4d0、最终Mach-O哈希、link/sign/build日志。当前无本轮后台构建、游戏或调试测试进程；不操作Air。
- 仍有可独立开发项，不声明无需真机工作全部完成：上下文触控目标识别需要从固定1.26a实际代码取得hover/target/mode证据；可靠Files导入需要先在隔离目录验证事务/回滚；跨边界原子需要协调generated、HLE及普通访存的统一协议（故障类型已证实，不重跑不变的超时循环）。
- 下一项优先：建立只读目标状态识别的静态证据与Mac运行观察；无法找到可靠结构时先推进事务式资源导入核心，并为原数据保持/失败回滚编写合成测试。当前入口VerifyFiles/ValidateGameData已可复用，不再重复实现SHA256清单规则。
- 用户原有未提交platform/ios/game-acceptance/Tests/TouchHeroAcceptanceTests.swift与scripts/ios/run_player_sequence.py保持原样；所有游戏、生成代码、构建产物继续Git忽略。

## 7593670 续作检查点

- 当前没有本轮后台构建/测试/游戏进程。原用户两项未提交修改仍保留；当前App完整链接/签名已核验，核心事务尚未接入入口，不把头文件编译记为完整导入。
- 下一可立即实施项：私有准备复制层，复用GameDataImport/Validation；从持有的源目录fd只读复制固定核心与受控Maps树，写入App私有新目录，处理EINTR/短写/ENOSPC/取消，任何失败都不调用ActivateGameData；合成测试证明源内容不变、旧活动目录不变、失败可重试。完成后再以安全作用域/NSFileCoordinator连接Files UI，UI主线程与后台单worker复制分离。
- 延续未解决的跨16字节原子协议及上下文目标识别；不改变固定依赖、不重跑无变化的原子超时，不查询设备。


## 2026-10-29 无真机资格判断检查点

- 原始聚合/计数器生成函数 O2/LTO + ASan/UBSan，8场景34断言PASS。
- 原始单单位能力生成函数相同配置，11场景84断言PASS；实证DC全局写入在后续成功后仍保留。精确参数偏移与限制见 TOUCH_TARGET_FINDINGS.md 最末节。
- 独立只读反编译完成，未修改数据库/生成缓存/依赖/生产App；未执行设备测试。
- 下一可执行任务：沿原始6F381F30左键与6F381060右键入口审计对象引用和分支，选择能复用原版命令语义且只执行一次资格判断的边界；不可直接把所有已选单位轻点改右键，也不可将资格路径当无副作用查询。
- 跨边界原子/整体优化SEH保持未通过，不重跑无变化的已知SIGBUS。


## 5d844be之后的串联验证

- 原始聚合+单单位能力+UI计数器同TU串联：95断言O2/LTO/ASan/UBSan PASS；iPhoneOS arm64 iOS15 O2编译PASS（未运行）。日志build/touch-qualification-capability-integrated.log和对应iphoneos-compile.json。
- 原版右键对象路径6F37C660确认负责重置/判定全局资格标志、目标引用、SEH清理与命令修饰；不在触控路径重复手写这些语义。独立反汇编与只读反编译保存，见TOUCH_TARGET_FINDINGS.md。
- 生产App仍为db3a941实际构建产物，无需因测试/文档变更重复链接/签名。本轮无设备访问、无后台进程；用户两项改动保留。
- 下一项仍是目标分类与原版命令边界接入；无需真机工作尚未全部完成，不把调查与测试通过标为自动采集/攻击修复。

2026-10-29 Air续测准备：test05改为一次已在Mac命中树木的归一化坐标(.1375,.175)，在下命令前强制检查可读非空真实选择，再逐9秒截图观察资源周期；避免连续地面点击掩盖采集。runner重新编译/签名PASS，build/touch-tree-full-filter-acceptance-build.log；未在Air执行。源码采木提交e2dd642、镜头45e8ad0。

19:55 reviewed follow-up: Backspace returned to base but the native tap canceled placement into the build menu without cost (phone-barracks-base-placement.png,905/320). Re-enter B then bounded relative move(-300,-100)/click produced an overlapping preview with original “不能在那里进行建造” at935/330 (phone-barracks-relative-cost.png). Next B, relative move(+450,0), click succeeded: phone-barracks-clear-foundation.png shows real scaffold/progress bar at785/300/6-of-20. No code change, no resource/state bypass. Relative motion with small increments avoids the helper's edge-scroll side effect; production UIKit delivery remains unverified. Latest finite suffix unpauses at+1, captures completed building at+75, native-tap765220 at+77, G at+79, queue at+83, trained frame at+120, F10 at+122. Capture names are pending observations, not success claims.

20:00 new observations: phone-grunt-queue-review.png shows completed barracks1200/1200, original “训练中”, grunt icon and food9/20 at755gold/390wood. phone-grunt-trained-review.png shows blue enemy footmen attacking (not a verified living grunt); no claim of completed troop from its filename. Subsequent G/G/G queues troops: reviewed phone-defense-trained.png shows barracks949/1200, training queue and food4/10 after deaths/burrow loss,255gold/460wood. Actual opponent movement, combat effects, casualties and building damage now observed. Full match/normal settlement and native UIKit remain pending. Diagnostic delay left this match strategically behind; preserve genuine outcome without cheats or forced result. Latest finite follow suffix unpause then captures phone-battle-progress-{35,75,115,155}, pausesF10 at+157 (copied19:59:55). PID13680; same App/executable.

## First normal iPhone defeat → statistics → lobby — 20:06

Reviewed phone-battle-progress-35.png: barracks destroyed, blue units attacking burning Great Hall. Reviewed phone-battle-progress-75.png: original “你没能达到胜利”, WorldEdit annihilated, medium computer winner. No surrender, forced result, cheat or game-state mutation. Q reached reviewed phone-normal-results.png: original score screen, elapsed **0:12:07**, computer26694, WorldEdit3420 (unit2050,hero0,resource1370). This is a genuine normal short-match result via SDL scripted normal operations, **not** 30–60minute or UIKit/final Air acceptance.

Original S replay save produced Replay/phone.w3g (92KB); device listing replay-files.json; backup phone.w3g local/ignored. O returned to reviewed phone-postmatch-menu.png, original Custom Game lobby, bothRandom, medium computer, teams1/2. Same PID13680 remains interactive; no queued commands after postmatch-menu shot. No host build/test remains. Host O2/LTO touch model passes, peak1thread, plus5HUD tests pass. Next: preserve replay hash, prepare another normal match with deliberate race/control setup while native XCTest connection remains locally blocked; no unchanged bootstrap retry.

## New hook installed and menu targeting verified — 20:29

Commit66b7ada full App copied to build/iphone17-debug/native-motion/ReFrozenIOS.app, signed/profile verified and installed only on authorized iPhone. native-motion-verify.json confirms IOS platform,94560generated functions and registry map objects,175489792byte executable. Old signed App copy remains for rollback. Installation changed bundle UUID to4A355E83-A04A-4897-A184-6C03001B8332 and data UUID to6E82CA4A-0706-4F79-AFA3-E5647E7F8C14. First launch used stale follow path; no script ran. Corrected local launch_diagnostic.py from actual copy-to returned path and relaunched. Do not reuse earlier absolute paths.

Reviewed phone-motion-race-dropdown.png: native-tap310148 opens correct race dropdown, cursor at tap. native-tap280180 selects Human; reviewed phone-motion-opponent-dropdown.png shows Human selected and correct opponent dropdown after tap150166. This is device validation of corrected diagnostic motion/button chain, not real UIKit acceptance. Next suffix picks simple computer110208, captures phone-human-easy-lobby, S starts, phone-human-easy-initial at+23,F10pause+25 (copied20:28:36). Collect before choosing world coordinates. No host build/test running; user-owned Hero/player-sequence files untouched.

2026-10-29 21:57：当前新App人类地图已实测完成国王祭坛并训练出1级大魔法师（450HP/285mana），英雄存档独立备份；详见IPHONE_DEBUG.md。技能学习/施法命令刚排队，尚未确认。SDL脚本证据不替代UIKit触控、长局或最终Air验收。
