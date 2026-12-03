#!/usr/bin/env bash
# Merge the frame folders and build the final mp4 (same filter chain as blender/RENDER_BLENDER.bat step 2). Never overwrites.
set -e; cd "$(dirname "$0")"
B=Claude/blender; M=Claude/merged; mkdir -p $M Rendered
for d in frames frames_b frames_c; do [ -d $B/$d ] && for f in $B/$d/f*.jpg; do ln -sf "$(realpath $f)" $M/; done; done
n=$(ls $M | wc -l); [ "$n" = 2062 ] || { echo "only $n frames"; exit 1; }
v=1; while [ -e Rendered/aksidente_p1_v$v.mp4 ]; do v=$((v+1)); done; OUT=Rendered/aksidente_p1_v$v.mp4
cp Claude/captions.ass /tmp/cap.ass
ffmpeg -v error -y -framerate 30 -i $M/f%04d.jpg -i Claude/mix.wav -filter_complex "[0:v]format=gbrp,split[a][b];[b]curves=all='0/0 0.5/0 1/1',gblur=sigma=20[g];[a][g]blend=all_mode=screen:all_opacity=0.4,format=yuv420p,ass=/tmp/cap.ass:fontsdir=/home/user/Kenino/tools/fonts[v]" -map "[v]" -map 1:a -c:v libx264 -preset medium -crf 18 -c:a aac -b:a 192k -shortest -movflags +faststart $OUT
echo $OUT
