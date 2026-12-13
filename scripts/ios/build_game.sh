#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
# pkg-config must not discover Homebrew's Mac FFmpeg when cross compiling.
export PKG_CONFIG_LIBDIR="$ROOT/tools/ios-media/lib/pkgconfig"
export PKG_CONFIG_PATH=""
# Optional explicit certificate; every ordinary build remains launch-pending.
# Keep the provenance-checked generated directory identical for stamping and
# compilation. A fresh emitter validation can use a new cache without replacing
# the previously verified generated code.
# Resolve before stamping/configuring: never silently switch a populated cache.
# A separately selected SDK must have its own object cache. DEVELOPER_DIR
# also selects the clang/ld tools used by the system compiler shims.
BUILD_DIR="${RF_IOS_BUILD_DIR:-build/ios-game}"
RF_GENERATED="$(/opt/homebrew/bin/python3 -I scripts/ios/build_settings.py --root "$ROOT" --cache "$BUILD_DIR/CMakeCache.txt" --field generated)"
RF_FAULTABLE_MEMORY="$(/opt/homebrew/bin/python3 -I scripts/ios/build_settings.py --root "$ROOT" --cache "$BUILD_DIR/CMakeCache.txt" --field faultable)"
mkdir -p "$BUILD_DIR"
STAMP_ARGS=(game/ios-input-126a "$BUILD_DIR/compiled-inputs.json" --generated "$RF_GENERATED" --guest-locale zh-CN)
if [[ $# -gt 0 ]]; then
  [[ $# -eq 2 && "$1" = --certificate ]] || { echo 'usage: build_game.sh [--certificate FILE]' >&2; exit 2; }
  STAMP_ARGS+=(--certificate "$2")
fi
/opt/homebrew/bin/python3 -I scripts/ios/stamp_game_inputs.py "${STAMP_ARGS[@]}"
cmake -S platform/ios/game -B "$BUILD_DIR" -G Ninja \
  -DCMAKE_SYSTEM_NAME=iOS -DCMAKE_OSX_SYSROOT="$(xcrun --sdk iphoneos --show-sdk-path)" \
  -DCMAKE_OSX_ARCHITECTURES=arm64 -DCMAKE_OSX_DEPLOYMENT_TARGET=16.0 \
  -DCMAKE_BUILD_TYPE=RelWithDebInfo -DCMAKE_INTERPROCEDURAL_OPTIMIZATION=OFF \
  -DCMAKE_EXPORT_COMPILE_COMMANDS=ON \
  -DCMAKE_TRY_COMPILE_TARGET_TYPE=STATIC_LIBRARY \
  -DCMAKE_PREFIX_PATH="$ROOT/tools/ios-media;$ROOT/tools/ios-graphics" \
  -DCMAKE_FIND_ROOT_PATH="$ROOT/tools/ios-media;$ROOT/tools/ios-graphics;$ROOT/tools/ios-llvm" \
  -DCMAKE_IGNORE_PREFIX_PATH=/opt/homebrew \
  -DRECOMP_FAULTABLE_MEMORY="$RF_FAULTABLE_MEMORY" \
  -DREFROZEN_GENERATED="$RF_GENERATED" \
  -DRECOMP_LLVM_ROOT="$ROOT/tools/ios-llvm" \
  -DRECOMP_GLSLANG="$ROOT/tools/macos-graphics/bin/glslangValidator" \
  -DRECOMP_SPIRV_CROSS="$ROOT/tools/macos-graphics/bin/spirv-cross" \
  -DFETCHCONTENT_SOURCE_DIR_SOFTFLOAT="$ROOT/build/macos-baseline/_deps/softfloat-src" \
  > "${BUILD_DIR}-configure.log" 2>&1
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 64 \
  cmake --build "$BUILD_DIR" --target ReFrozenIOS --parallel 2 > "${BUILD_DIR}-build.log" 2>&1
