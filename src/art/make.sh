#!/usr/bin/env bash
# The pictures of the closed city: six stills and one loop, one after the other. Needs Blender 5 and a graphics card with OptiX.
# RUN is what goes in front of blender, for example a script that caps its memory.
set -euo pipefail
cd "$(dirname "$0")"; art=../../docs/art; mkdir -p out/loop "$art"
b() { ${RUN:-} blender -b --factory-startup -P city.py -- "$@" > out/log.txt 2>&1 || { tail -5 out/log.txt; exit 1; }; }
# make.sh: everything.  make.sh loop: only the loop.  make.sh linux web: only these stills.
[ "${1:-}" = loop ] || for v in ${@:-king linux codes files web detective}; do
  b --view $v
  ffmpeg -v error -y -i out/$v.png -vf "noise=alls=5:allf=t" -c:v libwebp -quality 80 "$art/$v.webp"
  ffmpeg -v error -y -i out/$v.png -vf "scale=960:-1,noise=alls=4:allf=t" -c:v libwebp -quality 76 "$art/$v-small.webp"
  echo "$v done"
done
[ $# = 0 ] || [ "$1" = loop ] || exit 0
rm -f out/loop/*; b --view king --frames 120 --scale .6 --spp 28
ffmpeg -v error -y -framerate 20 -i out/loop/f%04d.png -vf "noise=alls=3:allf=t" -c:v libx264 -crf 27 -preset slow -pix_fmt yuv420p -movflags +faststart -an "$art/king.mp4"
ls -la "$art"
