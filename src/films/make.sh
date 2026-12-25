#!/bin/bash
# Films: make.sh voice | make.sh Kitchen Tree ... | make.sh all     -> docs/films/<Film>.mp4 (1080p, with sound) and .webp
# Once before: npm install && npx playwright install chromium; a Python 3.12 with kokoro, soundfile and torch<2.9 as PY.
# The real cases are drawn by ../cases/render.py: PY then needs skia-python, numpy, pillow and scipy, and the cinematic-film skill (see prep.py).
# RUN is put in front of the heavy commands, for example a memory limit. A graphics card is needed: about two minutes a film.
cd "$(dirname "$0")" || exit 1
PY=${PY:-python3}
[[ $1 == voice ]] && { shift; exec $RUN "$PY" voice.py "$@"; }
[[ $1 == all ]] && set -- $(node -p 'Object.keys(require("./lines.json")).join(" ")')
for f in "$@"; do
  if grep -q "^\"$f\": dict" ../cases/stories.py; then make=("$PY" ../cases/render.py); else make=(node render.mjs); fi
  $RUN "${make[@]}" "$f" || { echo "$f FAILED"; bad=1; continue; }
  mv "out/$f.mp4" "out/$f.webp" ../../docs/films/
done
exit ${bad:-0}
