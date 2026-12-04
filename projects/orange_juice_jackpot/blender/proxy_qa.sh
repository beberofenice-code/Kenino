#!/usr/bin/env bash
# Fast low-res full-video moving proxy (WORKBENCH, 216x384) + mandatory qa_motion.py gate!
# Note: tools/study/motion.py downscales input to 180x320, so scale=0.20 (216x384) preserves full QA accuracy.
set -euo pipefail
export PATH="/home/antigravity/.local/bin:$PATH"
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
P="$REPO/projects/orange_juice_jackpot"
W="$P/Claude/blender"
OUT="$W/proxy_frames"
mkdir -p "$OUT"
xvfb-run -a blender -b --python-exit-code 1 -P "$W/scene.py" -- --data "$W/data" --out "$OUT" --frames 0-2415 --engine WORKBENCH --scale 0.20 --dof 0 --bloom 0 --resume
ffmpeg -v error -y -framerate 30 -i "$OUT/f%04d.jpg" -c:v libx264 -preset veryfast -crf 24 -pix_fmt yuv420p "$W/proxy.mp4"
echo "=== RUNNING QA MOTION GATE ==="
python3 "$REPO/tools/study/qa_motion.py" "$W/proxy.mp4"
