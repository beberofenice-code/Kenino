#!/usr/bin/env bash
# Resumable Blender 4.2+ EEVEE Next batch chunk renderer for "The Secret Tire Clue" (24fps, 288 frames).
# Usage:
#   ./chunk.sh [start_frame] [end_frame] [chunk_size]
# Env overrides:
#   BLENDER=/home/antigravity/.local/blender  SCALE=0.40  SAMPLES=16  FAST_CPU=1
#   WORKERS=2  STRIDE=1  DATA=/tmp/tire_clue_data  OUT=/tmp/tire_clue_frames  SCENE=/tmp/tire_clue_scene.py
set -euo pipefail

PROJ="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$PROJ/../.." && pwd)"
START="${1:-0}"
END="${2:-287}"
STEP="${3:-12}"

BL="${BLENDER:-/home/antigravity/.local/blender}"
[ -x "$BL" ] || BL="$(command -v blender)"
SCALE="${SCALE:-0.40}"
SAMPLES="${SAMPLES:-16}"
FAST_CPU="${FAST_CPU:-1}"
WORKERS="${WORKERS:-2}"
STRIDE="${STRIDE:-1}"
DATA="${DATA:-/tmp/tire_clue_data}"
OUT="${OUT:-/tmp/tire_clue_frames}"
SCENE="${SCENE:-/tmp/tire_clue_scene.py}"

mkdir -p "$OUT"
if [ ! -f "$DATA/frames.json" ]; then
  echo "[chunk] exporting frames.json & pose cards -> $DATA"
  python3 "$PROJ/blender/export_cards.py" "$DATA"
fi
if [ ! -s "$SCENE" ] || [ "$PROJ/blender/d_sets.py" -nt "$SCENE" ]; then
  echo "[chunk] building $SCENE"
  python3 "$REPO/blender/build.py" "$SCENE" "$PROJ/blender/d_sets.py"
fi

RUN=""
[ -z "${DISPLAY:-}" ] && command -v xvfb-run >/dev/null && RUN="xvfb-run -a"

# Collect missing frames in [START..END] stepping by STRIDE
MISSING=()
for ((f=START; f<=END; f+=STRIDE)); do
  fp="$OUT/f$(printf %04d "$f").jpg"
  if [ ! -s "$fp" ]; then
    MISSING+=("$f")
  fi
done

total_miss="${#MISSING[@]}"
if [ "$total_miss" -eq 0 ]; then
  echo "[chunk] all frames in ${START}..${END} (stride=${STRIDE}) already present, skipping"
  echo "[chunk] total present: $(ls -1 "$OUT"/f*.jpg 2>/dev/null | wc -l)"
  exit 0
fi

idx=0
while [ "$idx" -lt "$total_miss" ]; do
  batch=("${MISSING[@]:idx:STEP}")
  bn="${#batch[@]}"
  echo "[chunk] rendering $bn frames (${batch[0]}..${batch[$((bn-1))]}, stride=$STRIDE) scale=$SCALE samples=$SAMPLES workers=$WORKERS"
  if [ "$WORKERS" -gt 1 ] && [ "$bn" -ge 2 ]; then
    half=$(( (bn + 1) / 2 ))
    list1="$(IFS=,; echo "${batch[*]:0:half}")"
    list2="$(IFS=,; echo "${batch[*]:half}")"
    log1="/tmp/chunk_w1_$$.log"
    log2="/tmp/chunk_w2_$$.log"
    (cd "$REPO" && LP_NUM_THREADS=1 OMP_NUM_THREADS=1 $RUN "$BL" -b -P "$SCENE" -- \
      --data "$DATA" --out "$OUT" --frames "$list1" \
      --engine EEVEE --scale "$SCALE" --samples "$SAMPLES" --fast-cpu "$FAST_CPU" --resume) >"$log1" 2>&1 &
    p1=$!
    sleep 1
    (cd "$REPO" && LP_NUM_THREADS=1 OMP_NUM_THREADS=1 $RUN "$BL" -b -P "$SCENE" -- \
      --data "$DATA" --out "$OUT" --frames "$list2" \
      --engine EEVEE --scale "$SCALE" --samples "$SAMPLES" --fast-cpu "$FAST_CPU" --resume) >"$log2" 2>&1 &
    p2=$!
    wait "$p1"; r1=$?
    wait "$p2"; r2=$?
    grep -E 'Saved:|done |Error|Traceback' "$log1" "$log2" || true
    rm -f "$log1" "$log2"
    if [ "$r1" -ne 0 ] || [ "$r2" -ne 0 ]; then
      echo "[chunk] worker error: r1=$r1 r2=$r2" >&2
      exit 1
    fi
  else
    list="$(IFS=,; echo "${batch[*]}")"
    (cd "$REPO" && $RUN "$BL" -b -P "$SCENE" -- \
      --data "$DATA" --out "$OUT" --frames "$list" \
      --engine EEVEE --scale "$SCALE" --samples "$SAMPLES" --fast-cpu "$FAST_CPU" --resume) \
      2>&1 | grep -E 'Saved:|done |Error|Traceback' || true
  fi
  idx=$((idx + STEP))
done

done_cnt=$(ls -1 "$OUT"/f*.jpg 2>/dev/null | wc -l)
echo "[chunk] finished pass: $done_cnt frames present in $OUT"
