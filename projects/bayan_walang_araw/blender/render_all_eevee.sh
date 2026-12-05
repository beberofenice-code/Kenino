#!/usr/bin/env bash
# Resumable 2-worker parallel headless Blender 4.2.3 EEVEE Next renderer for bayan_walang_araw (1,197 frames).
# - Single-set chunks (<=138 frames) so f_drive.py unlinks unused sets automatically & Mesa llvmpipe frees heap cleanly.
# - Safe to re-run at any time (--resume skips already rendered frames).
# - Automatically verifies all 1,197 frames, runs assemble.sh (720x1280, locked 30 FPS CFR),
#   checks EBU R128 loudness, and publishes to private repo beberofenice-code/bayan-walang-araw-render.
#
# Usage: bash projects/bayan_walang_araw/blender/render_all_eevee.sh [scale=0.75] [samples=2] [scene_file=scene_fast.py]
set -euo pipefail
export PATH="/home/antigravity/.local/bin:$PATH"
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
P="$REPO/projects/bayan_walang_araw"
W="$P/Claude/blender"
OUT="$W/frames"
SC="${1:-0.75}"
SMP="${2:-2}"
SCENE="${3:-scene_fast.py}"
mkdir -p "$OUT"

if ! pgrep -f "Xvfb :99" >/dev/null 2>&1; then
  Xvfb :99 -screen 0 1280x1024x24 -ac +extension GLX +render -noreset >/tmp/xvfb_bwa.log 2>&1 &
  sleep 1
fi

run_range() {
  local rng="$1"
  local tag="$2"
  printf '[%s] START %s (%s) scale=%s samples=%s scene=%s\n' "$(date -u +%H:%M:%S)" "$tag" "$rng" "$SC" "$SMP" "$SCENE" >> "$W/render_master.log"
  LP_NUM_THREADS=1 DISPLAY=:99 blender -b -t 1 --python-exit-code 1 -P "$W/$SCENE" -- \
    --data "$W/data" --out "$OUT" --frames "$rng" \
    --engine EEVEE --scale "$SC" --samples "$SMP" --resume \
    >> "$W/worker_${tag}.log" 2>&1
  local cnt
  cnt=$(find "$OUT" -maxdepth 1 -name 'f*.jpg' | wc -l)
  printf '[%s] DONE  %s (%s) — total %s / 1197 frames\n' "$(date -u +%H:%M:%S)" "$tag" "$rng" "$cnt" >> "$W/render_master.log"
}

# Balanced 2-worker single-set schedule (chunks <=36 frames so Mesa llvmpipe stays <3 GB/worker):
#   Worker A: valley 0-391 + 534-607 + 922-1059 (604 frames)
#   Worker B: cablecar 400-525 + kafe 616-783 + classroom 792-913 + valley 1060-1196 (553 frames)
(
  for rng in 0-34 35-69 70-104 105-139 140-174 175-209 210-244 245-279 280-314 315-349 350-391; do
    run_range "$rng" "A_val"
  done
  for rng in 534-570 571-607; do
    run_range "$rng" "A_val2"
  done
  for rng in 922-956 957-991 992-1025 1026-1059; do
    run_range "$rng" "A_fin1"
  done
) &
PID_A=$!

(
  for rng in 400-431 432-463 464-494 495-525; do
    run_range "$rng" "B_cab"
  done
  for rng in 616-649 650-683 684-717 718-750 751-783; do
    run_range "$rng" "B_kaf"
  done
  for rng in 792-822 823-853 854-883 884-913; do
    run_range "$rng" "B_cls"
  done
  for rng in 1060-1094 1095-1128 1129-1162 1163-1196; do
    run_range "$rng" "B_fin2"
  done
) &
PID_B=$!

wait "$PID_A"
wait "$PID_B"

# Final 40 cross-set moving-dissolve frames (sequential pair-set passes for lowest peak RAM)
run_range "392-399,526-533" "XF_vc"
run_range "608-615"         "XF_vk"
run_range "784-791"         "XF_kx"
run_range "914-921"         "XF_xv"

rm -f "$OUT"/_a_*.jpg "$OUT"/_b_*.jpg
python3 - <<PY
import os
d = "$OUT"
bad = [i for i in range(1197) if not os.path.exists(f"{d}/f{i:04d}.jpg") or os.path.getsize(f"{d}/f{i:04d}.jpg") < 1000]
print(f"Verified 1197 EEVEE Next frames; missing/corrupt: {len(bad)}", bad[:10])
assert not bad, f"Missing/corrupt frames: {bad[:20]}"
PY

printf '[%s] ASSEMBLING FINAL 720x1280 30FPS CFR MP4...\n' "$(date -u +%H:%M:%S)" >> "$W/render_master.log"
bash "$P/assemble.sh" "$OUT" >> "$W/render_master.log" 2>&1
LATEST_MP4="$(ls -1v "$P/Rendered"/bayan_walang_araw_v*.mp4 | tail -n 1)"
printf '[%s] MEASURING FINAL MP4 LOUDNESS...\n' "$(date -u +%H:%M:%S)" >> "$W/render_master.log"
ffmpeg -hide_banner -i "$LATEST_MP4" -af loudnorm=I=-14:TP=-2:LRA=11:print_format=summary -f null - 2>&1 | tail -n 14 >> "$W/render_master.log" || true
printf '[%s] PUBLISHING TO PRIVATE GITHUB REPO...\n' "$(date -u +%H:%M:%S)" >> "$W/render_master.log"
bash "$P/blender/publish_render.sh" "$LATEST_MP4" >> "$W/render_master.log" 2>&1 || printf 'WARN: publish_render.sh failed — MP4 is safe at %s\n' "$LATEST_MP4" >> "$W/render_master.log"
date -u +"%Y-%m-%dT%H:%M:%SZ  $LATEST_MP4" > "$W/RENDER_DONE.txt"
printf '[%s] ALL DONE!\n' "$(date -u +%H:%M:%S)" >> "$W/render_master.log"
cat "$W/render_master.log"
