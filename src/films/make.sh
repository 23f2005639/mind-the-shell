#!/usr/bin/env bash
# RUN goes in front of the renderer, for example a script that caps its memory.
# films.py -> docs/films/*.mp4, a still picture for each, and src/films/captions.json. One at a time, to be kind to the laptop.
set -euo pipefail
cd "$(dirname "$0")"; here="$PWD"; export MTS_SRC="$here/.."; out="$here/../../docs/films"; mkdir -p "$out"
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT; export MTS_CAPTIONS="$tmp/cap"; mkdir "$tmp/cap"; cp films.py "$tmp/"; cd "$tmp"
for f in ${@:-$(grep -oP '^class \K\w+(?=\(Film\))' films.py)}; do
  ${RUN:-} manimgx render films.py "$f" -r 1280x720 --fps 30 > log.txt 2>&1 || { tail -5 log.txt; exit 1; }
  ffmpeg -v error -y -i "$f.mp4" -an -vf fps=30 -c:v libx264 -crf 27 -preset slow -tune animation -pix_fmt yuv420p -movflags +faststart -threads 4 "$out/$f.mp4"
  ffmpeg -v error -y -sseof -0.4 -i "$out/$f.mp4" -frames:v 1 -c:v libwebp -quality 70 "$out/$f.webp"
  echo "$f $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$out/$f.mp4" | cut -d. -f1)s $(du -k "$out/$f.mp4" | cut -f1)K"
done
python3 - "$here/captions.json" <<'P'
import json, os, sys
from pathlib import Path
p = Path(sys.argv[1]); old = json.loads(p.read_text()) if p.exists() else {}
old |= {f.stem: json.loads(f.read_text()) for f in Path(os.environ["MTS_CAPTIONS"]).glob("*.json")}
p.write_text(json.dumps(old, indent=1, sort_keys=True))
P
