#!/usr/bin/env bash
# Render a still from the exact middle of EVERY ONE of the 42 shots + build labelled contact sheet.
# Usage: bash projects/orange_juice_jackpot/blender/stills.sh [EEVEE|WORKBENCH] [scale] [samples]
set -euo pipefail
export PATH="/home/antigravity/.local/bin:$PATH"
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
P="$REPO/projects/orange_juice_jackpot"
W="$P/Claude/blender"
ENG="${1:-WORKBENCH}"
SC="${2:-0.4}"
SMP="${3:-8}"
OUT="$W/stills_${ENG,,}"
mkdir -p "$OUT"

MIDS=$(python3 - <<PY
import re
s = open("$P/web/story.js").read()
mids = [str((int(a) + int(b)) // 2) for _, a, b in re.findall(r"id:\s*'([^']+)',\s*a:\s*(\d+),\s*b:\s*(\d+)", s)]
print(",".join(mids))
PY
)
echo "Rendering 42 mid-shot stills ($ENG, scale=$SC, samples=$SMP): $MIDS"
xvfb-run -a blender -b --python-exit-code 1 -P "$W/scene.py" -- --data "$W/data" --out "$OUT" --frames "$MIDS" --engine "$ENG" --scale "$SC" --samples "$SMP" --resume

python3 - <<PY
import glob, re, os
from PIL import Image, ImageDraw
s = open("$P/web/story.js").read()
shots = [(sid, (int(a)+int(b))//2, int(a), int(b)) for sid, a, b in re.findall(r"id:\s*'([^']+)',\s*a:\s*(\d+),\s*b:\s*(\d+)", s)]
cols = 7
cw, ch = 270, 480
rows = (len(shots) + cols - 1) // cols
sh = Image.new("RGB", (cw * cols, ch * rows), (20, 20, 24))
dr = ImageDraw.Draw(sh)
for i, (sid, mid, a, b) in enumerate(shots):
    fp = f"$OUT/f{mid:04d}.jpg"
    if not os.path.exists(fp):
        continue
    im = Image.open(fp).resize((cw, ch), Image.Resampling.LANCZOS)
    x0, y0 = (i % cols) * cw, (i // cols) * ch
    sh.paste(im, (x0, y0))
    dr.rectangle([x0, y0, x0 + cw, y0 + 28], fill=(16, 16, 22))
    dr.text((x0 + 8, y0 + 7), f"{i+1:02d} {sid} (f{mid})", fill=(255, 226, 92))
out_sheet = "$W/contact_${ENG,,}.jpg"
sh.save(out_sheet, quality=90)
print("WROTE:", out_sheet, f"({len(shots)} shots)")
PY
