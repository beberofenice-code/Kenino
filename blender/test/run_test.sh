#!/usr/bin/env bash
# Headless end-to-end Blender test: story_test.js -> export.mjs -> build.py -> Blender 4.2+ EEVEE still.
#   bash blender/test/run_test.sh [workdir] [frame]      (default frame 30; writes <workdir>/frames/fNNNN.jpg)
set -e
REPO="$(cd "$(dirname "$0")/../.." && pwd)"; W="${1:-$(mktemp -d)}"; F="${2:-30}"
mkdir -p "$W/web" "$W/node_modules"
cp "$REPO"/blender/web/* "$W/web/"; cp "$REPO/blender/test/story_test.js" "$W/web/story.js"
# toon.js exactly as tools/build_toon.py bundles it: toonbase + LOCKED rick.js + rick_ext.js
cat "$REPO/engine/web/toonbase.js" "$REPO/characters/rick.js" "$REPO/characters/rick_ext.js" > "$W/web/toon.js"
[ -e "$W/node_modules/playwright" ] || ln -sf "$(npm root -g)/playwright" "$W/node_modules/playwright"
cp "$REPO/blender/export.mjs" "$W/"
( cd "$W" && node export.mjs data "$F" "$F" )
python3 "$REPO/blender/build.py" "$W/scene.py"
BL="${BLENDER:-blender}"; RUN=""; [ -z "$DISPLAY" ] && command -v xvfb-run >/dev/null && RUN="xvfb-run -a"
( cd "$W" && $RUN "$BL" -b -P scene.py -- --data data --out frames --frames "$F" --engine EEVEE --samples 32 )
OUTF="$W/frames/f$(printf %04d "$F").jpg"
[ -s "$OUTF" ] || { echo "FAIL: Blender produced no $OUTF"; exit 1; }
echo "OK: $OUTF"
