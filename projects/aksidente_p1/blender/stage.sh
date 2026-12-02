#!/usr/bin/env bash
# Stage the Blender work dir for this project and export frames.json/cards/tex.   bash stage.sh [first] [last]
set -e
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"; P="$REPO/projects/aksidente_p1"; W="$P/Claude/blender"
mkdir -p "$W/web" "$W/node_modules"
cp "$REPO"/blender/web/* "$W/web/"; cp "$P/web/story.js" "$P/web/toon.js" "$P/web/textures.js" "$W/web/"
python3 "$REPO/tools/build_toon.py" "$P" >/dev/null && cp "$P/web/toon.js" "$W/web/"
[ -e "$W/node_modules/playwright" ] || ln -sf "$(npm root -g)/playwright" "$W/node_modules/playwright"
cp "$REPO/blender/export.mjs" "$W/"
python3 "$REPO/blender/build.py" "$W/scene.py" "$P/blender/d_sets.py"
( cd "$W" && node export.mjs data ${1:-0} ${2:-} )
