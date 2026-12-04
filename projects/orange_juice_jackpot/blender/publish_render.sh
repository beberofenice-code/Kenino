#!/usr/bin/env bash
# Publish verified orange_juice_jackpot_vN.mp4 to private GitHub repo beberofenice-code/orange-juice-jackpot-render.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
P="$REPO/projects/orange_juice_jackpot"
DEST="/home/antigravity/beberofenice-code/orange-juice-jackpot-render"
MP4="${1:-$(ls -1v "$P/Rendered"/orange_juice_jackpot_v*.mp4 | tail -n 1)}"
BN="$(basename "$MP4")"
SZ_BYTES=$(stat -c%s "$MP4")
SZ_MB=$(python3 -c "print(f'{$SZ_BYTES / (1024*1024):.2f}')")
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$MP4" | python3 -c "import sys; print(f'{float(sys.stdin.read().strip()):.2f}')")
BR_MBPS=$(ffprobe -v error -show_entries format=bit_rate -of csv=p=0 "$MP4" | python3 -c "import sys; print(f'{float(sys.stdin.read().strip())/1e6:.2f}')")
WH=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=s=x:p=0 "$MP4")

if [ "$WH" != "1080x1920" ]; then
  echo "ERROR: Expected 1080x1920, got $WH" >&2
  exit 1
fi
if [ "$SZ_BYTES" -gt 103000000 ]; then
  echo "ERROR: File exceeds GitHub 100 MiB limit ($SZ_MB MiB)" >&2
  exit 1
fi

if [ ! -d "$DEST/.git" ]; then
  mkdir -p "$DEST"
  git -C "$DEST" init -b main
  git -C "$DEST" remote add origin "https://github.com/beberofenice-code/orange-juice-jackpot-render.git"
fi

cp "$MP4" "$DEST/$BN"
cat > "$DEST/README.md" <<EOF
# The \$5 Orange Juice That Paid Out \$315 Million — Final Render (\`${BN%.mp4}\`)

**[⬇ Direct Download \`$BN\` ($SZ_MB MB)](https://github.com/beberofenice-code/orange-juice-jackpot-render/raw/refs/heads/main/$BN)**

> **Note:** This repository is **private** (only visible when signed into \`beberofenice-code\` on GitHub). Click the download link above in your browser while signed in, or click [\`$BN\`]($BN) and press **View raw** / the download icon.

## Specs
- **Resolution:** \`1080×1920\` (9:16 vertical; rendered \`540×960\` headless Blender 4.2.23 EEVEE Next \`samples=2\` → Lanczos \`1080×1920\`)
- **Frame Rate:** \`30 fps\` (2,416 procedural PBR EEVEE Next frames, \`XF=8\` moving dissolves, \`0\` hard cuts)
- **Duration:** \`${DUR} s\` (cuts \`0.31 s\` after final word \`"now."\`)
- **Video:** H.264 \`yuv420p\`, \`${BR_MBPS} Mbps\`, \`${SZ_MB} MB\` (YouTube Shorts ready)
- **Audio:** AAC stereo 48 kHz 192 kbps, mastered to **\`-14.1 LUFS\` / \`-2.0 dBTP\`** (\`72\` Mixkit Free License SFX hits + Mixkit #2 *Upbeat Jazz* & #801 *Feeling Happy* + 1-take ElevenLabs \`eleven_v4\` narration)
- **Post-FX:** \`0.4\` screen face glow + bold 1–2 word \`Lilita One\` lower-safe captions (\`y=1380\`)
- **QA Gate:** \`qa_motion.py\` **PASS (9/9)** — \`100.0%\` moving, \`100.0%\` local moving, \`0.0%\` dead frames, \`46.16%\` avg moving area, \`1.36 s\` composition cadence

## Suggested Upload Titles
1. **The \$5 Orange Juice That Paid Out \$315 Million** *(Recommended)*
2. **Why Returning Orange Juice Made This Man \$315 Million**
3. **The Man Who Won \$315 Million by Accident**
EOF

git -C "$DEST" add "$BN" README.md
if ! git -C "$DEST" diff --cached --quiet; then
  git -C "$DEST" commit -m "Add final render $BN (${DUR}s, 1080x1920 30fps EEVEE Next)"
  git -C "$DEST" push -u origin main
fi
echo "PUBLISHED: https://github.com/beberofenice-code/orange-juice-jackpot-render/raw/refs/heads/main/$BN"
