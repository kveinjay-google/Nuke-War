#!/usr/bin/env bash
# iPhoneOS only: pinned SDL, FFmpeg decoders and LLVM Demangle, never host libs.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
PREFIX="$ROOT/tools/ios-media"
SDK="$(xcrun --sdk iphoneos --show-sdk-path)"
verify() {
  [[ "$(shasum -a 256 "tools/macos-deps-archives/$1" | cut -c1-64)" = "$2" ]] || {
    echo "Source checksum mismatch: $1" >&2; exit 1;
  }
}
verify SDL3-3.4.18.tar.gz 9c75cf16330322c217dedd2e0609f1124f1b54b8633e763467b4684d0f4334a3
# Same 8.1.1 source as installed Mac baseline; pin from its retained brew formula.
verify ffmpeg-8.1.1.tar.xz b6863adde98898f42602017462871b5f6333e65aec803fdd7a6308639c52edf3
mkdir -p "$PREFIX/.sources"
for source in SDL3-3.4.18 ffmpeg-8.1.1; do
  if [[ ! -e "$PREFIX/.sources/$source" ]]; then
    mkdir "$PREFIX/.sources/$source"
    if [[ "$source" = SDL* ]]; then ext=tar.gz; else ext=tar.xz; fi
    tar -xf "tools/macos-deps-archives/$source.$ext" -C "$PREFIX/.sources/$source" --strip-components 1
  fi
done
# iOS-only, opt-in completion diagnostics. Reuse the pinned source/cache, and
# reject a partial/conflicting patch instead of silently building another tree.
SDL_SOURCE="$PREFIX/.sources/SDL3-3.4.18"
PRESENTED_ONLY_PATCH="$ROOT/patches/sdl3/0010-ios-independent-presented-feedback.patch"
PRESENTED_ONLY_APPLIED=0
if git -C "$SDL_SOURCE" apply --reverse --check "$PRESENTED_ONLY_PATCH" 2>/dev/null; then
  PRESENTED_ONLY_APPLIED=1
  # Check the superseded patch in an isolated copy. Checking only 0010's
  # allocation hunk would miss a truncated header or missing 0009 callback.
  # Keep this small build receipt; never unapply patches in the live source.
  SDL_PATCH_CHECK="$(mktemp -d "$ROOT/build/ios-sdl-patch-check.XXXXXX")"
  mkdir -p "$SDL_PATCH_CHECK/src/gpu/metal"
  for SDL_PATCH_FILE in SDL_gpu_metal.m SDL_nukewar_presented.h SDL_nukewar_presented_objc.h; do
    cp "$SDL_SOURCE/src/gpu/metal/$SDL_PATCH_FILE" "$SDL_PATCH_CHECK/src/gpu/metal/$SDL_PATCH_FILE"
  done
  git -C "$SDL_PATCH_CHECK" apply --reverse "$PRESENTED_ONLY_PATCH"
  git -C "$SDL_PATCH_CHECK" apply --reverse --check "$ROOT/patches/sdl3/0009-ios-presented-feedback.patch"
fi
for TIMING_PATCH in "$ROOT/patches/sdl3/0008-ios-metal-completion-timing.patch" \
                    "$ROOT/patches/sdl3/0009-ios-presented-feedback.patch"; do
  # 0010 intentionally replaces 0009's allocation condition. Its reverse
  # check verifies that superseding hunk; do not reapply the older condition.
  if [[ "$PRESENTED_ONLY_APPLIED" = 1 && "$TIMING_PATCH" = */0009-ios-presented-feedback.patch ]]; then
    continue
  fi
  if ! git -C "$SDL_SOURCE" apply --reverse --check "$TIMING_PATCH" 2>/dev/null; then
    git -C "$SDL_SOURCE" apply --check "$TIMING_PATCH"
    git -C "$SDL_SOURCE" apply "$TIMING_PATCH"
  fi
done
if [[ "$PRESENTED_ONLY_APPLIED" = 0 ]]; then
  git -C "$SDL_SOURCE" apply --check "$PRESENTED_ONLY_PATCH"
  git -C "$SDL_SOURCE" apply "$PRESENTED_ONLY_PATCH"
