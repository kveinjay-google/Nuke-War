#!/usr/bin/env bash
# Independent Ghidra coverage evidence; never regenerates pinned lift symbols.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
: "${JAVA_HOME:?Set JAVA_HOME to the local JDK 25 Contents/Home}"
: "${RF_GHIDRA_HOME:?Set RF_GHIDRA_HOME to the local Ghidra 12.2 directory}"
# Official releases omit macOS native components. Headless may log an ERROR
# and still exit zero, so refuse incomplete installations before creating output.
if [[ "$(uname -s):$(uname -m)" == Darwin:arm64 ]]; then
  native="$RF_GHIDRA_HOME/Ghidra/Features/Decompiler"
  [[ -x "$native/os/mac_arm_64/decompile" || -x "$native/build/os/mac_arm_64/decompile" ]] || {
    echo 'Missing Ghidra mac_arm_64 native decompiler; build native components first.' >&2
    exit 1
  }
fi
INSTALL="${1:-game/ios-input-126a}"
OUT="${2:-game/ghidra-ios-evidence}"
[[ ! -e "$OUT" ]] || { echo 'Choose a new evidence directory' >&2; exit 1; }
INSTALL="$(cd "$INSTALL" && pwd)"
mkdir -p "$OUT/project"
OUT="$(cd "$OUT" && pwd)"
export GHIDRA_HEADLESS_MAXMEM=6G
export JAVA_TOOL_OPTIONS='-XX:ActiveProcessorCount=2 -XX:ParallelGCThreads=2 -XX:ConcGCThreads=1'
MODULES=("war3.exe:war3" "game.dll:game" "Storm.dll:storm" "Mss32.dll:mss32" "msvcr80.dll:msvcr80" "ijl15.dll:ijl15"
 "redist/miles/Mp3dec.asi:mp3dec_asi" "redist/miles/Mssfast.m3d:mssfast_m3d"
 "redist/miles/Msseax2.m3d:msseax2_m3d" "redist/miles/Mssdolby.m3d:mssdolby_m3d" "redist/miles/Reverb3.flt:reverb3_flt")
for module in "${MODULES[@]}"; do
  file="${module%%:*}" name="${module##*:}"
  mkdir -p "$OUT/$name"
  python3 scripts/ios/run_bounded.py --seconds 1800 --threads 96 \
    "$RF_GHIDRA_HOME/support/analyzeHeadless" "$OUT/project" "$name" \
    -import "$INSTALL/$file" -max-cpu 2 -analysisTimeoutPerFile 1200 \
    -scriptPath "$ROOT/scripts/ghidra" -postScript ExportInstructions.java "$OUT/$name" \
    > "$OUT/$name/analysis.log" 2>&1
  if rg -n -i '(^|[[:space:]])ERROR[[:space:]]|analysis.*timed out|analysis.*timeout.*exceeded' "$OUT/$name/analysis.log"; then
    echo "Incomplete analysis for $name; preserve evidence and investigate." >&2
    exit 1
  fi
  test -s "$OUT/$name/instructions.tsv"
  test -s "$OUT/$name/noncode.tsv"
done
