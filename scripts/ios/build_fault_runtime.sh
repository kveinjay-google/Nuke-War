#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
mkdir -p build/ios-fault-runtime
# Recreate the exact self-authored PE and generated functions through the
# existing real host regression. No game binaries or game output are copied.
/opt/homebrew/bin/python3 -I tests/test_ios_fault_boundary.py > build/ios-fault-runtime/host-fixture.log 2>&1
export PKG_CONFIG_LIBDIR="$ROOT/tools/ios-media/lib/pkgconfig"
export PKG_CONFIG_PATH=""
cmake -S platform/ios/fault-runtime -B build/ios-fault-runtime -G Ninja \
  -DCMAKE_SYSTEM_NAME=iOS -DCMAKE_OSX_SYSROOT="$(xcrun --sdk iphoneos --show-sdk-path)" \
  -DCMAKE_OSX_ARCHITECTURES=arm64 -DCMAKE_OSX_DEPLOYMENT_TARGET=16.0 \
  -DCMAKE_BUILD_TYPE=Release -DCMAKE_INTERPROCEDURAL_OPTIMIZATION=ON \
  -DCMAKE_TRY_COMPILE_TARGET_TYPE=STATIC_LIBRARY \
  -DCMAKE_PREFIX_PATH="$ROOT/tools/ios-media;$ROOT/tools/ios-graphics" \
  -DCMAKE_FIND_ROOT_PATH="$ROOT/tools/ios-media;$ROOT/tools/ios-graphics;$ROOT/tools/ios-llvm" \
  -DCMAKE_IGNORE_PREFIX_PATH=/opt/homebrew \
  -DFAULT_FIXTURE="$ROOT/build/fault-runtime/generated" \
  -DRECOMP_LLVM_ROOT="$ROOT/tools/ios-llvm" \
  -DRECOMP_GLSLANG="$ROOT/tools/macos-graphics/bin/glslangValidator" \
  -DRECOMP_SPIRV_CROSS="$ROOT/tools/macos-graphics/bin/spirv-cross" \
  -DFETCHCONTENT_SOURCE_DIR_SOFTFLOAT="$ROOT/build/macos-baseline/_deps/softfloat-src" \
  > build/ios-fault-runtime/configure.log 2>&1
/opt/homebrew/bin/python3 -I scripts/ios/stamp_fault_runtime.py build/ios-fault-runtime
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 32 \
  cmake --build build/ios-fault-runtime --target ReFrozenFaultRuntime --parallel 2 \
  > build/ios-fault-runtime/build.log 2>&1
/opt/homebrew/bin/python3 -I scripts/ios/verify_fault_runtime.py build/ios-fault-runtime
printf '%s\n' 'Unsigned fixture: build/ios-fault-runtime/ReFrozenFaultRuntime.app'