fi
cmake -S "$PREFIX/.sources/SDL3-3.4.18" -B build/ios-sdl-runtime -G Ninja \
  -DCMAKE_SYSTEM_NAME=iOS -DCMAKE_OSX_SYSROOT="$SDK" -DCMAKE_OSX_ARCHITECTURES=arm64 \
  -DCMAKE_OSX_DEPLOYMENT_TARGET=16.0 -DCMAKE_INSTALL_PREFIX="$PREFIX" \
  -DSDL_SHARED=OFF -DSDL_STATIC=ON -DSDL_TEST_LIBRARY=OFF -DSDL_TESTS=OFF \
  -DSDL_EXAMPLES=OFF -DCMAKE_BUILD_TYPE=Release > build/ios-sdl-runtime-configure.log 2>&1
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 64 \
  cmake --build build/ios-sdl-runtime --parallel 2 > build/ios-sdl-runtime-build.log 2>&1
cmake --install build/ios-sdl-runtime > build/ios-sdl-runtime-install.log 2>&1
FF="$PREFIX/.sources/ffmpeg-8.1.1"
# FFmpeg configure/make reject whitespace in source/build paths. Keep one
# validated alias to this checkout; do not copy or change the source tree.
ALIAS="${HOME}/.cache/refrozen-ios-workspace"
mkdir -p "$(dirname "$ALIAS")"
if [[ ! -e "$ALIAS" ]]; then ln -s "$ROOT" "$ALIAS"; fi
[[ "$(cd "$ALIAS" && pwd -P)" = "$ROOT" ]] || { echo 'FFmpeg alias belongs to another checkout' >&2; exit 1; }
FF="$ALIAS/tools/ios-media/.sources/ffmpeg-8.1.1"
mkdir -p build/ios-ffmpeg
(
  cd "$ALIAS/build/ios-ffmpeg"
  "$FF/configure" --prefix="$ALIAS/tools/ios-media" --target-os=darwin --arch=aarch64 \
    --enable-cross-compile --sysroot="$SDK" --cc="$(xcrun --sdk iphoneos --find clang)" \
    --extra-cflags="-arch arm64 -miphoneos-version-min=16.0" \
    --extra-ldflags="-arch arm64 -miphoneos-version-min=16.0" \
    --disable-shared --enable-static --disable-programs --disable-doc \
    --disable-autodetect --disable-network --disable-everything \
    --enable-avcodec --enable-avformat --enable-avutil --enable-swscale \
    --enable-decoder=mp3,mp3float,bink,binkaudio_dct,binkaudio_rdft \
    --enable-parser=mpegaudio --enable-demuxer=bink --enable-protocol=file \
    > configure.log 2>&1
)
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 64 \
  make -C "$ALIAS/build/ios-ffmpeg" -j2 > build/ios-ffmpeg/build.log 2>&1
make -C "$ALIAS/build/ios-ffmpeg" install > build/ios-ffmpeg/install.log 2>&1
cmake -S platform/host/demangle -B build/ios-demangle -G Ninja \
  -DCMAKE_SYSTEM_NAME=iOS -DCMAKE_OSX_SYSROOT="$SDK" -DCMAKE_OSX_ARCHITECTURES=arm64 \
  -DCMAKE_OSX_DEPLOYMENT_TARGET=16.0 -DCMAKE_TRY_COMPILE_TARGET_TYPE=STATIC_LIBRARY \
  -DCMAKE_BUILD_TYPE=Release -DRF_LLVM_SOURCE="$ROOT/tools/llvm-demangle-23.1.4-connected" \
  -DCMAKE_INSTALL_PREFIX="$ROOT/tools/ios-llvm" > build/ios-demangle-configure.log 2>&1
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 300 --threads 32 \
  cmake --build build/ios-demangle --parallel 2 > build/ios-demangle-build.log 2>&1
cmake --install build/ios-demangle > build/ios-demangle-install.log 2>&1
