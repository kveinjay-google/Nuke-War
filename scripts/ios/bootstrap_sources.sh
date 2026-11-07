#!/usr/bin/env bash
# Fresh checkouts only. Existing checkouts are inspected, never reset or cleaned.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
mkdir -p tools
BASE=ad1b16b30b3cc049e47a1ebbf96e8066b32191e1
if [[ ! -e tools/x86recomp ]]; then
  git clone https://github.com/JTM-rootstorm/x86recomp.git tools/x86recomp
  git -C tools/x86recomp checkout -b refrozen "$BASE"
  for patch in "$ROOT"/patches/x86recomp/*.patch; do
    git -C tools/x86recomp apply "$patch"
  done
else
  git -C tools/x86recomp merge-base --is-ancestor "$BASE" HEAD
  test -f tools/x86recomp/src/runtime/stack_ios.S || {
    echo 'Existing checkout lacks iOS patch; inspect and apply 0023 before building.' >&2; exit 1;
  }
fi
SDL=a8589a84226a6202831a3d49ff4edda4acab9acd
if [[ ! -e tools/SDL ]]; then
  git clone --branch release-3.2.24 https://github.com/libsdl-org/SDL.git tools/SDL
fi
test "$(git -C tools/SDL rev-parse HEAD)" = "$SDL" || {
  echo 'SDL checkout differs from probe pin; preserve and inspect it.' >&2; exit 1;
}
cmake -S platform/host -B build/host-tools -G Ninja -DCMAKE_BUILD_TYPE=Release
python3 scripts/ios/run_bounded.py --seconds 600 --threads 96 cmake --build build/host-tools --parallel 2
