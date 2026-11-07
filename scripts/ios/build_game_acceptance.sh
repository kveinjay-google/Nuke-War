#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
OUT="$ROOT/build/ios-game-acceptance"
mkdir -p "$OUT"
xcodegen generate --spec platform/ios/game-acceptance/project.yml --project "$OUT" > "$OUT/generate.log" 2>&1
BUILD_RESULT="$OUT/build-$(date -u +%Y%m%dT%H%M%SZ).xcresult"
printf '%s\n' "$BUILD_RESULT" > "$OUT/latest-build-xcresult.txt"
# Build-only generic iPhoneOS destination never installs or launches a device.
python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 128 \
  xcodebuild -project "$OUT/ReFrozenGameAcceptance.xcodeproj" -scheme ReFrozenGameAcceptance \
  -configuration Debug -sdk iphoneos -destination 'generic/platform=iOS' \
  -derivedDataPath "$OUT/DerivedData" -resultBundlePath "$BUILD_RESULT" -jobs 2 CODE_SIGNING_ALLOWED=NO build-for-testing \
  > "$OUT/build.log" 2>&1

SIGN_COMMAND=(python3 -I platform/ios/game-acceptance/sign_and_verify.py)
if [[ -n "${REFROZEN_ACCEPTANCE_DEVICE_UDID:-}" ]]; then
  SIGN_COMMAND+=(--device-udid "$REFROZEN_ACCEPTANCE_DEVICE_UDID")
fi
"${SIGN_COMMAND[@]}" > "$OUT/sign-and-verify.log" 2>&1
printf '%s\n' "Built/signed only; no device run: $OUT/build-report.json"
