#!/usr/bin/env bash
# Resumable headless Blender 4.2 EEVEE Next render of pudding_guy (cloud path per the ricksclips-style skill).
# Single-set chunks (<=140 frames, Blender recycled per chunk) on a 3-worker queue, then the 5 cross-set dissolves.
# Usage: bash projects/pudding_guy/blender/render_all.sh [scale=0.5] [samples=2]
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
P="$REPO/projects/pudding_guy"; W="$P/Claude/blender"; OUT="$W/frames"
SC="${1:-0.5}"; SMP="${2:-2}"; TOTAL=2057
mkdir -p "$OUT" "$W/logs"
export W OUT SC SMP
job() {  # $1 = frame range, $2 = tag
  xvfb-run -a blender -b -t 1 --python-exit-code 1 -P "$W/scene_final.py" -- --data "$W/data_final" --out "$OUT" \
    --frames "$1" --engine EEVEE --scale "$SC" --samples "$SMP" --resume >> "$W/logs/$2.log" 2>&1 || echo "FAILED $2 ($1)"
  echo "[$(date -u +%H:%M:%S)] done $2 ($1): $(ls "$OUT"/f*.jpg 2>/dev/null | wc -l)/$TOTAL"
}
export -f job
chunks() {  # split a single-set run a..b into <=140-frame chunks
  local a=$1 b=$2 tag=$3 n=$(( ($2 - $1) / 140 + 1 )); local step=$(( ($2 - $1 + n) / n ))
  for ((s = a; s <= b; s += step)); do e=$(( s + step - 1 )); (( e > b )) && e=$b; echo "$s-$e ${tag}_$s"; done
}
{ chunks 774 988 lot; chunks 0 765 market; chunks 997 1249 home; chunks 1258 1556 hall; chunks 1565 1852 office; chunks 1861 1982 cabin; chunks 1991 2056 dusk; } \
  | xargs -P 3 -L 1 bash -c 'job "$0" "$1"'
for r in 766-773 989-996 1250-1257 1557-1564 1853-1860 1983-1990; do job "$r" "xf_$r"; done
rm -f "$OUT"/_a_*.jpg "$OUT"/_b_*.jpg
python3 - "$OUT" <<'PY'
import os, sys
d = sys.argv[1]; bad = [i for i in range(2057) if not os.path.exists(f"{d}/f{i:04d}.jpg") or os.path.getsize(f"{d}/f{i:04d}.jpg") < 1000]
print("missing/corrupt:", len(bad), bad[:10]); sys.exit(1 if bad else 0)
PY
date -u +"%FT%TZ frames complete" > "$W/RENDER_DONE.txt"
