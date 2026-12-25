#!/usr/bin/env python3
"""Notes in src/pages/*.md -> the finished website in docs/, which GitHub Pages serves.   uv run --with markdown src/build.py

Besides Markdown a page can use:  # id | Name (a station)   {{film Name}}   {{demo name}}   {{ask question | answer}}
{{case name | Title}} ... {{end}}   {{photo key key | caption}}   {{yt id | why watch it}}   {{change page station | why}}   ```run folder (tested by src/check.py and src/shell/test.mjs; $ lines are commands)   ```sh"""
import html
import json
import re
from pathlib import Path

import markdown

SRC = Path(__file__).parent
SITE = SRC.parent / "docs"
REPO = "https://github.com/23f2005639/mind-the-shell"
LINES = {"linux": "Linux", "codes": "Codes", "files": "Files", "web": "Web", "detective": "Detective"}
SAID = {f: [l if isinstance(l, str) else l[0] for l in ls] for f, ls in json.loads((SRC / "films/lines.json").read_text()).items()}
SECONDS = {f: t["length"] for f, t in json.loads((SRC / "films/times.json").read_text()).items()}
VIDEOS = json.loads((SRC / "videos.json").read_text())   # id: [channel, title, minutes, views], read with yt-dlp on 24 December 2026
PHOTOS = json.loads((SRC / "photos/photos.json").read_text())  # from src/photos/get.py: author, licence, page
SOURCES = json.loads((SRC / "sources.json").read_text())  # page: [[name, address], ...]
EXERCISES = [re.search(r'station: "(\w+)"', l)[1] for l in (SITE / "shell/exercises.js").read_text().splitlines() if l.startswith("  {")]   # one station per exercise of the terminal
FILM_NAMES = {"Enter": "What happens after Enter", "Tree": "Walking the tree", "Pipe": "Four programs in a row", "Rights": "Nine switches", "Deleted": "Deleted, not gone",
              "Base64": "Moving the fences", "Caesar": "Two alphabets", "Pad": "One key, used twice", "Hash": "Fingerprints and salt", "Magic": "The first bytes", "Clocks": "One bell, two clocks",
              "Trip": "There and back", "Quote": "The extra quote", "Climb": "Three times up", "Wall": "A note that runs", "Zones": "Five clocks", "Window": "The view from the window",
              "Kitchen": "The kitchen", "Caretaker": "The caretaker", "Hobby": "Just a hobby", "Vanish": "Ninety percent gone", "Courier": "The courier", "Drafts": "Never sent", "Queen": "The queen's letters",
              "Floppy": "Two lines he never saw", "Cents": "75 cents", "Web": "Vague but exciting", "Cards": "130 million cards", "Hero": "One million friends", "Search": "Who wrote first?", "Pool": "Beside the pool",
              "Overnight": "Too much to read", "Reused": "The page printed twice", "Suburbs": "The family next door", "Billboard": "The truck and the billboard", "Asleep": "The hours without a word"}
FILM_PHOTOS = {f: re.findall(r"\w+", pics) for line in LINES for f, pics in re.findall(r"^  (\w+): \{ (?:photos: \[(.*?)\], )?poster:", (SRC / f"films/{line}.js").read_text(), flags=re.M)}
for name, story in re.findall(r'^"(\w+)": dict\((.*?)^\]\),', (SRC / "cases/stories.py").read_text(), flags=re.M | re.S):  # the real cases
    FILM_PHOTOS[name] = list(dict.fromkeys(k for ks in re.findall(r'(?:person|photo)\("(\w+)"|people\(\("(\w+)"|\), \("(\w+)", "[A-Z]{2}|img="(\w+)"', story) for k in ks if k in PHOTOS))
assert set(FILM_PHOTOS) == set(SAID) == set(SECONDS) == set(FILM_NAMES), "films, words and names disagree"
inline = lambda s: re.sub(r"^<p>|</p>$", "", markdown.markdown(s.strip()))


def pages():
    out = {}
    for name in [*LINES, "setup"]:
        head, *parts = re.split(r"^# ", (SRC / f"pages/{name}.md").read_text(), flags=re.M)
        meta = dict(l.split(": ", 1) for l in head.strip().splitlines())
        stations = []
        for p in parts:
            top, body = p.split("\n", 1)
            sid, title = top.split(" | ")
            stations.append((sid.strip(), title.strip(), body))
        out[name] = (meta, stations)
    return out


