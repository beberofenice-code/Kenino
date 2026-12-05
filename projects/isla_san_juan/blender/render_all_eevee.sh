#!/usr/bin/env bash
# Resumable 2-worker parallel headless Blender 4.2.23 EEVEE Next renderer for isla_san_juan (1,332 frames).
# - Single-set chunks (<=120 frames) so f_drive.py unlinks unused sets automatically & Mesa llvmpipe frees heap cleanly.
# - Safe to re-run at any time (--resume skips already rendered frames).
# - Automatically verifies all 1,332 frames, runs assemble.sh (720x1280, locked 30 FPS CFR),
#   checks EBU R128 loudness, and publishes to private repo beberofenice-code/isla-san-juan-render.
#
# Usage: bash projects/isla_san_juan/blender/render_all_eevee.sh [scale=0.75] [samples=2] [scene_file=scene_fast.py]
set -euo pipefail
export PATH="/home/antigravity/.local/bin:$PATH"
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
P="$REPO/projects/isla_san_juan"
W="$P/Claude/blender"
OUT="$W/frames"
SC="${1:-0.75}"
SMP="${2:-2}"
SCENE="${3:-scene_fast.py}"
mkdir -p "$OUT"

if ! pgrep -f "Xvfb :99" >/dev/null 2>&1; then
  Xvfb :99 -screen 0 1280x1024x24 -ac +extension GLX +render -noreset >/tmp/xvfb_isj.log 2>&1 &
  sleep 1
fi

run_range() {
  local rng="$1"
  local tag="$2"
  echo "[$(date -u +%H:%M:%S)] START $tag ($rng) scale=$SC samples=$SMP scene=$SCENE" | tee -a "$W/render_master.log"
  LP_NUM_THREADS=1 DISPLAY=:99 blender -b -t 1 --python-exit-code 1 -P "$W/$SCENE" -- \
    --data "$W/data" --out "$OUT" --frames "$rng" \
    --engine EEVEE --scale "$SC" --samples "$SMP" --resume \
    >> "$W/worker_${tag}.log" 2>&1
  local cnt
  cnt=$(find "$OUT" -maxdepth 1 -name 'f*.jpg' | wc -l)
  echo "[$(date -u +%H:%M:%S)] DONE  $tag ($rng) — total $cnt / 1332 frames" | tee -a "$W/render_master.log"
}

# Balanced 2-worker single-set schedule (total single-set = 1,292 frames, ~646 per worker):
#   Worker A: manila_studio (445f) + exam_cutaway (208f) = 653 frames
#   Worker B: europe_hall (305f) + mindanao_sea (161f) + siargao_finale (173f) = 639 frames
(
  run_range "0-130"     "A_ms1"
  run_range "131-260"   "A_ms2"
  run_range "582-673"   "A_ms3"
  run_range "674-765"   "A_ms4"
  run_range "943-1046"  "A_ex1"
  run_range "1047-1150" "A_ex2"
) &
PID_A=$!

(
  run_range "269-370"   "B_eu1"
  run_range "371-472"   "B_eu2"
  run_range "473-573"   "B_eu3"
  run_range "774-854"   "B_sea1"
  run_range "855-934"   "B_sea2"
  run_range "1159-1245" "B_fin1"
  run_range "1246-1331" "B_fin2"
) &
PID_B=$!

wait "$PID_A"
wait "$PID_B"

# Final 40 cross-set moving-dissolve frames (sequential pair-set passes for lowest peak RAM!)
run_range "261-268,574-581" "XF_me"
run_range "766-773"         "XF_ms"
run_range "935-942"         "XF_sx"
run_range "1151-1158"       "XF_xf"

rm -f "$OUT"/_a_*.jpg "$OUT"/_b_*.jpg
python3 - <<PY
import os
d = "$OUT"
bad = [i for i in range(1332) if not os.path.exists(f"{d}/f{i:04d}.jpg") or os.path.getsize(f"{d}/f{i:04d}.jpg") < 1000]
print(f"Verified 1332 EEVEE Next frames; missing/corrupt: {len(bad)}", bad[:10])
assert not bad, f"Missing/corrupt frames: {bad[:20]}"
PY

echo "[$(date -u +%H:%M:%S)] ASSEMBLING FINAL 720x1280 30FPS CFR MP4..." | tee -a "$W/render_master.log"
bash "$P/assemble.sh" "$OUT" | tee -a "$W/render_master.log"
LATEST_MP4="$(ls -1v "$P/Rendered"/isla_san_juan_v*.mp4 | tail -n 1)"
echo "[$(date -u +%H:%M:%S)] MEASURING FINAL MP4 LOUDNESS..." | tee -a "$W/render_master.log"
ffmpeg -hide_banner -i "$LATEST_MP4" -af loudnorm=I=-14:TP=-2:LRA=11:print_format=summary -f null - 2>&1 | tail -n 14 | tee -a "$W/render_master.log" || true
echo "[$(date -u +%H:%M:%S)] PUBLISHING TO PRIVATE GITHUB REPO..." | tee -a "$W/render_master.log"
bash "$P/blender/publish_render.sh" "$LATEST_MP4" | tee -a "$W/render_master.log" || echo "WARN: publish_render.sh failed — MP4 is safe at $LATEST_MP4" | tee -a "$W/render_master.log"
date -u +"%Y-%m-%dT%H:%M:%SZ  $LATEST_MP4" > "$W/RENDER_DONE.txt"
echo "[$(date -u +%H:%M:%S)] ALL DONE!" | tee -a "$W/render_master.log"
