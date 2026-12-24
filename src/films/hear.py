"""Listens to every recording with Whisper and prints the lines where it hears something else than was written. uv run --with faster-whisper hear.py"""
import difflib, json, re, subprocess, sys
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel
H = Path(__file__).parent; lines = json.loads((H / "lines.json").read_text()); m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=8)
sound = lambda f: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(H / f"out/voice/{f}.wav"), "-ar", "16000", "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
clean = lambda s: re.sub(r"[^a-z0-9]+", "", s.lower())
for f in sys.argv[1:] or lines:
    said = " ".join(l if isinstance(l, str) else l[1] for l in lines[f])
    heard = " ".join(s.text.strip() for s in m.transcribe(sound(f), language="en", beam_size=5, condition_on_previous_text=False)[0])
    a, b = said.split(), heard.split()
    d = [(" ".join(a[i:j]), " ".join(b[k:l])) for op, i, j, k, l in difflib.SequenceMatcher(None, [clean(w) for w in a], [clean(w) for w in b]).get_opcodes() if op != "equal"]
    print(f, d or "exact", flush=True)
