#!/usr/bin/env bash
# Stage the Blender work dir for isla_san_juan and export frames.json, cards/*.webp, tex/*.png.
# Usage: bash projects/isla_san_juan/blender/stage.sh [first] [last]
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
P="$REPO/projects/isla_san_juan"
W="$P/Claude/blender"
mkdir -p "$W/web"
cp "$REPO"/blender/web/* "$W/web/"
python3 "$REPO/tools/build_toon.py" "$P"
cp "$P/web/story.js" "$P/web/toon.js" "$P/web/textures.js" "$W/web/"
ln -sfn "$REPO/node_modules" "$W/node_modules"

python3 - "$REPO/blender/export.mjs" "$W/export.mjs" <<'PY'
import sys
src = open(sys.argv[1]).read()
old = "for (const opt of [{ channel: 'msedge' }, { executablePath: 'C:/Program Files/BraveSoftware/Brave-Browser/Application/brave.exe' }, {}])"
new = "for (const opt of [{ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-gpu'] }, { channel: 'msedge' }, {}])"
assert old in src, "export.mjs pattern changed"
open(sys.argv[2], "w").write(src.replace(old, new, 1))
PY

if [ "${1:-0}" = "0" ] && [ -z "${2:-}" ]; then
  rm -rf "$W/data/cards"
fi

python3 - "$W/web/export_page.js" <<'PY'
import sys
p = sys.argv[1]
s = open(p).read()
s = s.replace("const CW = 960, CH = 1600;", "const CW = 660, CH = 1100;", 1)
open(p, "w").write(s)
PY

python3 "$REPO/blender/build.py" "$W/scene.py" "$P/blender/d_sets.py"
( cd "$W" && node export.mjs data "${1:-0}" "${2:-}" )
