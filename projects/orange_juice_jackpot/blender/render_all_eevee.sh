#!/usr/bin/env bash
# Resumable 2-worker parallel headless Blender 4.2.23 EEVEE Next renderer for orange_juice_jackpot.
# Uses per-set frame batches so f_drive.py unlinks unused sets automatically (3x less RAM, ~4.7x faster!).
# Usage: bash projects/orange_juice_jackpot/blender/render_all_eevee.sh [scale=0.5] [samples=4] [scene_file=scene_fast.py]
set -euo pipefail
export PATH="/home/antigravity/.local/bin:$PATH"
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
P="$REPO/projects/orange_juice_jackpot"
W="$P/Claude/blender"
OUT="$W/frames"
SC="${1:-0.5}"
SMP="${2:-4}"
SCENE="${3:-scene_fast.py}"
mkdir -p "$OUT"

# Ensure Xvfb :99 is alive for headless EEVEE Next OpenGL context
if ! pgrep -f "Xvfb :99" >/dev/null 2>&1; then
  Xvfb :99 -screen 0 1280x1024x24 -ac +extension GLX +render -noreset >/tmp/xvfb_oj.log 2>&1 &
  sleep 1
fi

run_range() {
  local rng="$1"
  local tag="$2"
  echo "[$(date -u +%H:%M:%S)] START $tag ($rng) scale=$SC samples=$SMP scene=$SCENE"
  LP_NUM_THREADS=1 DISPLAY=:99 blender -b -t 1 --python-exit-code 1 -P "$W/$SCENE" -- \
    --data "$W/data" --out "$OUT" --frames "$rng" \
    --engine EEVEE --scale "$SC" --samples "$SMP" --resume \
    >> "$W/worker_${tag}.log" 2>&1
  local cnt
  cnt=$(find "$OUT" -maxdepth 1 -name 'f*.jpg' | wc -l)
  echo "[$(date -u +%H:%M:%S)] DONE  $tag ($rng) — total $cnt / 2416 frames"
}

# Balanced 2-worker single-set schedule (both ~7.4-7.6 h -> minimizes single-core tail idle time!)
(
  run_range "0-229"     "A_sr1"
  run_range "725-1264"  "A_sr2"
  run_range "400-716"   "A_kt2"
) &
PID_A=$!

(
  run_range "1273-1960" "B_cs"
  run_range "1969-2197" "B_dl"
  run_range "2206-2415" "B_pl"
  run_range "238-399"   "B_kt1"
) &
PID_B=$!

wait "$PID_A"
wait "$PID_B"

# Final 40 cross-set moving-dissolve frames (pair-set invocations still unlink the other 3 sets!)
(
  run_range "230-237,717-724" "A_xf_sk"
  run_range "1265-1272"       "A_xf_sc"
) &
PID_XA=$!

(
  run_range "1961-1968" "B_xf_cd"
  run_range "2198-2205" "B_xf_dp"
) &
PID_XB=$!

wait "$PID_XA"
wait "$PID_XB"

# Remove dissolve temp files & verify integrity of all 2,416 frames
rm -f "$OUT"/_a_*.jpg "$OUT"/_b_*.jpg
python3 - <<PY
import os
d = "$OUT"
bad = [i for i in range(2416) if not os.path.exists(f"{d}/f{i:04d}.jpg") or os.path.getsize(f"{d}/f{i:04d}.jpg") < 1000]
print(f"Verified 2416 EEVEE Next frames; missing/corrupt: {len(bad)}", bad[:10])
assert not bad, f"Missing/corrupt frames: {bad[:20]}"
PY

echo "[$(date -u +%H:%M:%S)] ASSEMBLING FINAL MP4..."
bash "$P/assemble.sh" "$OUT"
echo "[$(date -u +%H:%M:%S)] MEASURING FINAL MP4 LOUDNESS..."
LATEST_MP4="$(ls -1v "$P/Rendered"/orange_juice_jackpot_v*.mp4 | tail -n 1)"
ffmpeg -hide_banner -i "$LATEST_MP4" -af loudnorm=I=-14:TP=-2:LRA=11:print_format=summary -f null - 2>&1 | tail -n 14 || true
echo "[$(date -u +%H:%M:%S)] PUBLISHING TO PRIVATE GITHUB REPO..."
bash "$P/blender/publish_render.sh" "$LATEST_MP4" || echo "WARN: publish_render.sh failed — MP4 is safe at $LATEST_MP4"
date -u +"%Y-%m-%dT%H:%M:%SZ  $LATEST_MP4" > "$W/RENDER_DONE.txt"
echo "[$(date -u +%H:%M:%S)] ALL DONE!"
