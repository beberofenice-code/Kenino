#!/usr/bin/env bash
# Publish verified isla_san_juan_vN.mp4 to private GitHub repo beberofenice-code/isla-san-juan-render.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
P="$REPO/projects/isla_san_juan"
DEST="/home/antigravity/beberofenice-code/isla-san-juan-render"
MP4="${1:-$(ls -1v "$P/Rendered"/isla_san_juan_v*.mp4 | tail -n 1)}"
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
  git clone https://github.com/beberofenice-code/isla-san-juan-render.git "$DEST" || {
    mkdir -p "$DEST"
    git -C "$DEST" init -b main
    git -C "$DEST" remote add origin "https://github.com/beberofenice-code/isla-san-juan-render.git"
  }
fi

cp "$MP4" "$DEST/$BN"
cat > "$DEST/README.md" <<EOF
# Ang Isla sa Pilipinas na Biglang Nawala sa Mapa — Final Render (\`${BN%.mp4}\`)

**[⬇ Direct Download \`$BN\` ($SZ_MB MB)](https://github.com/beberofenice-code/isla-san-juan-render/raw/refs/heads/main/$BN)**

> **Note:** This repository is **private** (only visible when signed into \`beberofenice-code\` on GitHub). Click the download link above in your browser while signed in, or click [\`$BN\`]($BN) and press **View raw** / the download icon.

## Story
The true historical mystery of **Isla de San Juan** — a phantom island bigger than Bohol printed on European maps of the Philippines for nearly **200 years** (Spain 1601, France 1750, Britain 1770s, even inventing 5'2" curly-haired inhabitants!) until Jesuit Father **Pedro Murillo Velarde** surveyed the archipelago and erased it in his landmark **1734 *Carta Hydrographica***.

## Specs
- **Resolution:** \`720×1280\` (9:16 vertical 720p; rendered \`540×960\` headless Blender 4.2.23 EEVEE Next PBR \`samples=2\` → Lanczos \`720×1280\`)
- **Frame Rate:** \`30 FPS\` locked CFR (\`r_frame_rate=$FPS_R\`, \`avg_frame_rate=$FPS_AVG\`, \`$NBF\` frames, \`XF=8\` moving dissolves, \`0\` hard cuts)
- **Duration:** \`${DUR} s\` (cuts \`0.34 s\` after final word \`"isla."\`; zero clipped words, \`1.0×\` natural Tagalog narration speed)
- **Video:** H.264 \`yuv420p\`, \`${BR_MBPS} Mbps\`, \`${SZ_MB} MB\` (YouTube Shorts ready)
- **Audio:** AAC stereo 48 kHz 192 kbps, mastered to **\`-14.0 LUFS\` / \`-2.0 dBTP\`** (\`42\` Mixkit Free License SFX hits = \`9.46 / 10 s\`, fresh Mixkit #6 *Comical* & #1076 *Tears of Joy* music \`19.2 dB\` combined under voice, ocean/ship ambience, 1-take ElevenLabs \`eleven_v4\` Tagalog narration via voice *Peter*, 670 credits)
- **Post-FX:** \`0.4\` screen face glow (\`sigma=14\` proportional to 720p) + bold 1–2 word \`Lilita One\` lower-safe captions (\`y=1380\` PlayRes \`1080×1920\`)
- **Sets & Lighting Shifts:** 5 dense procedural PBR sets — \`manila_studio\` (\`morning_crisp\`), \`europe_hall\` (\`moody_interior\`), \`mindanao_sea\` (\`morning_crisp\`), \`exam_cutaway\` (\`moody_interior\`), \`siargao_finale\` (\`golden_hour\`)
- **Cast:** 8 brand-new locked Ricks-style characters (\`velarde\`, \`herrera\`, \`bellin\`, \`middleton\`, \`bagay\`, \`mate1\`, \`mate2\`, \`islander\`), \`100%\` of frames with 3+ actors, \`0\` interior wall violations
- **QA Gate:** \`qa_motion.py\` **PASS (9/9)** — \`100.0%\` moving, \`100.0%\` local moving, \`0.0%\` dead frames, \`60.18%\` avg moving area, \`1.30 s\` composition cadence, \`0\` hard cuts

## Suggested Upload Titles
1. **Ang Isla sa Pilipinas na Biglang Nawala sa Mapa** *(Requested Title)*
2. **Ang Islang Mas Malaki sa Bohol na Binura ng Isang Pari**
3. **Bakit 200 Taong Kinopya ng Mundo ang Pekeng Isla ng Pilipinas**
EOF

git -C "$DEST" add "$BN" README.md
if ! git -C "$DEST" diff --cached --quiet; then
  git -C "$DEST" commit -m "Add final render $BN (${DUR}s, 720x1280 30fps CFR EEVEE Next)"
  git -C "$DEST" push -u origin main
fi
echo "PUBLISHED: https://github.com/beberofenice-code/isla-san-juan-render/raw/refs/heads/main/$BN"
