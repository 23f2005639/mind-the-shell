#!/bin/bash
# Pictures: make.sh doom    Doom from all sides and the opening film (Blender, about 25 minutes with a graphics card)
#           make.sh finish  puts him into the castle, grades, and writes docs/art/ (places come from out/places/, see the README)
# RUN is put in front of Blender, for example a memory limit.
cd "$(dirname "$0")" || exit 1
B="$RUN blender -b --factory-startup -P doom.py --"
case $1 in
  doom) for v in hero side back close; do $B --view $v --spp 160 || exit 1; done
        $B --view eye --spp 48 && $B --view eye --tall --spp 48 ;;
  finish) uv run -q --with numpy --with opencv-python-headless python finish.py "${@:2}" ;;
esac
