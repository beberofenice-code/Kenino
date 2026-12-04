#!/usr/bin/env bash
# Assemble rendered Blender 4.2+ EEVEE Next frames + mastered mix.wav + bold 1-2 word .ass captions
# into test_renders/sample_12s.mp4 (crisp 1080x1920 24fps vertical H.264/AAC) + test_renders/sample_sheet.jpg.
# Uses every native rendered frame f0000..f0287; if an odd frame was skipped (on-2s / stride=2 pass),
# holds the preceding native frame cleanly so thin cartoon ink outlines stay razor-sharp.
set -euo pipefail

PROJ="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$PROJ/../.." && pwd)"
FRAMES="${1:-/tmp/tire_clue_frames}"
OUT_MP4="${2:-$REPO/test_renders/sample_12s.mp4}"
OUT_SHEET="${3:-$REPO/test_renders/sample_sheet.jpg}"
FPS="${FPS:-24}"
TOTAL_FRAMES="${TOTAL_FRAMES:-288}"
CRF="${CRF:-20}"

mkdir -p "$(dirname "$OUT_MP4")"

# Verify mix.wav and captions.ass exist
[ -s "$PROJ/work/mix.wav" ] || python3 "$PROJ/mix.py"
[ -s "$PROJ/work/captions.ass" ] || python3 "$REPO/tools/captions.py" "$PROJ/work/words.json" "$PROJ/work/captions.ass" --max-words 2 --max-chars 14 --y 1575 --size 96

# Stage dense 0..(TOTAL_FRAMES-1) symlink sequence from native rendered frames (zero image copy/recompression)
SEQ="/tmp/_tire_seq_$$"
rm -rf "$SEQ" && mkdir -p "$SEQ"
trap 'rm -rf "$SEQ" /tmp/_tire_caps_$$.ass' EXIT

python3 - "$FRAMES" "$SEQ" "$TOTAL_FRAMES" <<'PY'
import os, sys
fdir, seq, total = os.path.abspath(sys.argv[1]), sys.argv[2], int(sys.argv[3])
native = 0
held = 0
last = None
for f in range(total):
    p = os.path.join(fdir, f"f{f:04d}.jpg")
    if os.path.isfile(p) and os.path.getsize(p) > 0:
        last = p
        native += 1
    else:
        if last is None:
            # Find first available frame if f0000 is missing
            for g in range(f + 1, total):
                gp = os.path.join(fdir, f"f{g:04d}.jpg")
                if os.path.isfile(gp) and os.path.getsize(gp) > 0:
                    last = gp
                    break
        assert last is not None, f"No rendered frames found in {fdir}"
        held += 1
    os.symlink(last, os.path.join(seq, f"f{f:04d}.jpg"))
print(f"[assemble] staged {total} frames ({native} native EEVEE Next + {held} held on-2s)")
PY

# Build crisp labelled 4x3 contact sheet across all 12 seconds using key story beats
python3 - "$FRAMES" "$OUT_SHEET" "$FPS" "$TOTAL_FRAMES" <<'PY'
import os, sys
from PIL import Image, ImageDraw, ImageFont

fdir, outp, fps, total = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
# 12 story-covering frames evenly spanning Beats 1, 2a, 2b, 3a, and 3b (picking nearest native frame)
targets = [0, 18, 42, 56, 82, 102, 120, 138, 162, 198, 228, 274]
native_nums = sorted(
    int(fn[1:5]) for fn in os.listdir(fdir)
    if fn.startswith("f") and fn.endswith(".jpg") and len(fn) == 9 and os.path.getsize(os.path.join(fdir, fn)) > 0
)
assert native_nums, f"No native frames in {fdir}"
picks = [min(native_nums, key=lambda n: abs(n - t)) for t in targets]

cols, rows = 4, 3
tw, th = 270, 480
sheet = Image.new("RGB", (cols * tw, rows * th), (16, 16, 20))
draw = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
except Exception:
    font = ImageFont.load_default()
for k, fnum in enumerate(picks):
    im = Image.open(os.path.join(fdir, f"f{fnum:04d}.jpg")).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
    x, y = (k % cols) * tw, (k // cols) * th
    sheet.paste(im, (x, y))
    lbl = f"f{fnum:03d} ({fnum / fps:4.1f}s)"
    draw.rectangle([x + 6, y + 6, x + 136, y + 32], fill=(0, 0, 0))
    draw.text((x + 12, y + 9), lbl, fill=(255, 255, 255), font=font)
sheet.save(outp, quality=91)
print(f"[assemble] wrote contact sheet {outp} ({cols}x{rows} = 12 frames from {len(native_nums)} native)")
PY

# Assemble crisp 1080x1920 24fps H.264/AAC MP4 with Lanczos scale + light unsharp + crisp 1080p libass captions
CAPS="/tmp/_tire_caps_$$.ass"
cp "$PROJ/work/captions.ass" "$CAPS"
VF="scale=1080:1920:flags=lanczos,unsharp=3:3:0.35:3:3:0.0,format=yuv420p,ass=$CAPS:fontsdir=$REPO/tools/fonts"
ffmpeg -v error -y -framerate "$FPS" -i "$SEQ/f%04d.jpg" -i "$PROJ/work/mix.wav" \
  -vf "$VF" -r "$FPS" \
  -map 0:v -map 1:a \
  -c:v libx264 -preset medium -crf "$CRF" -pix_fmt yuv420p \
  -c:a aac -b:a 192k -t 12.0 -movflags +faststart "$OUT_MP4"

ls -lh "$OUT_MP4" "$OUT_SHEET"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames -show_entries format=duration,size -of compact "$OUT_MP4"
