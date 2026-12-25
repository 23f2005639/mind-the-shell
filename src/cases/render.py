"""python render.py look Hobby [t,t,...]   -> ../films/out/look/Hobby.jpg, one picture per line (or those seconds)
python render.py sound Hobby ...          -> only the sound again, under the pictures in docs/films
python render.py Hobby Vanish ...         -> ../films/out/<Film>.mp4 and .webp, 1080p30 with voice and quiet sound effects"""
import json, multiprocessing as mp, os, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).parent; sys.path.insert(0, str(HERE))
OUT, SKILL = HERE.parent / "films/out", Path.home() / ".claude/skills/cinematic-film/scripts"
W, H, JOBS = 1920, 1080, int(os.environ.get("JOBS", 4))


def part(job):
    name, a, b, out = job
    from board import Player
    p = Player(name, W, H)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "slow", "-crf", "22", "-x264-params", "rc-lookahead=25", "-threads", "2", "-pix_fmt", "yuv420p",
                           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", str(out)], stdin=subprocess.PIPE)
    for n in range(a, b): ff.stdin.write(p.frame(n).tobytes())
    ff.stdin.close()
    if ff.wait(): raise RuntimeError(out)


def sound(name, film, work):
    """The voice in front, the engine's own (computed) effects far behind it"""
    (work / "audio").mkdir(parents=True, exist_ok=True)
    cues = [c for c in film.all_cues() if c["type"] not in ("whoosh", "slide", "pencil")]  # no noise for threads, camera and pen: it annoyed people
    (work / "sfx_cues.json").write_text(json.dumps({"duration": film.duration, "cues": cues, "room_tone": []}))
    subprocess.run([sys.executable, SKILL / "build_sfx.py", "--project", work], check=True, stdout=subprocess.DEVNULL)
    mix = work / "mix.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", OUT / f"voice/{name}.wav", "-i", work / "audio/sfx.wav", "-filter_complex",
                    f"[0:a]loudnorm=I=-16:TP=-2:LRA=11,aresample=48000,aformat=channel_layouts=stereo,apad[v];[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=-15dB[s];[v][s]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.84:level=disabled,atrim=0:{film.duration}", mix], check=True)
    return mix


def render(name):
    from PIL import Image
    from board import FILMS, Player
    t0 = time.time(); work = OUT / f"case-{name}"; work.mkdir(parents=True, exist_ok=True)
    p = Player(name, W, H); n = int(p.film.duration * 30); mix = sound(name, p.film, work)
    Image.fromarray(p.frame(round((p.doc.E(FILMS[name]["poster"]) + .1) * 30))).save(OUT / f"{name}.webp", quality=86, method=6)  # poster: the end of that line
    cuts = [n * i // JOBS for i in range(JOBS + 1)]; jobs = [(name, cuts[i], cuts[i + 1], work / f"{i}.mp4") for i in range(JOBS)]
    with mp.get_context("spawn").Pool(JOBS) as pool: pool.map(part, jobs)
    (work / "list.txt").write_text("".join(f"file '{j[3]}'\n" for j in jobs))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", work / "list.txt", "-i", mix, "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", "-shortest", OUT / f"{name}.mp4"], check=True)
    for f in work.glob("*.mp4"): f.unlink()
    mix.unlink()
    print(f"{name}: {n / 30:.0f} s of film in {time.time() - t0:.0f} s, {(OUT / f'{name}.mp4').stat().st_size / 1e6:.1f} MB", flush=True)


def resound(name):
    """New sound under the finished pictures in docs/films"""
    from board import Player
    work, mp4 = OUT / f"sound-{name}", HERE.parents[1] / f"docs/films/{name}.mp4"; mix = sound(name, Player(name, 320, 180).film, work)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", "-shortest", work / "new.mp4"], check=True)
    (work / "new.mp4").replace(mp4); mix.unlink(); print(name, "has its new sound", flush=True)


def look(name, at):
    from PIL import Image
    from board import Player
    p = Player(name, 960, 540); d = p.doc
    at = at or [d.E(i) - .15 for i in range(len(d.lines))] + [d.duration - .8]
    cols = 4 if len(at) > 6 else 2; rows = -(-len(at) // cols); sheet = Image.new("RGB", (cols * 640, rows * 360)); t0 = time.time()
    for k, t in enumerate(at): sheet.paste(Image.fromarray(p.frame(round(t * 30))).resize((640, 360)), (k % cols * 640, k // cols * 360))
    (OUT / "look").mkdir(exist_ok=True); sheet.save(OUT / f"look/{name}.jpg", quality=88); print(name, f"{d.duration:.0f} s,", f"{(time.time() - t0) / len(at):.2f} s a picture")


if __name__ == "__main__":
    if sys.argv[1] == "look": look(sys.argv[2], [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None)
    elif sys.argv[1] == "sound":
        for f in sys.argv[2:]: resound(f)
    else:
        for f in sys.argv[1:]: render(f)
