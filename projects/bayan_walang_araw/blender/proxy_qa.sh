#!/usr/bin/env bash
# Fast resumable per-set WORKBENCH moving proxy (216x384) + mandatory qa_motion.py gate!
set -euo pipefail
export PATH="/home/antigravity/.local/bin:$PATH"
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
P="$REPO/projects/bayan_walang_araw"
W="$P/Claude/blender"
OUT="$W/proxy_frames"
mkdir -p "$OUT"

if ! pgrep -f "Xvfb :99" >/dev/null 2>&1; then
  Xvfb :99 -screen 0 1280x1024x24 -ac +extension GLX +render -noreset >/tmp/xvfb_bwa.log 2>&1 &
  sleep 1
fi

run_wb() {
  LP_NUM_THREADS=1 DISPLAY=:99 blender -b -t 1 --python-exit-code 1 -P "$W/scene.py" -- \
    --data "$W/data" --out "$OUT" --frames "$1" \
    --engine WORKBENCH --scale 0.30 --dof 0 --bloom 0 --resume >/dev/null 2>&1
  echo "proxy batch $1 done ($(find "$OUT" -maxdepth 1 -name 'f*.jpg' | wc -l)/1197)"
}

# 2 balanced single-set workers (~2x faster)
(
  run_wb "0-391,534-607,922-1059"
) &
PA=$!
(
  run_wb "400-525"
  run_wb "616-783"
  run_wb "792-913"
  run_wb "1060-1196"
) &
PB=$!
wait "$PA" "$PB"

# Cross-set dissolve seams (XF=8 frames each: valley->cablecar 392-399, cablecar->valley 526-533,
# valley->kafe 608-615, kafe->classroom 784-791, classroom->valley 914-921)
run_wb "392-399,526-533,608-615,784-791,914-921"
rm -f "$OUT"/_a_*.jpg "$OUT"/_b_*.jpg

ffmpeg -v error -y -framerate 30 -i "$OUT/f%04d.jpg" \
  -r 30 -fps_mode cfr -c:v libx264 -preset veryfast -crf 24 -pix_fmt yuv420p "$W/proxy.mp4"
echo "=== RUNNING QA MOTION GATE ==="
python3 "$REPO/tools/study/qa_motion.py" "$W/proxy.mp4"
