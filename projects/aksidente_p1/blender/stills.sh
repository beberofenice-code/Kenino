#!/usr/bin/env bash
# Quick mid-shot stills: bash stills.sh "77,205,..." outdir [scale] [samples]
set -e
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"; P="$REPO/projects/aksidente_p1"; W="$P/Claude/blender"
cp "$REPO"/blender/web/* "$W/web/"; cp "$P/web/story.js" "$P/web/textures.js" "$W/web/"
python3 "$REPO/tools/build_toon.py" "$P" >/dev/null && cp "$P/web/toon.js" "$W/web/"
cp "$P/blender/export_list.mjs" "$W/"
python3 "$REPO/blender/build.py" "$W/scene.py" "$P/blender/d_sets.py" >/dev/null
cd "$W" && rm -rf sdata "$2" && node export_list.mjs sdata "$1" >/dev/null
xvfb-run -a blender -b -P scene.py -- --data sdata --out "$2" --frames "$1" --engine EEVEE --samples ${4:-4} --scale ${3:-0.5} 2>&1 | grep -E "done|Error|Traceback" 
python3 "$REPO/tools/sheet.py" "$2" "$2.jpg" 6
