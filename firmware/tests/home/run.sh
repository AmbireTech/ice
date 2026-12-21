#!/usr/bin/env bash
# Runs the home screen on this computer (main.rs) and tiles its screens into
# one sheet, the design first. Usage: firmware/tests/home/run.sh [output folder]
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd -P)"
out="${1:-$(mktemp -d)}"
mkdir -p "$out"
rustc --edition 2021 -O --cfg 'feature="ambire_airgap"' -o "$out/home" "$here/main.rs"
"$out/home" "$out"
python3 - "$out" <<'PY'
import glob, sys
from PIL import Image
files = sorted(glob.glob(f"{sys.argv[1]}/*.ppm"))
sheet = Image.new("RGB", (8 * 250, -(-len(files) // 8) * 330))
for i, f in enumerate(files):
    sheet.paste(Image.open(f), (i % 8 * 250, i // 8 * 330))
sheet.save(f"{sys.argv[1]}/sheet.png")
print(f"{sys.argv[1]}/sheet.png")
PY
