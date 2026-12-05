#!/usr/bin/env bash
# Render EEVEE Next mid-shot still for EVERY SINGLE ONE of the 29 shots + build contact sheets.
# Also measures per-frame EEVEE Next CPU timing so we pick optimal full-render settings.
set -euo pipefail
export PATH="/home/antigravity/.local/bin:$PATH"
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
P="$REPO/projects/isla_san_juan"
W="$P/Claude/blender"
OUT="$W/stills"
SC="${1:-0.75}"
SMP="${2:-2}"
SCENE="${3:-scene_fast.py}"
mkdir -p "$OUT" "$P/Claude/sheet"

# Mid-shot frame for all 29 shots (grouped by set so f_drive unlinks unused sets cleanly!)
M_MANILA="22,69,114,159,202,244,610,656,695,746"
M_EUROPE="295,347,389,426,472,522,565"
M_SEA="796,832,860,890,924"
M_EXAM="975,1034,1082,1131"
M_FIN="1187,1242,1299"

for pair in "manila:$M_MANILA" "europe:$M_EUROPE" "sea:$M_SEA" "exam:$M_EXAM" "fin:$M_FIN"; do
  tag="${pair%%:*}"
  frs="${pair#*:}"
  echo "=== STILLS $tag ($frs) scale=$SC samples=$SMP scene=$SCENE ==="
  LP_NUM_THREADS=1 xvfb-run -a blender -b -t 1 --python-exit-code 1 -P "$W/$SCENE" -- \
    --data "$W/data" --out "$OUT" --frames "$frs" \
    --engine EEVEE --scale "$SC" --samples "$SMP" --resume
done

python3 - <<PY
import glob, os
from PIL import Image, ImageDraw
stills = sorted(glob.glob("$OUT/f*.jpg"))
print("Building contact sheets for", len(stills), "mid-shot stills...")
# Two crisp readable sheets: 15 stills (5x3) + 14 stills (5x3)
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
