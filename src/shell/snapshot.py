#!/usr/bin/env python3
"""The files of the practice machine -> docs/shell/home.json, for the terminal in the browser.
    ./start.sh fresh && python3 src/shell/snapshot.py        (another container:  python3 src/shell/snapshot.py NAME)

{"/path": [mode, time, content]}   content: "text", ["base64"] for bytes, 900000 for that many zeros, {"to": "x"} for a link, null for a folder"""
import json
import subprocess
import sys
from pathlib import Path

INSIDE = r'''
import base64, json, os, sys
out = {}
for top in ("/home/student", "/opt/session"):
    for folder, dirs, files in os.walk(top):
        for name in [""] + sorted(files) + [d for d in dirs if os.path.islink(os.path.join(folder, d))]:
            p = os.path.join(folder, name) if name else folder
            s = os.lstat(p)
            if os.path.islink(p): what = {"to": os.readlink(p)}
            elif os.path.isdir(p): what = None
            else:
                b = open(p, "rb").read()
                if b and not b.strip(b"\0"): what = len(b)
                else:
                    try: what = b.decode(); assert "\0" not in what
                    except (UnicodeDecodeError, AssertionError): what = [base64.b64encode(b).decode()]
            out[p] = [s.st_mode & 0o777, int(s.st_mtime), what]
json.dump(out, sys.stdout, ensure_ascii=False, separators=(",", ":"))
'''
name = sys.argv[1] if len(sys.argv) > 1 else "mind-the-shell"
subprocess.run(["docker", "exec", "-u", "student", "-e", "HOME=/home/student", name, "reset-files"], check=True, stdout=subprocess.DEVNULL)
got = subprocess.run(["docker", "exec", "-i", name, "python3", "-"], input=INSIDE, text=True, capture_output=True, check=True).stdout
to = Path(__file__).parents[2] / "docs/shell/home.json"
to.write_text(got)
print(len(json.loads(got)), "files and folders,", len(got) // 1024, "KB")
