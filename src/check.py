#!/usr/bin/env python3
"""Does every command in the notes really print what the notes say?   ./start.sh fresh && python3 src/check.py
Each ```run block is typed into the running machine, in its folder. A line with only … stands for anything."""
import re
import subprocess
import sys
from pathlib import Path

NAME, bad, count = "mind-the-shell", 0, 0
for page in sorted((Path(__file__).parent / "pages").glob("*.md")):
    for where, body in re.findall(r"^```run ?(.*)\n([\s\S]*?)^```$", page.read_text(), flags=re.M):
        folder = "~" if where in ("", ".") else f"~/session/{where}"
        steps, want = [], []
        for line in body.splitlines():
            if line.startswith("$ "):
                steps.append(line[2:])
                want.append([])
            else:
                want[-1].append(line)
        script = f"reset-files > /dev/null; cd {folder}\n" + "\n".join(f"{s}\necho '@@@'" for s in steps)
        got = subprocess.run(["docker", "exec", "-i", "-u", "student", "-e", "HOME=/home/student", NAME, "bash", "-l"], input=script, capture_output=False, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        for step, w, g in zip(steps, want, re.sub(r"bash: line \d+: ", "bash: ", got.stdout.replace("\r", "")).split("@@@\n")):
            count += 1
            pattern = "\n".join(".*" if x == "…" else re.escape(x) for x in w)
            if not re.fullmatch(pattern, g.rstrip("\n"), flags=re.S):
                bad += 1
                print(f"--- {page.name} [{where}] $ {step}\n  notes: {w}\n  real:  {g.splitlines()[:8]}")
print(f"{count} commands, {bad} different")
sys.exit(bool(bad))
