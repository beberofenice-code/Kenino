#!/usr/bin/env bash
# Resumable 2-worker parallel headless Blender 4.2.23 EEVEE Next renderer for pompeii_overnight (1,270 frames).
# - Single-set chunks (<=122 frames) so f_drive.py unlinks unused sets & Mesa llvmpipe frees heap cleanly.
# - Safe to re-run at any time (--resume skips already rendered frames).
# Usage: bash projects/pompeii_overnight/blender/render_all_eevee.sh [scale=0.5] [samples=2] [scene_file=scene_fast.py]
set -euo pipefail
export PATH="/home/antigravity/.local/bin:$PATH"
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
P="$REPO/projects/pompeii_overnight"
W="$P/Claude/blender"
OUT="$W/frames"
SC="${1:-0.5}"
SMP="${2:-2}"
SCENE="${3:-scene_fast.py}"
mkdir -p "$OUT"

if ! pgrep -f "Xvfb :99" >/dev/null 2>&1; then
  Xvfb :99 -screen 0 1280x1024x24 -ac +extension GLX +render -noreset >/tmp/xvfb_pom.log 2>&1 &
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
  echo "[$(date -u +%H:%M:%S)] DONE  $tag ($rng) — total $cnt / 1270 frames" | tee -a "$W/render_master.log"
}

# Balanced RAM-safe 2-worker schedule:
#   Worker A: bakery (148f) + vineyard (122f) + street_dawn (144f) + dig (168f) = 582 frames
#   Worker B: street (375f) + street_ash (241f) = 616 frames
(
  run_range "182-247"   "A_bk1"
  run_range "860-941"   "A_bk2"
  run_range "335-456"   "A_vin"
  run_range "950-1021"  "A_dwn1"
  run_range "1022-1093" "A_dwn2"
  run_range "1102-1185" "A_dig1"
  run_range "1186-1269" "A_dig2"
) &
PID_A=$!

(
  run_range "0-121"     "B_st1"
  run_range "256-326"   "B_st2"
  run_range "465-555"   "B_st3"
  run_range "556-646"   "B_st4"
  run_range "130-173"   "B_ash1"
  run_range "655-752"   "B_ash2"
  run_range "753-851"   "B_ash3"
) &
PID_B=$!

wait "$PID_A"
wait "$PID_B"

# Cross-set moving-dissolve frames (72f total, sequential pair-set passes for low peak RAM)
run_range "122-129"   "XF_sa"
run_range "174-181"   "XF_ab"
run_range "248-255"   "XF_bs"
run_range "327-334"   "XF_sv"
run_range "457-464"   "XF_vs"
run_range "647-654"   "XF_ca"
run_range "852-859"   "XF_ab2"
run_range "942-949"   "XF_bd"
run_range "1094-1101" "XF_df"

rm -f "$OUT"/_a_*.jpg "$OUT"/_b_*.jpg
python3 - <<PY
import os
d = "$OUT"
bad = [i for i in range(1270) if not os.path.exists(f"{d}/f{i:04d}.jpg") or os.path.getsize(f"{d}/f{i:04d}.jpg") < 1000]
print(f"Verified 1270 EEVEE Next frames; missing/corrupt: {len(bad)}", bad[:10])
assert not bad, f"Missing/corrupt frames: {bad[:20]}"
PY

echo "[$(date -u +%H:%M:%S)] ASSEMBLING FINAL 720x1280 30FPS CFR MP4..." | tee -a "$W/render_master.log"
bash "$P/assemble.sh" "$OUT" | tee -a "$W/render_master.log"
LATEST_MP4="$(ls -1v "$P/Rendered"/pompeii_overnight_v*.mp4 | tail -n 1)"
echo "[$(date -u +%H:%M:%S)] MEASURING FINAL MP4 LOUDNESS..." | tee -a "$W/render_master.log"
ffmpeg -hide_banner -i "$LATEST_MP4" -af loudnorm=I=-14:TP=-2:LRA=11:print_format=summary -f null - 2>&1 | tail -n 14 | tee -a "$W/render_master.log" || true
echo "[$(date -u +%H:%M:%S)] PUBLISHING TO PRIVATE GITHUB REPO..." | tee -a "$W/render_master.log"
bash "$P/blender/publish_render.sh" "$LATEST_MP4" | tee -a "$W/render_master.log" || echo "WARN: publish_render.sh failed — MP4 is safe at $LATEST_MP4" | tee -a "$W/render_master.log"
date -u +"%Y-%m-%dT%H:%M:%SZ  $LATEST_MP4" > "$W/RENDER_DONE.txt"
echo "[$(date -u +%H:%M:%S)] ALL DONE!" | tee -a "$W/render_master.log"
