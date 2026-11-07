#!/usr/bin/env bash
# Separate Mac/iPhoneOS graphics dependency builds; never reuse a target prefix.
# Source archive pins match scripts/release/build_deps.sh.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
SRC="$(cd "${1:?source archive directory required}" && pwd)"
PREFIX="${2:?new absolute install prefix required}"
PLATFORM="${3:-macos}"
case "$PLATFORM" in
  macos) SDK=macosx; DEPLOYMENT=14.0; BINARIES=ON ;;
  ios) SDK=iphoneos; DEPLOYMENT=16.0; BINARIES=OFF ;;
  *) echo 'Platform must be macos or ios' >&2; exit 1 ;;
esac
[[ "$PREFIX" = /* && ! -e "$PREFIX" ]] || { echo 'Choose a new absolute prefix' >&2; exit 1; }
# Verify every input before creating the prefix or unpacking anything.
while read -r file sha; do
  [[ "$(shasum -a 256 "$SRC/$file" | cut -c1-64)" = "$sha" ]] || {
    echo "Checksum mismatch: $file" >&2; exit 1;
  }
done <<'PINS'
glslang-16.6.0.tar.gz 9c09b901149c729df745057dafa815278aaa101b84d2b6e14f16a42de52f97f2
spirv-tools-vulkan-sdk-1.4.363.0.tar.gz e6c83a215538fbfd265ccf398d3877985055df1273dbed73912bd05307664688
spirv-headers-vulkan-sdk-1.4.363.0.tar.gz 5b3a0d099f5c7649e29c0938476c462e71d66ad89a0bde42fa1ba3eb476956c9
spirv-cross-vulkan-sdk-1.4.363.0.tar.gz f708982e88b763ef5b0394ed468fc2c3628f68cdab89f2e7a946cd628c04e721
PINS
mkdir -p "$PREFIX/.sources"
COMMON=(-G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX="$PREFIX"
  -DCMAKE_OSX_ARCHITECTURES=arm64 -DCMAKE_OSX_DEPLOYMENT_TARGET="$DEPLOYMENT"
  -DCMAKE_OSX_SYSROOT="$(xcrun --sdk "$SDK" --show-sdk-path)"
  -DCMAKE_PREFIX_PATH="$PREFIX" -DCMAKE_IGNORE_PREFIX_PATH=/opt/homebrew
  -DCMAKE_FIND_FRAMEWORK=LAST -DBUILD_SHARED_LIBS=OFF)
if [[ "$PLATFORM" = ios ]]; then
  COMMON+=(-DCMAKE_SYSTEM_NAME=iOS -DCMAKE_TRY_COMPILE_TARGET_TYPE=STATIC_LIBRARY
    -DCMAKE_FIND_ROOT_PATH="$PREFIX"
    -DCMAKE_XCODE_ATTRIBUTE_CODE_SIGNING_ALLOWED=NO)
fi
unpack() {
  mkdir "$PREFIX/.sources/$2"
  tar -xf "$SRC/$1" -C "$PREFIX/.sources/$2" --strip-components 1
}
build() {
  local name="$1"; shift
  local source="$PREFIX/.sources/$name"
  cmake -S "$source" -B "$source/_build" "${COMMON[@]}" "$@" > "$source/configure.log" 2>&1
  /opt/homebrew/bin/python3 -I "$ROOT/scripts/ios/run_bounded.py" --seconds 1800 --threads 64 \
    cmake --build "$source/_build" --parallel 2 > "$source/build.log" 2>&1
  cmake --install "$source/_build" > "$source/install.log" 2>&1
  echo "Built $PLATFORM arm64 $name"
}
unpack spirv-headers-vulkan-sdk-1.4.363.0.tar.gz headers
build headers
unpack spirv-tools-vulkan-sdk-1.4.363.0.tar.gz tools
build tools -DSPIRV-Headers_SOURCE_DIR="$PREFIX/.sources/headers" \
  -DSPIRV_SKIP_TESTS=ON -DSPIRV_SKIP_EXECUTABLES=ON -DSPIRV_WERROR=OFF
unpack glslang-16.6.0.tar.gz glslang
build glslang -DGLSLANG_TESTS=OFF -DENABLE_OPT=ON -DALLOW_EXTERNAL_SPIRV_TOOLS=ON \
  -DENABLE_GLSLANG_BINARIES="$BINARIES"
unpack spirv-cross-vulkan-sdk-1.4.363.0.tar.gz cross
build cross -DSPIRV_CROSS_SHARED=OFF -DSPIRV_CROSS_STATIC=ON -DSPIRV_CROSS_CLI="$BINARIES" \
  -DSPIRV_CROSS_ENABLE_TESTS=OFF
