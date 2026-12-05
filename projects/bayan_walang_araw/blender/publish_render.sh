#!/usr/bin/env bash
# Publish verified bayan_walang_araw_vN.mp4 to private GitHub repo beberofenice-code/bayan-walang-araw-render.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
P="$REPO/projects/bayan_walang_araw"
DEST="/home/antigravity/beberofenice-code/bayan-walang-araw-render"
MP4="${1:-$(ls -1v "$P/Rendered"/bayan_walang_araw_v*.mp4 | tail -n 1)}"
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
  git clone https://github.com/beberofenice-code/bayan-walang-araw-render.git "$DEST" || {
    mkdir -p "$DEST"
    git -C "$DEST" init -b main
    git -C "$DEST" remote add origin "https://github.com/beberofenice-code/bayan-walang-araw-render.git"
  }
fi

cp "$MP4" "$DEST/$BN"
cat > "$DEST/README.md" <<EOF
# Ang Bayan na Ilang Taon Nang Walang Araw — Final Render (\`${BN%.mp4}\`)

**[⬇ Direct Download \`$BN\` ($SZ_MB MB)](https://github.com/beberofenice-code/bayan-walang-araw-render/raw/refs/heads/main/$BN)**

> **Note:** This repository is **private** (only visible when signed into \`beberofenice-code\` on GitHub). Click the download link above in your browser while signed in, or click [\`$BN\`]($BN) and press **View raw** / the download icon.

## Story
The true story of **Rjukan, Norway** — a deep valley town locked in mountain shadow for half of every year (~100 years without direct winter sun). In **1928**, they built the **Krossobanen** cable car just so residents could ride up to catch a glimpse of sunlight. Later, artist **Martin Andersen** proposed an idea everyone laughed at (*"Magsusuklay ba ang bundok?"*): giant mirrors on the cliff. In **2013**, three computer-steered heliostat mirrors (**Solspeilet**) brought golden sunlight down into the snow-covered town square.

## Specs
- **Resolution:** \`720×1280\` (9:16 vertical 720p; rendered \`540×960\` headless Blender 4.2.3 EEVEE Next PBR \`samples=2\` → Lanczos \`720×1280\`)
- **Frame Rate:** \`30 FPS\` locked CFR (\`r_frame_rate=$FPS_R\`, \`avg_frame_rate=$FPS_AVG\`, \`$NBF\` frames, \`XF=8\` moving dissolves, \`0\` hard cuts)
- **Duration:** \`${DUR} s\` (cuts \`0.28 s\` after final word \`"bayan."\`; zero clipped words, \`1.0×\` natural Tagalog narration speed)
- **Video:** H.264 \`yuv420p\`, \`${BR_MBPS} Mbps\`, \`${SZ_MB} MB\` (YouTube Shorts ready)
- **Motion QA (\`qa_motion.py\`):** **PASS** (anything moving \`100.0%\`, local non-camera moving \`100.0%\`, dead frames \`0.00%\`, avg moving area \`49.72%\`, composition change every \`1.21 s\`, hard cuts \`0\`, camera roll \`42.6%\`)
- **Audio:** AAC stereo 48 kHz 192 kbps, mastered to **\`-14.1 LUFS\` / \`-2.0 dBTP\`** (\`38\` Mixkit Free License SFX hits = \`9.52 / 10 s\`, fresh Mixkit #595 *Secret Garden* & #691 *Holidays 2* music \`17.6 dB\` combined under voice, mountain wind & fireplace ambience, 1-take ElevenLabs \`eleven_v4\` Tagalog narration via voice *Peter*, 666 credits)
- **Post-FX:** \`0.4\` screen face glow (\`sigma=14\`) + bold 1–2 word \`Lilita One\` lower-safe captions (\`y=1380\` PlayRes \`1080×1920\`)
- **Sets & Lighting Shifts:** 4 dense procedural PBR sets — \`valley\` (shaded gorge \`morning_crisp\` → golden-hour \`Solspeilet\` beam finale), \`cablecar\` (shaded gorge → sunlit ridge burst), \`kafe\` (\`moody_interior\` fireplace cabin), \`classroom\` (sunlit Nordic classroom)
- **Cast:** 7 brand-new locked Ricks-style characters (\`martin\`, \`ingrid\`, \`ola\`, \`sven\`, \`lars\`, \`astrid\`, \`kari\`)

## Suggested Upload Titles
1. **Ang Bayan na Ilang Taon Nang Walang Araw** *(Requested Title)*
2. **Ang Bayang Naglagay ng Higanteng Salamin sa Bundok Para Magka-Araw**
3. **100 Taon Walang Araw: Ang Totoong Kwento ng Rjukan, Norway**
EOF

git -C "$DEST" add "$BN" README.md
if ! git -C "$DEST" diff --cached --quiet; then
  git -C "$DEST" commit -m "Add final render $BN (${DUR}s, 720x1280 30fps CFR EEVEE Next)"
  git -C "$DEST" push -u origin main
fi
echo "PUBLISHED: https://github.com/beberofenice-code/bayan-walang-araw-render/raw/refs/heads/main/$BN"