def film(m, words=True):
    n = m[1]
    said = " ".join(html.escape(s) for s in SAID[n])
    used = f' data-photos="{" ".join(FILM_PHOTOS[n])}"' if FILM_PHOTOS[n] else ""
    return (f'<figure class="film-box"{used}><video controls playsinline preload="none" poster="films/{n}.webp" width="1920" height="1080" data-seconds="{SECONDS[n]:.0f}" aria-label="{FILM_NAMES[n]}, a film with a voice and captions">'
            f'<source src="films/{n}.mp4" type="video/mp4"></video><figcaption><b>{FILM_NAMES[n]}</b>' + (f"<details><summary>Read it instead</summary><p>{said}</p></details>" if words else "") + "</figcaption></figure>")


def yt(m):
    vid, why = m[1], m[2]
    channel, title, length, views = VIDEOS[vid]
    return (f'<div class="watch"><a href="https://www.youtube.com/watch?v={vid}" data-yt="{vid}"><svg viewBox="0 0 40 40" aria-hidden="true"><path d="M13 9l19 11-19 11z"/></svg>'
            f'<span><b>{html.escape(title)}</b><small>{html.escape(channel)}, {length}, {views} views</small></span></a><p>{inline(why)}</p></div>')


def photo(m):
    keys, cap = m[1].split(), m[2]
    pics = "".join(f'<img src="photos/{k}.webp" alt="" loading="lazy" width="{w}" height="{h}">' for k in keys for w, h in [size(SITE / f"photos/{k}.webp")])
    return f'<figure class="photo" data-photos="{" ".join(keys)}"><div>{pics}</div><figcaption>{inline(cap)}</figcaption></figure>'


def size(f):
    """Width and height out of a WebP file's head (VP8 or VP8X), so the page doesn't jump while pictures load"""
    b = f.read_bytes()[:40]
    if b[12:16] == b"VP8X":
        return int.from_bytes(b[24:27], "little") + 1, int.from_bytes(b[27:30], "little") + 1
    assert b[12:16] == b"VP8 ", f
    return int.from_bytes(b[26:28], "little") & 0x3FFF, int.from_bytes(b[28:30], "little") & 0x3FFF


def block(m):
    kind, where, body = m[1], m[2].strip(), m[3].rstrip("\n")
    if kind == "text":
        return f'<pre class="plain" tabindex="0"><code>{html.escape(body)}</code></pre>'
    if kind == "sh":
        rows, copy = [("cmd", l) for l in body.splitlines()], body
    else:
        rows = [("cmd", l[2:]) if l.startswith("$ ") else ("out", l) for l in body.splitlines()]
        copy = "\n".join(l for k, l in rows if k == "cmd")
    # the small terminal (docs/shell) can't do these; src/shell/test.mjs skips them, too
    attempt = f'<button type="button" class="btn" data-try="{"" if where == "." else where}">Try it</button>' if kind == "run" and not re.search("exiftool|python3|curl", copy) else '<a href="setup.html">Needs the practice machine</a>' if kind == "run" else ""
    lines = "\n".join(f'<span class="{k}">{html.escape(l)}</span>' if l != "…" else '<span class="more">… (more, and yours may look different)</span>' for k, l in rows)
    top = f"<span>~/session/{where}</span>" if where not in ("", ".") else "<span></span>"
    if where not in ("", "."):
        copy = f"cd ~/session/{where}\n{copy}"
    return f'<div class="term"><div>{top}{attempt}<button type="button" data-copy="{html.escape(copy, quote=True)}">Copy</button></div><pre tabindex="0"><code>{lines}</code></pre></div>'


