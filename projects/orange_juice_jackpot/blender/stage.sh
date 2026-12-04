#!/usr/bin/env bash
# Stage the Blender work dir for orange_juice_jackpot and export frames.json, cards/*.webp, tex/*.png.
# Usage: bash projects/orange_juice_jackpot/blender/stage.sh [first] [last]
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
P="$REPO/projects/orange_juice_jackpot"
W="$P/Claude/blender"
mkdir -p "$W/web"
cp "$REPO"/blender/web/* "$W/web/"
python3 "$REPO/tools/build_toon.py" "$P"
cp "$P/web/story.js" "$P/web/toon.js" "$P/web/textures.js" "$W/web/"
ln -sfn "$REPO/node_modules" "$W/node_modules"
# Copy export.mjs and ensure preinstalled /opt/ms-playwright chromium is auto-used when present
python3 - "$REPO/blender/export.mjs" "$W/export.mjs" <<'PY'
import sys
src = open(sys.argv[1]).read()
old = "for (const opt of [{ channel: 'msedge' }, { executablePath: 'C:/Program Files/BraveSoftware/Brave-Browser/Application/brave.exe' }, {}])"
new = "for (const opt of [{ executablePath: '/opt/ms-playwright/chromium-1255/chrome-linux64/chrome' }, { channel: 'msedge' }, { executablePath: 'C:/Program Files/BraveSoftware/Brave-Browser/Application/brave.exe' }, {}])"
assert old in src, "export.mjs pattern changed"
open(sys.argv[2], "w").write(src.replace(old, new, 1))
PY
python3 "$REPO/blender/build.py" "$W/scene.py" "$P/blender/d_sets.py"
( cd "$W" && node export.mjs data "${1:-0}" "${2:-}" )
