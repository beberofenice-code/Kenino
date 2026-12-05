#!/usr/bin/env bash
# Final assembly for bayan_walang_araw:
#   - 720x1280 (9:16 vertical 720p default repo spec)
#   - Locked 30 FPS CFR (-framerate 30 input, -r 30 -fps_mode cfr output)
#   - 0.4 screen face glow (curves 0.5->0, gblur sigma=14, screen blend 0.4)
#   - Bold 1-2 word Lilita One lower-safe captions (PlayRes 1080x1920 scaled cleanly by libass to 720x1280)
#   - -14.0 LUFS / -2.0 dBTP AAC stereo 48 kHz 192 kbps audio
#   - Never overwrites an existing _vN.mp4 render!
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
P="$REPO/projects/bayan_walang_araw"
FRAMES_DIR="${1:-$P/Claude/blender/frames}"
EXPECTED=1197
n=$(find "$FRAMES_DIR" -maxdepth 1 -name 'f*.jpg' | wc -l)
if [ "$n" -ne "$EXPECTED" ]; then
  echo "Expected $EXPECTED frames in $FRAMES_DIR, found $n" >&2
  exit 1
fi
mkdir -p "$P/Rendered"
v=1
while [ -e "$P/Rendered/bayan_walang_araw_v$v.mp4" ]; do v=$((v + 1)); done
OUT="$P/Rendered/bayan_walang_araw_v$v.mp4"
cp "$P/Claude/captions.ass" /tmp/bwa_cap.ass

ffmpeg -v error -y -framerate 30 -i "$FRAMES_DIR/f%04d.jpg" -i "$P/Claude/mix.wav" \
  -filter_complex "[0:v]scale=720:1280:flags=lanczos,format=gbrp,split[a][b];[b]curves=all='0/0 0.5/0 1/1',gblur=sigma=14[g];[a][g]blend=all_mode=screen:all_opacity=0.4,format=yuv420p,ass=/tmp/bwa_cap.ass:fontsdir=$REPO/tools/fonts[v]" \
  -map "[v]" -map 1:a \
  -r 30 -fps_mode cfr \
  -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 \
  -shortest -movflags +faststart "$OUT"

echo "WROTE: $OUT"
ls -lh "$OUT"
ffprobe -v error -show_entries format=duration,size,bit_rate \
  -show_entries stream=codec_type,codec_name,width,height,r_frame_rate,avg_frame_rate,nb_frames,sample_rate,channels \
  -of default=noprint_wrappers=1 "$OUT"

# Extract 6 finished verification stills with glow + captions burned in
CHK="$P/Claude/blender/final_check"
mkdir -p "$CHK"
for ts in 0.90 6.00 17.20 25.20 35.40 39.20; do
  ffmpeg -v error -y -ss "$ts" -i "$OUT" -frames:v 1 -q:v 3 "$CHK/final_${ts}s.jpg"
done
ls -lh "$CHK"
