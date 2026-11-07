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
