#!/usr/bin/env bash
# Stage the Blender work dir for bayan_walang_araw and export frames.json, cards/*.webp, tex/*.png.
# Usage: bash projects/bayan_walang_araw/blender/stage.sh [first] [last]
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
P="$REPO/projects/bayan_walang_araw"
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
assert "const CW = 960, CH = 1600;" in s, "CW/CH missing"
assert "props: propsAt(f, sid) }" in s, "propsAt return missing"
s = s.replace("const CW = 960, CH = 1600;", "const CW = 660, CH = 1100;", 1)
s = s.replace(
    "props: propsAt(f, sid) }",
    "props: propsAt(f, sid), ...(STORY.moodAt ? { mood: STORY.moodAt(f, sid) } : {}) }",
    1,
)
open(p, "w").write(s)
PY

python3 "$REPO/blender/build.py" "$W/scene.py" "$P/blender/d_sets.py"
python3 - "$W/scene.py" "$W/scene_fast.py" <<'PY'
import sys
src = open(sys.argv[1]).read()
fast = (src
    .replace("('use_raytracing', True)", "('use_raytracing', False)")
    .replace("('shadow_ray_count', 3)", "('shadow_ray_count', 1)")
    .replace("('shadow_step_count', 8)", "('shadow_step_count', 6)")
    .replace("('shadow_resolution_scale', 1.0)", "('shadow_resolution_scale', 1.0)")
    .replace("('shadow_pool_size', '512')", "('shadow_pool_size', '256')")
    .replace("ao.samples = int(samples)", "ao.samples = 1")
)
open(sys.argv[2], "w").write(fast)
print("built", sys.argv[2])
PY
( cd "$W" && node export.mjs data "${1:-0}" "${2:-}" )
