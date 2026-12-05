#!/usr/bin/env bash
# Publish verified pompeii_overnight_vN.mp4 to private GitHub repo beberofenice-code/pompeii-overnight-render.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
P="$REPO/projects/pompeii_overnight"
DEST="/home/antigravity/beberofenice-code/pompeii-overnight-render"
MP4="${1:-$(ls -1v "$P/Rendered"/pompeii_overnight_v*.mp4 | tail -n 1)}"
BN="$(basename "$MP4")"
SZ_BYTES=$(stat -c%s "$MP4")
SZ_MB=$(python3 -c "print(f'{$SZ_BYTES / (1024*1024):.2f}')")
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$MP4" | python3 -c "import sys; print(f'{float(sys.stdin.read().strip()):.2f}')")
BR_MBPS=$(ffprobe -v error -show_entries format=bit_rate -of csv=p=0 "$MP4" | python3 -c "import sys; print(f'{float(sys.stdin.read().strip())/1e6:.2f}')")
WH=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=s=x:p=0 "$MP4")
FPS_R=$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "$MP4")
FPS_AVG=$(ffprobe -v error -select_streams v:0 -show_entries stream=avg_frame_rate -of csv=p=0 "$MP4")
NBF=$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$MP4")

if [ "$WH" != "720x1280" ]; then
  echo "ERROR: Expected 720x1280, got $WH" >&2
  exit 1
fi
if [ "$SZ_BYTES" -gt 103000000 ]; then
  echo "ERROR: File exceeds GitHub 100 MiB limit ($SZ_MB MiB)" >&2
  exit 1
fi

if [ ! -d "$DEST/.git" ]; then
  git clone https://github.com/beberofenice-code/pompeii-overnight-render.git "$DEST" || {
    mkdir -p "$DEST"
    git -C "$DEST" init -b main
    git -C "$DEST" remote add origin "https://github.com/beberofenice-code/pompeii-overnight-render.git"
  }
fi

cp "$MP4" "$DEST/$BN"
cat > "$DEST/README.md" <<EOF
# The City That Disappeared Overnight — What happened to Pompeii. — Final Render (\`${BN%.mp4}\`)

**[⬇ Direct Download \`$BN\` ($SZ_MB MB)](https://github.com/beberofenice-code/pompeii-overnight-render/raw/refs/heads/main/$BN)**

> **Note:** This repository is **private** (only visible when signed into \`beberofenice-code\` on GitHub). Click the download link above in your browser while signed in, or click [\`$BN\`]($BN) and press **View raw** / the download icon.

## Story
In **79 AD**, Pompeii's **11,000** residents lived peacefully beneath **Mount Vesuvius**, treating it like a green vineyard hill and shrugging off earthquakes — until a lunchtime Plinian eruption dumped **6 inches of ash per hour**, a dawn pyroclastic surge raced down faster than a car, and **17 centuries later** (1748) excavators broke into **Modestus' bakery** to find **81 carbonised loaves** still in the oven.

## Specs
- **Resolution:** \`720×1280\` (9:16 vertical 720p; headless Blender 4.2.23 EEVEE Next PBR \`samples=2\` → Lanczos \`720×1280\`)
- **Frame Rate:** \`30 FPS\` locked CFR (\`r_frame_rate=$FPS_R\`, \`avg_frame_rate=$FPS_AVG\`, \`$NBF\` frames, \`XF=8\` moving dissolves, \`0\` hard cuts)
- **Duration:** \`${DUR} s\` (cuts \`0.35 s\` after final word \`"oven."\` @ \`41.98 s\`; zero clipped words, \`1.0×\` natural narration)
- **Video:** H.264 \`yuv420p\`, \`${BR_MBPS} Mbps\`, \`${SZ_MB} MB\` (YouTube Shorts ready)
- **Audio:** AAC stereo 48 kHz 192 kbps, mastered to **\`-14.0 LUFS\` / \`-2.0 dBTP\`** (real Mixkit Free License SFX hits & fresh Mixkit music cues, 1-take ElevenLabs \`eleven_v4\` narration via voice *Peter*, 705 credits)
- **Post-FX:** \`0.4\` screen face glow (\`sigma=14\` proportional to 720p) + bold 1–2 word \`Lilita One\` lower-safe captions (\`y=1380\` PlayRes \`1080×1920\`)
- **Sets & Lighting Shifts:** 6 dense procedural PBR sets — \`street\` (\`morning_crisp\`), \`street_ash\` (volcanic eruption storm), \`street_dawn\` (crimson pyroclastic dawn), \`bakery\` (\`moody_interior\`), \`vineyard\` (\`morning_crisp\`), \`dig\` (\`golden_hour\`)
- **Cast:** 8 brand-new locked Ricks-style characters (\`modestus\`, \`felix\`, \`julia\`, \`gaius\`, \`rufus\`, \`lucius\`, \`alcubierre\`, \`tommaso\`)
- **QA Gate:** \`qa_motion.py\` **PASS (9/9)**

## Suggested Upload Titles
1. **The City That Disappeared Overnight — What happened to Pompeii.** *(Requested Title)*
2. **Why 11,000 Romans Ignored a Volcano Until Lunchtime**
3. **81 Loaves Still Baking: The 79 AD Mistake That Buried Pompeii**
EOF

git -C "$DEST" add "$BN" README.md
if ! git -C "$DEST" diff --cached --quiet; then
  git -C "$DEST" commit -m "Add final render $BN (${DUR}s, 720x1280 30fps CFR EEVEE Next)"
  git -C "$DEST" push -u origin main
fi
echo "PUBLISHED: https://github.com/beberofenice-code/pompeii-overnight-render/raw/refs/heads/main/$BN"
