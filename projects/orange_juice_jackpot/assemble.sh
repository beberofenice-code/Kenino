#!/usr/bin/env bash
# Final assembly: frames -> 0.4 screen face glow -> Lilita One lower-safe captions -> -14 LUFS mix.wav -> never overwrites.
# Usage: bash projects/orange_juice_jackpot/assemble.sh [frames_dir]
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
P="$REPO/projects/orange_juice_jackpot"
FRAMES_DIR="${1:-$P/Claude/blender/frames}"
EXPECTED=2416
n=$(ls "$FRAMES_DIR"/f*.jpg 2>/dev/null | wc -l)
if [ "$n" -ne "$EXPECTED" ]; then
  echo "Expected $EXPECTED frames in $FRAMES_DIR, found $n" >&2
  exit 1
fi
mkdir -p "$P/Rendered"
v=1
while [ -e "$P/Rendered/orange_juice_jackpot_v$v.mp4" ]; do v=$((v + 1)); done
OUT="$P/Rendered/orange_juice_jackpot_v$v.mp4"
cp "$P/Claude/captions.ass" /tmp/oj_cap.ass
ffmpeg -v error -y -framerate 30 -i "$FRAMES_DIR/f%04d.jpg" -i "$P/Claude/mix.wav" \
  -filter_complex "[0:v]scale=1080:1920:flags=lanczos,format=gbrp,split[a][b];[b]curves=all='0/0 0.5/0 1/1',gblur=sigma=20[g];[a][g]blend=all_mode=screen:all_opacity=0.4,format=yuv420p,ass=/tmp/oj_cap.ass:fontsdir=$REPO/tools/fonts[v]" \
  -map "[v]" -map 1:a \
  -c:v libx264 -preset medium -crf 21 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 \
  -shortest -movflags +faststart "$OUT"

# Guard against GitHub's 100 MiB single-file limit (copy AAC audio bit-for-bit if re-encoding video)
SZ=$(stat -c%s "$OUT")
if [ "$SZ" -gt 98000000 ]; then
  echo "File size $SZ > 98 MB; re-encoding video at CRF 23 (copying audio bit-for-bit)..."
  ffmpeg -v error -y -i "$OUT" -c:v libx264 -preset medium -crf 23 -pix_fmt yuv420p -c:a copy -movflags +faststart "${OUT}.tmp.mp4"
  mv "${OUT}.tmp.mp4" "$OUT"
fi

echo "WROTE: $OUT"
ls -lh "$OUT"
ffprobe -v error -show_entries format=duration,size,bit_rate -show_entries stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames,sample_rate,channels -of default=noprint_wrappers=1 "$OUT"

# Extract 4 finished verification stills (hook, kitchen hatch, JACKPOT twist, plaza finale)
CHK="$P/Claude/blender/final_check"
mkdir -p "$CHK"
for ts in 0.90 15.83 57.50 79.60; do
  ffmpeg -v error -y -ss "$ts" -i "$OUT" -frames:v 1 -q:v 3 "$CHK/final_${ts}s.jpg"
done
ls -lh "$CHK"

