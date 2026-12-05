#!/usr/bin/env bash
# Render EEVEE Next mid-shot still for all 26 shots + build contact sheets (660p default).
set -euo pipefail
export PATH="/home/antigravity/.local/bin:$PATH"
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
P="$REPO/projects/bayan_walang_araw"
W="$P/Claude/blender"
OUT="$W/stills"
SC="${1:-0.75}"
SMP="${2:-2}"
SCENE="${3:-scene_fast.py}"
mkdir -p "$OUT" "$P/Claude/sheet"

M_VALLEY="26,84,145,184,217,258,298,339,381,558,604"
M_CABLE="430,478,518"
M_KAFE="648,708,765"
M_CLASS="820,860,905"
M_FIN="952,1006,1062,1102,1143,1178"

for pair in "valley:$M_VALLEY" "cable:$M_CABLE" "kafe:$M_KAFE" "class:$M_CLASS" "fin:$M_FIN"; do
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
