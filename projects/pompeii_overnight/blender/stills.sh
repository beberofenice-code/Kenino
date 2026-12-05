#!/usr/bin/env bash
# Render EEVEE Next mid-shot stills for ALL 26 shots (+ frame 0) + build contact sheets.
set -euo pipefail
export PATH="/home/antigravity/.local/bin:$PATH"
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
P="$REPO/projects/pompeii_overnight"
W="$P/Claude/blender"
OUT="$W/stills"
SC="${1:-0.5}"
SMP="${2:-2}"
SCENE="${3:-scene_fast.py}"
mkdir -p "$OUT" "$P/Claude/sheet"

M_STREET="0,27,100,278,320,484,523,575,626"
M_ASH="155,679,724,785,834"
M_BAKERY="218,886,930"
M_VINE="355,390,435"
M_DAWN="979,1022,1072"
M_DIG="1125,1172,1212,1250"

for pair in "street:$M_STREET" "ash:$M_ASH" "bakery:$M_BAKERY" "vine:$M_VINE" "dawn:$M_DAWN" "dig:$M_DIG"; do
  tag="${pair%%:*}"
  frs="${pair#*:}"
  echo "=== STILLS $tag ($frs) scale=$SC samples=$SMP scene=$SCENE ==="
  LP_NUM_THREADS=1 xvfb-run -a blender -b -t 1 --python-exit-code 1 -P "$W/$SCENE" -- \
    --data "$W/data" --out "$OUT" --frames "$frs" \
    --engine EEVEE --scale "$SC" --samples "$SMP" --resume 2>&1 | tee /tmp/pom_stills_last.log | grep -E "unlinked|Saved|done|Error|Traceback|NameError"
done

python3 - <<PY
import glob, os
from PIL import Image, ImageDraw
stills = sorted(glob.glob("$OUT/f*.jpg"))
print("Building contact sheets for", len(stills), "stills...")
for idx, chunk in enumerate([stills[:15], stills[15:]], 1):
    cols, rows = 5, 3
    tw, th = 360, 640
    canvas = Image.new("RGB", (cols * tw, rows * th), (18, 18, 22))
    draw = ImageDraw.Draw(canvas)
    for k, p in enumerate(chunk):
        im = Image.open(p).resize((tw, th), Image.Resampling.LANCZOS)
        r, c = divmod(k, cols)
        canvas.paste(im, (c * tw, r * th))
        lbl = os.path.basename(p).replace(".jpg", "")
        draw.rectangle([c * tw + 6, r * th + 6, c * tw + 110, r * th + 34], fill=(0, 0, 0))
        draw.text((c * tw + 14, r * th + 12), lbl, fill=(255, 240, 120))
    outp = f"$P/Claude/sheet/midshots_p{idx}.jpg"
    canvas.save(outp, quality=90)
    print("WROTE", outp)
PY
