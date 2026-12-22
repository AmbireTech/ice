#!/usr/bin/env bash
# Shows every kind of screen as our firmware draws it, and checks the home
# screen's navigation: builds the emulator
# (board ambire_emu), opens the screens (screens.py) and tiles them into sheets,
# in a new folder under firmware/out/screens/.
# Usage: firmware/tests/screens/run.sh [name]     NOBUILD=1 skips the build
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd -P)"
fw="$(cd "$here/../.." && pwd -P)"
run="out/screens/${1:-run}-$(date +%H%M%S)"
mkdir -p "$fw/$run"
cmd="cd core/src && SDL_VIDEODRIVER=dummy TREZOR_DISABLE_ANIMATION=1 TREZOR_PROFILE_DIR=/tmp MICROPYPATH=.frozen:/repo/firmware/trezor-firmware/core/src ../build/artifacts/T3T2/firmware-emu -O0 -X heapsize=20M /repo/firmware/tests/screens/screens.py /repo/firmware/$run/"
if [ -z "${NOBUILD:-}" ]; then
  # without rustc's incremental cache, which made it crash
  cmd="CARGO_INCREMENTAL=0 xtask build firmware --emulator -m T3T2 -b ambire_emu --debug-link && $cmd"
fi
"$fw/docker-build.sh" -- "$cmd"
python3 - "$fw/$run" <<'PY'
import glob, sys
from PIL import Image
files = sorted(glob.glob(f"{sys.argv[1]}/*.png"))
for part in range(0, len(files), 24):
    some = files[part:part + 24]
    sheet = Image.new("RGB", (8 * 250, -(-len(some) // 8) * 330), (70, 70, 70))
    for i, f in enumerate(some):
        sheet.paste(Image.open(f).convert("RGB"), (i % 8 * 250, i // 8 * 330))
    sheet.save(f"{sys.argv[1]}/sheet{part // 24}.png")
print(len(files), "screens in", sys.argv[1])
PY