def body(text, all_pages):
    keep = []

    def hold(s):  # finished HTML waits outside while Markdown works
        keep.append(s)
        return f"\n\n<div>@{len(keep) - 1}@</div>\n\n"

    def change(m):
        page, sid, why = m[1], m[2], m[3]
        name = next(t for i, t, _ in all_pages[page][1] if i == sid)
        return hold(f'<p class="change line-{page}"><a href="{page}.html#{sid}"><b>Same idea in {LINES[page]}: {html.escape(name)}</b></a> {why}</p>')

    def case(m):  # how it begins, the film and the lesson stand open; the same story in words, to its end, unfolds
        parts = re.split(r"\n\s*\n", m[2].strip())
        films, photos = [[p for p in parts if p.startswith("{{" + k)] for k in ("film", "photo")]
        first, *rest = [p for p in parts if p not in films + photos]
        assert len(films) == 1 and rest, m[1]
        moral = re.search(r"\s*(\*\*[^*]+\*\*)$", rest[-1])
        rest[-1] = rest[-1][:moral.start()] if moral else rest[-1]
        return "\n\n".join([hold(f'<aside class="case"><h3><small>Real case</small> {html.escape(m[1])}</h3>'), first, hold(film(re.search(r"film (\w+)", films[0]), False)), *photos,
                            hold('<details class="story-rest"><summary>Read the whole story</summary>'), *[p for p in rest if p], hold("</details>"), moral[1] if moral else "", "<div>@end@</div>"]) + "\n\n"
    text = re.sub(r"^```(run|sh|text) ?(.*)\n([\s\S]*?)^```$", lambda m: hold(block(m)), text, flags=re.M)
    text = re.sub(r"\{\{case \w+ \| (.*?)\}\}\n([\s\S]*?)\{\{end\}\}", case, text)
    text = re.sub(r"\{\{film (\w+)\}\}", lambda m: hold(film(m)), text)
    text = re.sub(r"\{\{photo ([\w ]+) \| (.*?)\}\}", lambda m: hold(photo(m)), text)
    text = re.sub(r"\{\{demo (\w+)\}\}", lambda m: hold(f'<div class="demo" data-demo="{m[1]}"><noscript>This small tool needs JavaScript.</noscript></div>'), text)
    text = re.sub(r"\{\{yt ([\w-]+) \| (.*?)\}\}", lambda m: hold(yt(m)), text)
    text = re.sub(r"\{\{change (\w+) (\w+) \| (.*?)\}\}", change, text)
    text = re.sub(r"^\{\{ask (.*?\?|.*?\.) \| (.*)\}\}$", lambda m: hold(f'<details class="ask"><summary>{inline(m[1])}</summary><p>{inline(m[2])}</p></details>'), text, flags=re.M)
    assert "{{" not in text, text[text.index("{{"):][:200]
    out = markdown.markdown(text, extensions=["tables", "sane_lists"])
    out = out.replace("<table>", '<div class="scroll" tabindex="0"><table>').replace("</table>", "</table></div>").replace("<thead>\n<tr>\n<th></th>\n<th></th>\n</tr>\n</thead>\n", "")
    out = out.replace("<div>@end@</div>", "</aside>")
    out = out.replace('<a href="http://localhost', '<a target="_blank" rel="noopener" href="http://localhost')  # the notes stay open behind it
    return re.sub(r"<div>@(\d+)@</div>", lambda m: keep[int(m[1])], out)


def practise(station):
    n = EXERCISES.count(station)
    return f'<p class="go"><button type="button" class="btn" data-station="{station}">{"An exercise" if n == 1 else f"{n} exercises"} in the terminal</button></p>' if n else ""


def code_words(t):
    """Cinzel has only capitals, so words you type keep their own letters"""
    return re.sub(r"\b(find|grep)\b", r"<code>\1</code>", html.escape(t))


def shell(name, title, about, main, cls=""):
    nav = "".join(f'<a class="line-{k}" href="{k}.html"{" aria-current=page" if k == name else ""}>{v}</a>' for k, v in LINES.items())
    src = "".join(f'<li><a href="{u}">{html.escape(t)}</a></li>' for t, u in SOURCES.get(name, []))
    vids = "".join(f'<li><a href="https://www.youtube.com/watch?v={v}">{html.escape(VIDEOS[v][1])}</a>, {html.escape(VIDEOS[v][0])}</li>' for v in dict.fromkeys(re.findall(r'data-yt="([\w-]+)"', main)))
    shown = dict.fromkeys(k for ks in re.findall(r'data-photos="([\w ]+)"', main) for k in ks.split())
    pics = "".join(f'<li><a href="{PHOTOS[k]["page"]}">{html.escape(re.sub(r"\.(jpe?g|png)$", "", PHOTOS[k]["file"], flags=re.I))}</a>, {html.escape(PHOTOS[k]["author"][:70])}, ' + (f'<a href="{PHOTOS[k]["licence_url"]}">{PHOTOS[k]["licence"]}</a>' if PHOTOS[k]["licence_url"] else PHOTOS[k]["licence"]) + "</li>" for k in shown)
    refs = f"<details><summary>Sources for this page</summary><ul>{src}</ul></details>" if src else ""
    refs += f"<details><summary>Videos on this page</summary><ul>{vids}</ul><p>They belong to their makers and play from YouTube. View counts are from December 2026.</p></details>" if vids else ""
    refs += f"<details><summary>Photos on this page</summary><ul>{pics}</ul><p>Some are shown inside the films. From Wikimedia Commons, cropped, and in the films toned to match each other. Films that show these photos may be shared under CC BY-SA 4.0.</p></details>" if pics else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(about, quote=True)}">
