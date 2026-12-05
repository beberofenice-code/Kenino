#!/usr/bin/env bash
# Fast resumable per-set WORKBENCH moving proxy (216x384) + mandatory qa_motion.py gate!
set -euo pipefail
export PATH="/home/antigravity/.local/bin:$PATH"
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
P="$REPO/projects/isla_san_juan"
W="$P/Claude/blender"
OUT="$W/proxy_frames"
mkdir -p "$OUT"

run_wb() {
  LP_NUM_THREADS=1 xvfb-run -a blender -b -t 1 --python-exit-code 1 -P "$W/scene.py" -- \
    --data "$W/data" --out "$OUT" --frames "$1" \
    --engine WORKBENCH --scale 0.30 --dof 0 --bloom 0 --resume >/dev/null 2>&1
  echo "proxy batch $1 done ($(find "$OUT" -maxdepth 1 -name 'f*.jpg' | wc -l)/1332)"
}

# Single-set batches so f_drive.py unlinks unused sets (~5x faster!)
run_wb "0-260,582-765"
run_wb "269-573"
run_wb "774-934"
run_wb "943-1150"
run_wb "1159-1331"
# Cross-set dissolve seams (40 frames total)
run_wb "261-268,574-581,766-773,935-942,1151-1158"
rm -f "$OUT"/_a_*.jpg "$OUT"/_b_*.jpg

ffmpeg -v error -y -framerate 30 -i "$OUT/f%04d.jpg" \
  -r 30 -fps_mode cfr -c:v libx264 -preset veryfast -crf 24 -pix_fmt yuv420p "$W/proxy.mp4"
echo "=== RUNNING QA MOTION GATE ==="
python3 "$REPO/tools/study/qa_motion.py" "$W/proxy.mp4"
