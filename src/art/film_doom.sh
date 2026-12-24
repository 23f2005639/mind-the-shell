#!/bin/bash
# Doom on the front page: film posters and an opening film made from one. (c) Marvel Studios / Disney, not ours; used for free study notes only.
# If the owners ask, delete the files written here and use the pictures doom.py renders. They are not in this repository in full size.
# ASSETS = the competition site's pictures, POSTER = doom-mask-closeup.jpg
cd "$(dirname "$0")/../../docs/art" || exit 1
F="ffmpeg -v error -y"
$F -i "$ASSETS/layer-doom-lit.webp" -vf "crop=1300:1110:350:520" -c:v libwebp -quality 86 doom.webp
$F -i doom.webp -vf scale=800:-2 -c:v libwebp -quality 84 doom-small.webp
cp "$ASSETS/story-doom.webp" "$ASSETS/story-depth.webp" .
cp "$ASSETS/nav-glass.webp" glass.webp; cp "$ASSETS/rooms/pane.webp" pane.webp; cp "$ASSETS/gdsc.png" .   # the header glass, the buttons, the club's mark
# the mask, mirrored, at the right edge; its hood melts into the dark where the words stand
$F -f lavfi -i "color=black:s=2200x946" -i "$POSTER" -filter_complex "[1]hflip,scale=1240:-2,crop=1240:946:0:330,format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='255*clip(X/420,0,1)'[m];[0][m]overlay=960:0" -frames:v 1 -c:v libwebp -quality 84 close.webp
for s in wide tall; do $F -i "$ASSETS/opening-$s.webm" -an -c:v libx264 -preset slow -crf 23 -pix_fmt yuv420p -movflags +faststart opening-$s.mp4; done
