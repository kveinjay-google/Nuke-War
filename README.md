# Nuke War

Nuke Hour 的 Warcraft III 1.26a 原生 iPadOS / iOS 移植，基于 reFrozen 和固定版本的 x86recomp。
包含原生启动器、资源与地图导入、触控指挥台、虚拟摇杆、英雄技能操作、键鼠适配及诊断日志导出。

Nuke War is Nuke Hour's native iPadOS / iOS port based on reFrozen. This repository
contains the launcher, touch controls, platform integration, runtime/recompiler
patches, tests, original UI artwork, and build tooling.

- 官网 / Website — https://nukehour.com
- 源码 / Source — https://github.com/kveinjay-google/Nuke-War
- 构建与当前限制 / Build and current limitations — [iOS source guide](reference/ios/OPEN_SOURCE.md)
- 许可证 / License — GPL-3.0-or-later, with retained third-party license notices.
  See [COPYING](COPYING), [Nuke War notice](NUKE-WAR-NOTICE.md), and
  [third-party notices](THIRD_PARTY_NOTICES.md).

这是非官方爱好者项目，与 Blizzard Entertainment 无隶属、赞助或认可关系。
运行需要用户合法持有的游戏副本。原始或生成的游戏代码、游戏数据、地图和 CD Key 保留在本地。
从公开源码构建时，需要在 Mac 上准备自己的输入、生成代码、验证并签名。

This is an unofficial fan project, unaffiliated with Blizzard Entertainment.
Players must supply their own legally obtained game copy. Original and generated
game code, game resources, maps and keys remain local. The iOS build requires Mac
host preparation, locally generated game code, validation, and signing.

## Current verification scope

The complete iPhoneOS App has compiled and linked with optimized runtime and
local generated game code. TestFlight 0.1.0 (8) was delivered to Apple on
2026-11-07. That binary delivery does not establish full-match acceptance.
The iPhone 12 Pro / iOS 16.2 mouse-building-placement crash remains unresolved.
Optimized exception coverage, cold save/load, and complete ordinary-map and
specified DotA AI matches remain open acceptance gates. Detailed historical
observations and evidence references are retained in [iOS status](reference/ios/STATUS.md).

The initial public commit follows the fixed upstream baseline and consolidates
the current local iOS changes, with device-specific configuration sanitized.
See [source provenance](reference/ios/OPEN_SOURCE.md).

---

## Upstream reFrozen documentation

The original upstream README follows. Its macOS release claims describe reFrozen.

# reFrozen

Native recompilation of Warcraft III: The Frozen Throne (1.26a) for Apple Silicon, so that
*DotA Allstars* (v6.83) plays on macOS without Wine or a VM.

> [!IMPORTANT]
> **reFrozen is an unofficial fan project. It is not affiliated with, endorsed by or sponsored
> by Blizzard Entertainment, Inc.** *Warcraft* and *The Frozen Throne* are trademarks of
> Blizzard Entertainment, Inc. and are used here only to describe the game. *DotA Allstars* is
> a community map by its respective authors.
>
> **No game files are included or distributed.** You need your own legally obtained copy of
> Warcraft III: Reign of Chaos and The Frozen Throne. The repository contains no game code,
> assets, maps or executables. It does contain metadata from analysing the game's executables:
> function and jump-table addresses with auto-generated names (`config/symbols/`), lifter
> manifests (`config/*.manifest`) and the names of the system functions the game imports.
> Recompiled code is generated on your Mac from your own copy and is never committed. Please
> don't ask for, or share, game files.

## Status

**[reFrozen 0.1.0 (alpha)](https://github.com/retronative/refrozen/releases/tag/v0.1.0) is available**, an offline-only pre-release for Apple silicon
Macs (macOS 14 or later). It installs Warcraft III 1.26a from your own installers, builds the game
for your Mac, and plays offline custom games, including full DotA matches with computer players,
with audio, Retina displays and borderless fullscreen (Ctrl+Cmd+F). To install it, follow
[Getting started](docs/getting-started.md); the [release notes](https://github.com/retronative/refrozen/releases/tag/v0.1.0) list its known
limitations. LAN, iCCup and Battle.net are not part of it.

The public status of each milestone is in [docs/status.md](docs/status.md). Milestones and their
gates are in [reference/ROADMAP.md](reference/ROADMAP.md), the release's gates in
[reference/RELEASE_PLAN.md](reference/RELEASE_PLAN.md), and open questions in
[reference/FEASIBILITY.md](reference/FEASIBILITY.md).

## Approach

reFrozen statically recompiles the game's executable code for arm64 and runs it on a native
runtime that reimplements the platform it was written for. Here the guest is **x86 Win32**
(`war3.exe` + `Game.dll` 1.26a and their DLLs), so the runtime replaces Win32, Direct3D 8/9,
DirectSound and Storm. The release ships only reFrozen's own tools (the recompiler, the runtime and
the native installer): the game is installed and recompiled on your Mac, from your own copy. See
[How it works](docs/how-it-works.md).

## Contributing and security

See [CONTRIBUTING.md](CONTRIBUTING.md). Report security problems privately, as described in
[SECURITY.md](SECURITY.md).

## Licence

reFrozen is free software under the GNU General Public License, version 3 or (at your option) any
later version (GPL-3.0-or-later): see [COPYING](COPYING) and [NOTICE](NOTICE). Third-party
components and their licences are listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
