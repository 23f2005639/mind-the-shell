#!/bin/bash
# Films: make.sh voice | make.sh Kitchen Tree ... | make.sh all     -> docs/films/<Film>.mp4 (1080p, with sound) and .webp
# Once before: npm install && npx playwright install chromium; a Python 3.12 with kokoro, soundfile and torch<2.9 as PY.
# RUN is put in front of the heavy commands, for example a memory limit. A graphics card is needed: about two minutes a film.
cd "$(dirname "$0")" || exit 1
PY=${PY:-python3}
[[ $1 == voice ]] && { shift; exec $RUN "$PY" voice.py "$@"; }
[[ $1 == all ]] && set -- $(node -p 'Object.keys(require("./lines.json")).join(" ")')
for f in "$@"; do
  $RUN node render.mjs "$f" || { echo "$f FAILED"; bad=1; continue; }
  mv "out/$f.mp4" "out/$f.webp" ../../docs/films/
done
exit ${bad:-0}
