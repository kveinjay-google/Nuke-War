# 触控控制台与运行设置

游戏地图中点击右上角齿轮，在“操作与显示”中可切换：

- **性能数据**：每秒更新 FPS、进程 CPU、RAM。FPS 为完成的游戏帧；CPU 为进程 user + system 时间占比，单核100%；RAM 为物理内存 footprint（MiB）。采样失效显示 `—`。后台不采样。
- **隐藏所有虚拟按键**：同时隐藏操作按钮、摇杆、分组和状态提示。右上角齿轮保留，可随时恢复；触摸地图的手势继续生效。
- **鼠标反转 Y 轴**：仅反转物理鼠标相对移动，并同步 guest 指针与 DirectInput；不改变绝对触摸坐标或触摸镜头移动。

三项修改立即存入 `ReFrozen.TouchControls.v1`，下次启动恢复；恢复默认设置会清除这三项。接入外接键盘时，沿用隐藏触控层的行为，性能读数独立显示。中文、英文共用同一设置。

长按虚拟按键进入布局编辑，可用备选盘增减功能，拖动场上按键调整位置。左下摇杆发送原版镜头方向键，离开/中断/编辑时释放按键。编队1–5、Ctrl以及可选的建造、移动、空闲农民、英雄2/3、子组、聊天、任务等均通过原版键盘路径操作。此轮没有更新图标素材。

## 复现

复用当前固定 x86recomp / SDL 3.4.18、iPhoneOS SDK 26.5 与既有依赖前缀；`0049-native-runtime-settings.patch` 随 `scripts/setup_tools.sh` 既有补丁顺序应用。不要升级工具或重建游戏生成代码。

```sh
python3 -I tests/test_ios_runtime_settings.py
python3 -I tests/test_ios_touch_joystick.py
python3 -I tests/test_ios_touch_palette.py
python3 -I tests/test_ios_touch_persistence.py
python3 -I tests/test_ios_touch_preferences_validation.py
python3 -I tests/test_ios_touch_event_origin.py
python3 -I tests/test_ios_touch_chain.py
python3 -I tests/test_ios_touch_chain.py --host-native
python3 -I tests/test_ios_touch_controls.py
python3 -I tests/ios/runtime_settings_mutation_gate.py
python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 64 cmake --build build/ios-game --parallel 1
python3 -I scripts/ios/verify_game_app.py build/touch-settings-verified/ReFrozenIOS.app --map build/ios-game/ReFrozenIOS.linkmap --report build/touch-settings-verified/link-report.json
```

签名用当前个人 profile、既有 identity 和指定 Air UDID，不在文档内复制签名资料。已签名并安装的产物是 `build/touch-settings-verified/ReFrozenIOS.app`；Bundle ID `org.refrozen.local.kevin.game`，不会覆盖 TestFlight 的 `com.nukehour.nukewar`。

真机测试使用项目 `build_game_acceptance.sh` 生成 XCTest runner，以指定 Air UDID、关闭并行和240秒外部超时执行 `TouchCatalogueAcceptanceTests/testSettingsAndPaletteOnRealMap` 以及 `testRuntimeOptionsPersistAndDisable`。两项 PASS，原始命令和日志见 `build/touch-settings-verified/{row-test.log,options-test.log}`、对应 `.xcresult`；截图在 `row-attachments`、`options-attachments`。第一轮失败的窄 UISwitch 点击证据仍保留，最终改用52pt高的整行按钮和不可交互的原生尺寸状态指示。

## 证据范围

Air M4 / iPadOS 26.6.2 上实际运行完整游戏地图，验证了设置开关、性能数值、隐藏/恢复、重启读取和布局编辑。本机链测试覆盖物理鼠标相对 Y 和 DirectInput 的反转，尚未用外接鼠标硬件验证。本轮不宣称完整正常对局、存读档或 DotA 通过。

该本地构建复用工作树中已有温控和地图导入实验；源码清单与产物哈希见 `build/touch-settings-verified/source-receipt.json`。发布前仍须整合并验收这些独立修改。


## 2026-11-02 性能显示整理（Air 已验证）

性能标签位于左上安全区域内，只绘制白字与轻微文字阴影，背景完全透明。
普通选择状态不再显示“选择 · 拖动框选 / 双指移镜头”或其英文提示，空提示的
整个标签隐藏；编辑布局、编组和显式命令模式的反馈保留。

当前构建包含已有温控帧预算：nominal/fair 上限60、serious 上限30、critical
上限20 FPS。它不修改模拟时钟。FPS 的来源是 Present 后的原子计数差除以
真实经过时间，不是 UIKit 回调频率或配置上限；不能把该读数等同于屏幕扫描频率。
本轮没有修改温控策略。Air 的同一次运行日志从约60降到30，发生在 thermal=2
及 render-cap=30 后，印证30是实际限帧结果，并非固定显示值。

证据在 `build/worker-deselect-air/`：`hud-build.log` 完整O2 iPhoneOS增量构建通过；
`hud-link-report.json` 验证iOS平台2、94,560生成函数及静态注册器；`hud-sign.log`、
`hud-install.log` 记录签名/安装。`hud-prepare2.xcresult` 正常启动地图通过，
`hud-visual2.xcresult` 性能数值、左上位置、两种语言的常驻提示缺席断言通过。
`hud-visual2-attachments/3851E725-7E95-4589-BCCC-5A4C6004231C.png` 已查看：
FPS59.8/CPU59%/RAM523MiB，透明背景且原提示消失；这是功能样本，不是性能基准。
`hud-startup.log` 的独立呈现间隔统计连续约60；`tree-right-startup.log` 后续温控
变化及约30FPS也保留。`hud-stats-test.log` 与 `hud-controls-test.log` 的O2/LTO
本机回归通过。最终App在 `build/ios-game/ReFrozenIOS.app`，使用个人开发Bundle ID，
并非上传TestFlight版本。

复现：独立执行 `PerformanceHUDAcceptanceTests/testLiveHUDPlacementAndHintRemoval`，
指定Air UDID、关闭并行、外部120秒超时。测试在没有地图时自行启动BootyBay；
`hud-final.xcresult` 最终1测试0失败，外部11.38秒、峰值21线程。
首次把准备与检查放在同一调用因字母排序先检查了未启动App，且launcher查询不唯一，
失败保留于`hud-air.xcresult`；随后用firstMatch并按依赖串行验证，最终测试夹具可
独立准备地图。生产启动逻辑未改。
