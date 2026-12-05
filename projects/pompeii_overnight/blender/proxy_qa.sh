#!/usr/bin/env bash
# Fast resumable per-set WORKBENCH moving proxy (216x384) + mandatory qa_motion.py gate!
set -euo pipefail
export PATH="/home/antigravity/.local/bin:$PATH"
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
P="$REPO/projects/pompeii_overnight"
W="$P/Claude/blender"
OUT="$W/proxy_frames"
mkdir -p "$OUT"

run_wb() {
  LP_NUM_THREADS=1 xvfb-run -a blender -b -t 1 --python-exit-code 1 -P "$W/scene.py" -- \
    --data "$W/data" --out "$OUT" --frames "$1" \
    --engine WORKBENCH --scale 0.30 --dof 0 --bloom 0 --resume >"$W/proxy_last.log" 2>&1 || { tail -n 20 "$W/proxy_last.log"; exit 1; }
  echo "proxy batch $1 done ($(find "$OUT" -maxdepth 1 -name 'f*.jpg' | wc -l)/1270)"
}

# Single-set batches so f_drive.py unlinks unused sets cleanly
run_wb "0-121,256-326,465-646"
run_wb "130-173,655-851"
run_wb "182-247,860-941"
run_wb "335-456"
run_wb "950-1093"
run_wb "1102-1269"
# Cross-set dissolve seams (72 frames total)
run_wb "122-129,174-181"
run_wb "248-255,327-334"
run_wb "457-464,647-654"
run_wb "852-859,942-949"
run_wb "1094-1101"
rm -f "$OUT"/_a_*.jpg "$OUT"/_b_*.jpg

ffmpeg -v error -y -framerate 30 -i "$OUT/f%04d.jpg" \
  -r 30 -fps_mode cfr -c:v libx264 -preset veryfast -crf 24 -pix_fmt yuv420p "$W/proxy.mp4"
echo "=== RUNNING QA MOTION GATE ==="
python3 "$REPO/tools/study/qa_motion.py" "$W/proxy.mp4"
