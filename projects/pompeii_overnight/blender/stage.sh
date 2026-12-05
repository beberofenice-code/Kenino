#!/usr/bin/env bash
# Stage the Blender work dir for pompeii_overnight and export frames.json, cards/*.webp, tex/*.png.
# Usage: bash projects/pompeii_overnight/blender/stage.sh [first] [last]
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
P="$REPO/projects/pompeii_overnight"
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
new = "for (const opt of [{}])"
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
python3 - "$W/scene.py" "$W/scene_fast.py" <<'PY'
import sys
s = open(sys.argv[1]).read()
s = s.replace("('use_raytracing', True)", "('use_raytracing', False)")
s = s.replace("('shadow_ray_count', 3)", "('shadow_ray_count', 1)")
s = s.replace("('shadow_step_count', 8)", "('shadow_step_count', 3)")
s = s.replace("('shadow_resolution_scale', 1.0)", "('shadow_resolution_scale', 0.5)")
s = s.replace("def _inject_ao(nt, color_out, bsdf_base_input, dist=0.55, strength=0.72, samples=4,", "def _inject_ao(nt, color_out, bsdf_base_input, dist=0.55, strength=0.72, samples=2,")
s = s.replace("gl.quality = 'HIGH'", "gl.quality = 'MEDIUM'")
open(sys.argv[2], "w").write(s)
PY
( cd "$W" && node export.mjs data "${1:-0}" "${2:-}" )
