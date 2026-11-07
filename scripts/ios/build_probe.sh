#!/usr/bin/env bash
# Unsigned build; optional explicit signing identity/profile. No account mutation.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
cmake -S tools/SDL -B build/ios-sdl -G Ninja -DCMAKE_SYSTEM_NAME=iOS \
  -DCMAKE_OSX_SYSROOT=iphoneos -DCMAKE_OSX_ARCHITECTURES=arm64 \
  -DCMAKE_OSX_DEPLOYMENT_TARGET=16.0 -DSDL_SHARED=OFF -DSDL_STATIC=ON \
  -DSDL_TESTS=OFF -DCMAKE_BUILD_TYPE=Release
python3 scripts/ios/run_bounded.py --seconds 1800 --threads 96 cmake --build build/ios-sdl --parallel 2
xcodegen generate --spec platform/ios/project.yml
python3 scripts/ios/run_bounded.py --seconds 600 --threads 128 \
  xcodebuild -project platform/ios/ReFrozenProbe.xcodeproj -scheme ReFrozenProbe \
  -configuration Debug -sdk iphoneos -destination generic/platform=iOS \
  -derivedDataPath build/ios-probe CODE_SIGNING_ALLOWED=NO -jobs 2 build
if [[ -n "${RF_SIGN_IDENTITY:-}" && -n "${RF_PROFILE:-}" ]]; then
  python3 -I scripts/ios/sign_probe.py --profile "$RF_PROFILE" --identity "$RF_SIGN_IDENTITY"
fi
