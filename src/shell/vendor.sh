#!/usr/bin/env bash
# The open source parts of the terminal -> docs/shell/bash.js and LICENSES.txt. Needs npm. Only to change a version:
#   src/shell/vendor.sh && node src/shell/test.mjs
set -euo pipefail
to="$(cd "$(dirname "$0")/../../docs/shell" && pwd)"
cd "$(mktemp -d)"
npm init -y > /dev/null
npm install --silent --no-audit --no-fund just-bash@3.6.5 esbuild@0.28.2
python3 - <<'P'
import re
f = "node_modules/just-bash/dist/bundle/browser.js"
s = open(f).read()
# just-bash forgets variables, functions and the folder after every line. We need the shell as the line left it: machine.js picks it up from .last
s, n = re.subn(r"await new (\w+)\((\w),(\w)\)\.executeScript\(", r"await new \1(\2,this.last=\3).executeScript(", s)
assert n == 1, "just-bash changed inside: look for executeScript"
assert "1 user user" in s
open(f, "w").write(s.replace("1 user user", "1 student student"))  # ls -l: the owner of everything is the student
P
echo 'export const gunzipSync = () => { throw new Error("not here") }, gzipSync = gunzipSync, constants = {}, createGunzip = gunzipSync, createGzip = gunzipSync, inflateSync = gunzipSync, deflateSync = gunzipSync; export default { gunzipSync, gzipSync, constants };' > zlib.js
echo 'export { Bash, InMemoryFs, defineCommand, getCommandNames } from "just-bash/browser";' > bash.js
npx esbuild bash.js --bundle --minify --format=esm --platform=browser --alias:node:zlib=./zlib.js --legal-comments=none --outdir="$to" --log-level=warning --metafile=meta.json
{
  echo "The terminal stands on these free programs. just-bash (Apache 2.0) was changed in two places: src/shell/vendor.sh says where."
  node -p 'const m = require("./meta.json"); const inside = Object.keys(m.inputs).map(f => f.match(/^(node_modules\/(?:@[^/]+\/)?[^/]+)\//)?.[1]), packed = Object.keys(require("./node_modules/just-bash/package.json").dependencies).map(n => "node_modules/" + n); [...new Set([...inside, ...packed])].filter(Boolean).join("\n")' | while read -r d; do
    printf '\n\n======== %s\n\n' "$(node -p "const p = require('./$d/package.json'); p.name + ' ' + p.version + ', ' + p.license")"
    find "$d" -maxdepth 1 -iname 'licen[sc]e*' -exec cat {} +
  done
} > "$to/LICENSES.txt"
ls -l "$to"