<meta property="og:title" content="{html.escape(title, quote=True)}">
<meta property="og:description" content="{html.escape(about, quote=True)}">
<meta property="og:type" content="website">
<meta property="og:image" content="https://23f2005639.github.io/mind-the-shell/card.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#07100b">
<link rel="icon" href="icon.png" type="image/png" sizes="64x64">
<link rel="apple-touch-icon" href="icon-touch.png">
<link rel="preload" href="fonts/Cinzel.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/GoogleSans.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="style.css">
<script src="notes.js" defer></script>
</head>
<body class="{cls}">
<a class="skip" href="#main">Skip to the notes</a>
<header class="top"><a class="name" href="./">Doomverse<small>GDG IIPS</small></a><button type="button" class="menu" aria-expanded="false" aria-controls="menu" hidden>Menu</button><nav id="menu" aria-label="Subjects">{nav}<a href="terminal.html"{" aria-current=page" if name == "terminal" else ""}>Terminal</a><a href="setup.html"{" aria-current=page" if name == "setup" else ""}>Setup</a></nav></header>
<main id="main">{main}</main>
<footer class="foot">{refs}<section class="edu"><h2>For learning only</h2><p>The real cases are told to show how these things work and why they matter, from public reports named above. They praise nobody and accuse nobody of more than courts and
the people themselves have said. Try the techniques only on machines that are yours, or where the owner said yes.</p></section>
<section><h2>About these notes</h2><p>Words, films and exercises were made for this site. The pictures of Doom on the front page and in its opening film come from posters of Avengers: Doomsday, © Marvel Studios, some of them possibly fan edits. The cloaked figure in the castle rooms was modelled in Blender.
The empty castle rooms were painted by an image generator. Planet maps: <a href="https://www.solarsystemscope.com/textures/">Solar System Scope</a>, CC BY 4.0, based on NASA data. Opening sound: Holst, Mars, United States Air Force Band, and thunder by stephan, both public domain. The voice in the films is a computer's: <a href="https://huggingface.co/hexgrad/Kokoro-82M">Kokoro</a>, free under the Apache licence. The films of the real cases are drawn with the engine of <a href="https://github.com/Moh4696/open-3d-skills">cinematic-film</a>, free under the MIT licence. Papers in them that say “a recreation” are drawn by us, and “no free photo” means that we found none we may show. The small terminal understands bash thanks to <a href="https://github.com/vercel-labs/just-bash">just-bash</a> by Vercel and other <a href="shell/LICENSES.txt">free programs</a>. The files and the practice machine are on <a href="{REPO}">GitHub</a>.
The typefaces are Cinzel, Google Sans and Atkinson Hyperlegible Mono, in the case films also Bebas Neue and Libre Baskerville, all free under the <a href="fonts/OFL-Cinzel.txt">Open Font License</a>. All people in the exercises are made up.</p>
<p>Doctor Doom belongs to Marvel. The glass in the header is from a film still too. The GDG mark belongs to Google. Made by the students of GDG IIPS as free study notes, not affiliated with or endorsed by Marvel, Disney or Google.</p>
</section></footer>
</body>
</html>
"""


def main():
    P = pages()
    for name, (meta, stations) in P.items():
        rail = "".join(f'<li><a href="#{i}">{html.escape(t)}</a></li>' for i, t, _ in stations)
        nr = lambda k: "" if name == "setup" else f'<a class="nr" href="#lessons">Lesson {k} of {len(stations)}</a>'
        parts = "".join(f'<section class="stop" id="{i}">{nr(k)}<h2>{code_words(t)}</h2>{body(b, P)}{practise(i)}</section>' for k, (i, t, b) in enumerate(stations, 1))
        title = meta["title"]
        kind = f"line-{name}"
        order = list(LINES)
        nxt = order[order.index(name) + 1] if name in LINES and name != order[-1] else None
        end = f'<a class="next line-{nxt}" href="{nxt}.html"><img src="art/{nxt}-small.webp" width="960" height="411" alt="" loading="lazy"><span>Next: {P[nxt][0]["title"]}</span></a>' if nxt else '<a class="next" href="./"><img src="art/hall-small.webp" width="1200" height="675" alt="" loading="lazy"><span>Back to the front page</span></a>'
        if name == order[-1]:
            end = ('<section class="stop"><h2>You finished. Now use it all</h2><p>That was the last lesson. These need everything at once, and they are free:</p><ul><li><a href="terminal.html#hunt">The last samosa</a>, a small hunt in the terminal of this site. Start here.</li>'
                   '<li><a href="https://overthewire.org/wargames/bandit/">OverTheWire: Bandit</a>, a Linux game that gets harder level by level.</li><li><a href="https://picoctf.org">picoCTF</a>, puzzles about codes, files and websites, made for students.</li></ul></section>') + end
        first = f'<p class="go"><button type="button" class="btn" data-try="" data-lines="{meta["first"]}">Type your first command now</button></p>' if "first" in meta else ''
        art = (f'<img class="art" src="art/{name}.webp" srcset="art/{name}-small.webp 960w, art/{name}.webp 1920w" sizes="100vw" width="1920" height="823" alt="" fetchpriority="high">')
        page = (f'<div class="head {kind}" data-depth>{art}<h1>{html.escape(title)}</h1><p>{inline(meta["lede"])}</p>{first}</div>'
                f'<details class="lessons {kind}" id="lessons"><summary>{"On this page" if name == "setup" else f"All {len(stations)} lessons in this part"}</summary><ol>{rail}</ol></details>'
                f'<div class="ride {kind}"><nav class="rail" aria-label="Lessons"><ol>{rail}</ol></nav><div class="stops">{parts}{end}</div></div>')
        (SITE / f"{name}.html").write_text(shell(name, f"{title}, Mind the Shell", html.unescape(re.sub("<.*?>", "", inline(meta["lede"]))), page))
    lists = "".join(f'<section class="line-{n}"><h2><a href="{n}.html">{P[n][0]["title"]}</a></h2><ol>' + "".join(f'<li><a href="{n}.html#{i}">{html.escape(t)}</a></li>' for i, t, _ in P[n][1]) + "</ol></section>" for n in LINES)
    counts = {n: len(P[n][1]) for n in LINES}
    home = re.sub(r"\{\{n (\w+)\}\}", lambda m: str(sum(counts.values()) if m[1] == "all" else counts[m[1]]), (SRC / "pages/home.html").read_text()).replace("{{lists}}", lists).replace("{{map}}", metro(P))
    home = re.sub(r"> +<(?=section|div|img|a )", "><", home)
    (SITE / "index.html").write_text(shell("home", "Doomverse, Mind the Shell: Linux and security notes for beginners", "Free notes for people who have never opened a terminal: Linux, codes, files, websites and detective work, with short films and a practice machine of your own.", home, "home"))
    (SITE / "terminal.html").write_text(shell("terminal", "The terminal, Mind the Shell", f"A small Linux inside the page, with {len(EXERCISES)} exercises. Nothing to install, and nothing you type can break.",
        '<h1 class="skip">The terminal</h1><div id="shell"><noscript><p>The terminal needs JavaScript. <a href="setup.html">Your own practice machine</a> does not.</p></noscript></div>', "at-shell"))
    assert set(EXERCISES) <= {i for _, st in P.values() for i, _, _ in st}, "an exercise belongs to no station"
    for page in SITE.glob("*.html"):  # every link inside the site must lead somewhere
        for href in re.findall(r'(?:href|src|poster)="([^"]+)"', page.read_text()):
            if re.match(r"https?:|data:", href):
                continue
            file, _, sid = href.partition("#")
            target = page if file == "" else SITE / ("index.html" if file == "./" else file)
            assert target.exists(), (page.name, href)
            assert not sid or (f'id: "{sid}"' in (SITE / "shell/exercises.js").read_text() if file == "terminal.html" else f'id="{sid}"' in target.read_text()), (page.name, href)
    print("built", len(P) + 2, "pages,", sum(len(s) for _, s in P.values()), "stations")


# ---------------------------------------------------------------- the map on the front page
TRACK = {"linux": "M1130 610 H870 L820 560 V170 L770 120 H740 L690 170 V570 L650 610 H470", "codes": "M560 250 H430 V450 L350 530 H120", "files": "M480 200 L430 250 H290 L200 160 V130",
         "web": "M80 350 H1130", "detective": "M650 130 H80"}
STOPS = {  # station: x, y, where its name stands
    "linux": {"computer": (1120, 610, "b"), "system": (1030, 610, "t"), "linux": (950, 610, "b"), "server": (870, 610, "bl"), "terminal": (820, 510, "r"), "enter": (820, 435, "r"), "tree": (820, 350, ""), "reading": (820, 265, "r"), "making": (820, 185, "r"),
              "finding": (690, 235, "r"), "pipes": (690, 350, ""), "rights": (690, 430, "l"), "links": (690, 500, "l"), "programs": (640, 610, "b"), "ssh": (480, 610, "b")},
    "codes": {"secret": (550, 250, "r"), "letters": (430, 250, ""), "base64": (430, 350, ""), "caesar": (430, 440, "r"), "vigenere": (350, 530, "b"), "pad": (240, 530, "t"), "hash": (130, 530, "b")},
    "files": {"what": (480, 200, "r"), "magic": (430, 250, "tl"), "strings": (350, 250, "b"), "diff": (268, 228, "b"), "clocks": (200, 130, "")},
    "web": {"begin": (90, 350, "b"), "rules": (165, 350, "t"), "trip": (235, 350, "b"), "tools": (325, 350, "t"), "trust": (430, 350, "br"), "sql": (560, 350, "t"), "command": (690, 350, "bl"), "path": (820, 350, "br"), "xss": (930, 350, "b"), "bot": (1020, 350, "t"), "door": (1110, 350, "b")},
    "detective": {"osint": (640, 130, "b"), "search": (550, 130, "t"), "photos": (440, 130, "b"), "place": (320, 130, "t"), "zones": (200, 130, "t"), "alibi": (90, 130, "b")}}
SHORT = {"linux": "Computers|Who's in charge|Linux|Servers|The black window|First words|Where am I?|Looking|Making|find, grep|Pipes|Rights|Links|Processes|ssh", "codes": "Secrets|Letters|Base64|Caesar|Vigenère|XOR|Hashes",
         "files": "What is a file?|Magic bytes|strings|diff|Clocks", "web": "The start|Rules|HTTP|Browser tools|Trust|SQL|Commands|Paths|XSS|Chatbots|The method", "detective": "OSINT|Search|Photos|Places|Time zones|Alibis"}


def metro(P):
    names = {(n, i): t for n in LINES for (i, _, _), t in zip(P[n][1], SHORT[n].split("|"), strict=True)}
    assert {(n, i) for n in STOPS for i in STOPS[n]} == set(names), "map and pages disagree"
    out = [f'<path id="t-{n}" class="track line-{n}" d="{d}"/>' for n, d in TRACK.items()]
    seen = {}
    for n in STOPS:
        for i, (x, y, side) in STOPS[n].items():
            seen.setdefault((x, y), []).append((n, i, side))
    for (x, y), who in seen.items():
        big = len(who) > 1
        dot = f'<circle class="{"swap" if big else "dot"}" cx="{x}" cy="{y}" r="{15 if big else 9}"/>'
        labels, up = "", 0
        for n, i, side in who:
            if big and not side:  # the second name at an interchange stands on the other side of the line
                dx, dy, a = {"tree": (24, -20, "start"), "pipes": (-24, -20, "end"), "letters": (24, 38, "start"), "base64": (24, -20, "start"), "clocks": (22, 38, "start")}[i]
            else:
                dx, dy, a = {"r": (22, 6, "start"), "l": (-22, 6, "end"), "t": (0, -26, "middle"), "b": (0, 38, "middle"), "br": (24, 36, "start"), "tl": (-20, -22, "end"), "bl": (-24, 36, "end")}[side]
            text = names[n, i]
            labels += f'<a href="{n}.html#{i}" class="line-{n}"><text x="{x + dx}" y="{y + dy}" text-anchor="{a}">{html.escape(text)}</text></a>'
        first = who[0]
        out.append(f'<a href="{first[0]}.html#{first[1]}" class="line-{first[0]}" tabindex="-1" aria-hidden="true">{dot}</a>{labels}')
    trains = "".join(f'<rect class="train line-{n}" x="-15" y="-7" width="30" height="14" rx="3"><animateMotion dur="{t}s" repeatCount="indefinite" rotate="auto" keyPoints="0;1;1;0;0" keyTimes="0;.47;.5;.97;1" calcMode="linear"><mpath href="#t-{n}"/></animateMotion></rect>'
                     for n, t in zip(LINES, (64, 40, 30, 58, 34)))
    return f'<svg class="map" viewBox="40 76 1140 584" role="group" aria-label="Map of all lessons">{"".join(out[:5])}{trains}{"".join(out[5:])}</svg>'


main()
