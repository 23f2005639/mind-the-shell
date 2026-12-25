"""Speaks every line of lines.json (a pair is [what is read, what is said]) with Kokoro on this computer -> out/voice/<Film>.wav and times.json with the second of every word.
make.sh voice [Film ...]      Kokoro-82M and its voices: Apache 2.0, huggingface.co/hexgrad/Kokoro-82M"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro import KPipeline

HERE = Path(__file__).parent
OUT = HERE / "out/voice"
OUT.mkdir(parents=True, exist_ok=True)
RATE, VOICE, SPEED = 24000, "af_heart", 0.94
LEAD, GAP, TAIL = 0.9, 0.5, 1.8   # seconds before the first line, between lines, after the last

lines = json.loads((HERE / "lines.json").read_text())
CASES = {"Hobby", "Vanish", "Overnight", "Courier", "Drafts", "Queen", "Reused", "Floppy", "Suburbs", "Cents", "Web", "Cards", "Hero", "Search", "Pool", "Billboard", "Asleep"}   # their camera needs time to show the whole wall at the end
times_file = HERE / "times.json"
times = json.loads(times_file.read_text()) if times_file.exists() else {}
speak = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")


def say(text):
    """One line -> sound and [[word, start, end], ...]. """
    sound, words, at = [], [], 0.0
    for r in speak(text, voice=VOICE, speed=SPEED):
        a = r.audio.numpy()
        for t in r.tokens:
            if t.start_ts is not None and re.search(r"\w", t.text):
                words.append([t.text, round(at + t.start_ts, 3), round(at + t.end_ts, 3)])
        sound.append(a)
        at += len(a) / RATE
    a = np.concatenate(sound)
    loud = np.flatnonzero(np.abs(a) > 0.01)
    first, last = max(0, loud[0] - 480), min(len(a), loud[-1] + 2400)   # cut the silence Kokoro leaves around a line
    return a[first:last], [[w, round(max(0, s - first / RATE), 3), round(e - first / RATE, 3)] for w, s, e in words]


for film in sys.argv[1:] or lines:
    track, info, at = [np.zeros(int(LEAD * RATE))], [], LEAD
    for line in lines[film]:
        a, words = say(line if isinstance(line, str) else line[1])
        info.append({"start": round(at, 3), "end": round(at + len(a) / RATE, 3), "words": [[w, round(at + s, 3), round(at + e, 3)] for w, s, e in words]})
        track += [a, np.zeros(int(GAP * RATE))]
        at += len(a) / RATE + GAP
    track.append(np.zeros(int((TAIL + (1.8 if film in CASES else 0) - GAP) * RATE)))
    a = np.concatenate(track)
    sf.write(OUT / f"{film}.wav", a, RATE)
    times[film] = {"length": round(len(a) / RATE, 3), "lines": info}
    print(film, times[film]["length"], "s")
    times_file.write_text(json.dumps(times, ensure_ascii=False))
