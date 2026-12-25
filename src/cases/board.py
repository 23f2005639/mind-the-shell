"""Builds the wall of one case: every shot of stories.py gets a place, a camera flies from place to place, words land when they are spoken.
Uses the engine of the cinematic-film skill (MIT, github.com/Moh4696/cinematic-skill)."""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(Path.home() / ".claude/skills/cinematic-film/scripts"))
import skia  # noqa: E402
from engine import (HILITE, INK, MUSTARD, RUST, BigText, Counter, Doc, Film, GeoMap, Item, PaperDoc, PenMark, Print, RegionFill, Renderer, Route, Stamp,  # noqa: E402
                    StringLine, XMarker, clamp, draw_text, drop_anim, ease_in_out, ease_out_cubic, paint, paper_fill, partial_path, ramp, text_width)
from stories import FILMS  # noqa: E402

WORK = Path.home() / ".cache/mts-cine/wall"          # photos, textures, maps and fonts, made by prep.py
CREAM, RED, GREEN = (244, 238, 226), (176, 34, 28), (120, 208, 150)
CW, CH, COLS = 5600, 3500, 4                          # a place on the wall, and how many stand side by side
ZOOM = 0.76


class CaseDoc(Doc):
    """The engine's project folder, with the real second of every word from our own voice instead of a guess"""

    def __init__(self, name):
        self.dir, self.prep, self.name = WORK, WORK / "assets/prep", name
        self.meta = json.loads((self.prep / "photos/meta.json").read_text())
        times = json.loads((HERE.parent / "films/times.json").read_text())[name]
        self.lines, self.duration = times["lines"], times["length"]

    def L(self, i): return self.lines[i]["start"]
    def E(self, i): return self.lines[i]["end"]

    def W(self, i, word):
        """When a word is spoken; word|1 is its second time; a number means seconds after the line starts"""
        if not isinstance(word, str):
            return self.L(i) + word
        w, _, n = word.partition("|")
        plain = lambda s: "".join(c for c in s.lower() if c.isalnum())
        hits = [s for t, s, _ in self.lines[i]["words"] if plain(t).startswith(plain(w))]
        if len(hits) <= int(n or 0):
            raise ValueError(f"{self.name}, line {i}: {word!r} is not in {' '.join(t for t, *_ in self.lines[i]['words'])}")
        return hits[int(n or 0)]


class Words(Item):
    """Left-aligned words beside a picture: a name, a red rule, what the person did"""
    z = 30

    def __init__(self, x, y, name, role, t_in, size=300, align="left"):
        super().__init__(t_in)
        self.x, self.y, self.name, self.role, self.size, self.align = x, y, name, role, size, align

    def bounds(self, res): return skia.Rect.MakeLTRB(self.x - 2600, self.y - 1200, self.x + 2600, self.y + 1200)
    def cues(self): return [("pencil", self.t_in + .15, .35, {"dur": .4})]

    def draw(self, c, res, t):
        u, y, s = ease_out_cubic(ramp(t, self.t_in, .5)), self.y, self.size
        if u <= 0:
            return
        c.save(); c.translate((1 - u) * 90, 0)
        for part in self.name:
            draw_text(c, res, part, self.x + 6, y + 12, s, "cond", (0, 0, 0), .5 * u, .03, self.align)
            draw_text(c, res, part, self.x, y, s, "cond", CREAM, u, .03, self.align); y += s * 1.02
        y -= s * .62
        w = max(text_width(res, p, s, "cond", .03) for p in self.name)
        x0 = self.x - w / 2 if self.align == "center" else self.x
        c.drawRect(skia.Rect.MakeXYWH(x0, y, w * ease_out_cubic(ramp(t, self.t_in + .15, .6)), 20), paint(RED, u))
        draw_text(c, res, self.role, self.x, y + 190, 138, "labelm", CREAM, .92 * ramp(t, self.t_in + .35, .4), 0, self.align)
        c.restore()


class NameCard(Item):
    """Somebody without a free photo: an index card with the name, and an empty frame that says so"""
    z = 12

    def __init__(self, x, y, w, h, name, t_in, rot=0.0):
        super().__init__(t_in)
        self.x, self.y, self.w, self.h, self.name, self.rot = x, y, w, h, name, rot

    def bounds(self, res): return skia.Rect.MakeLTRB(self.x - self.w, self.y - self.h, self.x + self.w, self.y + self.h)
    def cues(self): return [("pop", self.t_in, .7, {})]

    def draw(self, c, res, t):
        s, a, lift = drop_anim(t, self.t_in)
        if a <= 0:
            return
        w, h = self.w, self.h
        c.save(); c.translate(self.x, self.y); c.rotate(self.rot + 3 * lift); c.scale(s, s)
        r = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h)
        c.drawRect(r.makeOffset(14, 28 + 60 * lift), paint((0, 0, 0), .55 * a, blur=26 + 40 * lift))
        paper_fill(c, res, r, a)
        f = skia.Rect.MakeXYWH(-w * .36, -h * .4, w * .72, h * .6)
        c.drawRect(f, paint((58, 62, 60), .92 * a)); c.save(); c.clipRect(f)
        shade = paint((104, 110, 106), a); k = h * .6
        c.drawCircle(0, -h * .4 + k * .43, k * .19, shade); c.drawOval(skia.Rect.MakeXYWH(-k * .38, -h * .4 + k * .68, k * .76, k * .8), shade); c.restore()
        size = min(h * .1, h * .1 * w * .86 / max(1, text_width(res, self.name, h * .1, "cond", .03)))
        draw_text(c, res, self.name, 0, h * .335, size, "cond", INK, a, .03, "center")
        draw_text(c, res, "no free photo", 0, h * .43, h * .045, "labelm", INK, .62 * a, 0, "center")
        c.drawCircle(0, -h * .455, h * .018, paint(RED, a)); c.restore()


class Terminal(Item):
    """A small dark window; every line types itself when its word is spoken"""
    z = 14

    def __init__(self, x, y, title, rows, t_in):
        super().__init__(t_in)
        self.x, self.y, self.title, self.rows = x, y, title, rows
        longest = max(len(r) for r, _ in rows)
        self.size = min(230, 3500 / (longest * .62)); self.w = 4200; self.h = 330 + self.size * 1.75 * len(rows) + 150

    def bounds(self, res): return skia.Rect.MakeLTRB(self.x - 2500, self.y - 1500, self.x + 2500, self.y + 1500)
    def cues(self): return [("pop", self.t_in, .6, {})] + [("ticks", t, .3, {}) for _, t in self.rows]

    def draw(self, c, res, t):
        s, a, lift = drop_anim(t, self.t_in)
        if a <= 0:
            return
        w, h = self.w, self.h
        c.save(); c.translate(self.x, self.y); c.scale(s, s)
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), 46, 46)
        c.save(); c.translate(0, 34); c.drawRRect(rr, paint((0, 0, 0), .6 * a, blur=60)); c.restore()
        c.drawRRect(rr, paint((10, 20, 16), a)); c.save(); c.clipRRect(rr, skia.ClipOp.kIntersect, True)
        c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, 190), paint((30, 46, 38), a)); c.restore()
        c.drawRRect(rr, paint((92, 124, 106), .7 * a, stroke=7))
        draw_text(c, res, self.title, -w / 2 + 130, -h / 2 + 130, 104, "labelm", (188, 206, 194), a)
        y, last = -h / 2 + 330 + self.size * .6, None
        for text, at in self.rows:
            n = (t - at) / max(.02, min(.05, .6 / len(text)))
            if n > 0:
                mine = text.startswith(("$", ">"))
                draw_text(c, res, text, -w / 2 + 170, y, self.size, "mono", GREEN if mine else CREAM, a, 0, "left", reveal=n + .999)
                last = (-w / 2 + 170 + text_width(res, text[:max(0, min(len(text), int(n)))], self.size, "mono"), y)
            y += self.size * 1.75
        if last and t % 1 < .55:
            c.drawRect(skia.Rect.MakeXYWH(last[0] + 26, last[1] - self.size * .74, self.size * .5, self.size * .92), paint(GREEN, .8 * a))
        c.restore()


class Tile(Item):
    """One station of a chain: big word, small words, an arrow to the next"""
    z = 14

    def __init__(self, x, y, w, h, head, text, t_in, arrow=0):
        super().__init__(t_in)
        self.x, self.y, self.w, self.h, self.head, self.text, self.arrow = x, y, w, h, head, text, arrow

    def bounds(self, res): return skia.Rect.MakeLTRB(self.x - self.w - self.arrow, self.y - self.h, self.x + self.w, self.y + self.h)
    def cues(self): return [("pop", self.t_in, .65, {})]

    def draw(self, c, res, t):
        s, a, lift = drop_anim(t, self.t_in)
        if a <= 0:
            return
        w, h = self.w, self.h
        if self.arrow:
            u = ease_in_out(ramp(t, self.t_in - .25, .45)); x0, x1 = self.x - w / 2 - self.arrow + 50, self.x - w / 2 - 50
            c.drawLine(x0, self.y, x0 + (x1 - x0) * u, self.y, paint(HILITE, .95, stroke=30))
            if u > .95:
                for k in (-1, 1): c.drawLine(x1, self.y, x1 - 85, self.y + 85 * k, paint(HILITE, .95, stroke=30))
        c.save(); c.translate(self.x, self.y); c.scale(s, s)
        r = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h)
        c.drawRect(r.makeOffset(12, 30 + 60 * lift), paint((0, 0, 0), .5 * a, blur=28 + 40 * lift)); paper_fill(c, res, r, a)
        c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, 46), paint(RED, a))
        fit = lambda txt, size, font: min(size, size * w * .86 / max(1, text_width(res, txt, size, font, .01)))
        draw_text(c, res, self.head, 0, h * .05, fit(self.head, 290, "cond"), "cond", INK, a, .01, "center")
        draw_text(c, res, self.text, 0, h * .3, fit(self.text, 128, "labelm"), "labelm", INK, .85 * a * ramp(t, self.t_in + .2, .3), .01, "center")
        c.restore()


COUNTRIES = {"belize": {"BELIZE": (17.0, -88.75), "GUATEMALA": (15.0, -90.9), "MEXICO": (17.5, -92.0), "HONDURAS": (14.7, -86.6)},
             "ukraine": {"UKRAINE": (49.2, 32.0), "RUSSIA": (51.2, 41.3)}, "cold": {"UNITED STATES": (47, -103), "CANADA": (56, -103), "RUSSIA": (61, 55)}}
LON0, LAT0 = {"belize": -89, "ukraine": 37, "cold": -35}, {"belize": 16.5, "ukraine": 49.5, "cold": 45}


class Fill(RegionFill):
    """The coloured country stays on its sheet"""

    def draw(self, c, res, t):
        c.save(); c.clipRect(self.m.sheet().makeInset(70, 70)); super().draw(c, res, t); c.restore()


class Country(Item):
    """A quiet country name printed on the map"""
    z = 3

    def __init__(self, name, x, y, t_in): super().__init__(t_in); self.name, self.x, self.y = name, x, y
    def bounds(self, res): return skia.Rect.MakeLTRB(self.x - 900, self.y - 200, self.x + 900, self.y + 200)
    def draw(self, c, res, t): draw_text(c, res, self.name, self.x, self.y, 92, "labelm", (70, 52, 40), .62, .18, "center")


class Ring(Item):
    """A smooth red loop drawn round a number"""
    z = 50

    def __init__(self, x, y, w, h, t_in):
        super().__init__(t_in); self.box = skia.Rect.MakeXYWH(x - w, y - h, 2 * w, 2 * h); self.p = skia.Path()
        for i in range(121):
            th, k = -2.1 + 2 * math.pi * 1.1 * i / 120, 1 + .055 * i / 120
            (self.p.lineTo if i else self.p.moveTo)(x + math.cos(th) * w / 2 * k, y + math.sin(th + .06) * h / 2 * k)

    def bounds(self, res): return self.box
    def cues(self): return [("pencil", self.t_in, .5, {"dur": .6})]
    def draw(self, c, res, t):
        u = ease_in_out(ramp(t, self.t_in, .6))
        if u > 0: c.drawPath(partial_path(self.p, u), paint((206, 44, 34), .95, stroke=26))


class Seal(Stamp):
    """A stamp you can read on anything: a solid red block with light letters"""

    def draw(self, c, res, t):
        u = ramp(t, self.t_in, .14)
        if u <= 0:
            return
        k = 1.7 - .7 * ease_out_cubic(u); w, h = text_width(res, self.text, self.size, "cond", .05) + self.size * .9, self.size * 1.5
        c.save(); c.translate(self.x, self.y); c.rotate(self.rot); c.scale(k, k); r = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h)
        c.drawRect(r.makeOffset(10, 24), paint((0, 0, 0), .5 * u, blur=24)); c.drawRect(r, paint((178, 26, 22), min(1, u * 3)))
        c.drawRect(r.makeInset(self.size * .1, self.size * .1), paint(CREAM, .85 * u, stroke=self.size * .035))
        draw_text(c, res, self.text, 0, self.size * .36, self.size, "cond", CREAM, min(1, u * 3), .05, "center"); c.restore()


class Poster(Item):
    """The big words: a sheet of paper pinned to the wall, ink on it, a marker line under it"""
    z = 14

    def __init__(self, x, y, text, sub, t_in, t_sub, rot):
        super().__init__(t_in); self.x, self.y, self.text, self.sub, self.t_sub, self.rot = x, y, text, sub, t_sub, rot

    def bounds(self, res): return skia.Rect.MakeLTRB(self.x - 2600, self.y - 1300, self.x + 2600, self.y + 1300)
    def cues(self): return [("slide", self.t_in, .6, {}), ("marker", self.t_sub, .6, {})]

    def draw(self, c, res, t):
        s, a, lift = drop_anim(t, self.t_in)
        if a <= 0:
            return
        size = min(780, 780 * 3500 / text_width(res, self.text, 780, "cond", .02)); small = min(190, 190 * 3300 / text_width(res, self.sub, 190, "labelm"))
        w, h = max(2900, text_width(res, self.text, size, "cond", .02) + 620), size + small + 760
        c.save(); c.translate(self.x, self.y); c.rotate(self.rot + 2 * lift); c.scale(s, s); r = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h)
        c.drawRect(r.makeOffset(16, 34 + 70 * lift), paint((0, 0, 0), .55 * a, blur=34 + 50 * lift)); paper_fill(c, res, r, a, 1.6)
        c.drawRect(r.makeInset(70, 70), paint(INK, .5 * a, stroke=8))
        base = -h / 2 + 300 + size * .74; u = ease_out_cubic(ramp(t, self.t_sub, .5))
        c.drawRect(skia.Rect.MakeXYWH(-w / 2 + 240, base - size * .1, (w - 480) * u, size * .24), paint(HILITE, .9 * a))
        draw_text(c, res, self.text, 0, base, size, "cond", INK, a, .02, "center")
        draw_text(c, res, self.sub, 0, base + size * .16 + small + 130, small, "labelm", INK, .9 * a * ramp(t, self.t_sub + .15, .35), 0, "center")
        for k in (-1, 1): c.drawCircle(k * (w / 2 - 130), -h / 2 + 130, 34, paint(RED, a))
        c.restore()


class Hours(Item):
    """Posts per hour of the day: the shape reported by Stefan Thomas, drawn, not measured"""
    z = 14
    BARS = [.72, .66, .6, .48, .3, .05, .02, .01, .02, .02, .04, .22, .4, .55, .7, .84, .92, 1, .96, .9, .88, .86, .82, .78]

    def __init__(self, x, y, t_in, t_gap):
        super().__init__(t_in)
        self.x, self.y, self.t_gap = x, y, t_gap

    def bounds(self, res): return skia.Rect.MakeLTRB(self.x - 2600, self.y - 1500, self.x + 2600, self.y + 1500)
    def cues(self): return [("shimmer", self.t_in + .3, .6, {})]

    def draw(self, c, res, t):
        a = ramp(t, self.t_in, .3)
        if a <= 0:
            return
        w, h, x0, base = 4100, 1350, self.x - 2050, self.y + 620
        g = ramp(t, self.t_gap, .5)
        c.drawRect(skia.Rect.MakeXYWH(x0 + 5 * w / 24, base - h, 6 * w / 24, h), paint(HILITE, .2 * g))
        for i, v in enumerate(self.BARS):
            u = ease_out_cubic(ramp(t, self.t_in + .2 + i * .05, .6)); bh = max(8, v * h * .92 * u)
            c.drawRect(skia.Rect.MakeXYWH(x0 + i * w / 24 + 18, base - bh, w / 24 - 36, bh), paint((122, 178, 208), a))
        c.drawLine(x0, base + 6, x0 + w, base + 6, paint(CREAM, .8 * a, stroke=10))
        for i in range(0, 25, 6): draw_text(c, res, f"{i}:00", x0 + i * w / 24, base + 180, 125, "labelm", CREAM, a, 0, "center")
        draw_text(c, res, "Posts by hour of the day, London time (drawn after his chart)", self.x, self.y - 890, 122, "labelm", CREAM, a, 0, "center")
        draw_text(c, res, "ASLEEP?", x0 + 8 * w / 24, base - h * .45, 250, "cond", HILITE, g, .03, "center")


def two_lines(name, limit=13):
    """A long name over two lines"""
    w = name.split()
    if len(name) <= limit or len(w) == 1:
        return [name]
    k = min(range(1, len(w)), key=lambda k: max(len(" ".join(w[:k])), len(" ".join(w[k:]))))
    return [" ".join(w[:k]), " ".join(w[k:])]


class Still(Film):
    def camera(self, t):
        if self._cam is None: self._build()
        x, y, z, r = (k(t) for k in self._cam)
        return x, y, math.exp(z), r


def build(name):
    story, doc = FILMS[name], CaseDoc(name)
    lines, L, E, W = story["lines"], doc.L, doc.E, doc.W
    assert len(lines) == len(doc.lines), f"{name}: run stories.py and the voice again"
    film = Still(doc.duration, 30, story["look"])
    film.look["grain"] = 0; film.look["vignette"] = min(film.look["vignette"], .6)
    add, res, places = film.add, doc.res(), {}
    order = [i for i, l in enumerate(lines) if l[1]["k"] != "same"]
    rows = math.ceil(len(order) / COLS)

    def frame(x, y, k, i):
        """How big a photo may be so that it fits into w x h"""
        m = doc.meta[k]; return m["w"] / m["h"]

    def face(img, who, x, y, h, t, rot, wide=9999):
        if img is None:
            add(NameCard(x, y, min(h * .8, wide), h, who, t, rot)); return min(h * .8, wide)
        r = frame(x, y, img, 0); w = min(h * r, wide)
        add(Print(img, x, y, w, rot, t)); return w

    def stamp(o, i, x, y, size=300, wide=1500):
        if "stamp" in o:
            s = o["stamp"]; size = min(size, wide / (len(s) * .43 + 1)); add(Seal(s, x, y, size, -5, W(i, o.get("at", .8))))

    last = None
    for n, i in enumerate(order):
        row, col = divmod(n, COLS); col = col if row % 2 == 0 else COLS - 1 - col
        x, y = col * CW + 260 * math.sin(n * 2.3), row * CH + 230 * math.cos(n * 1.7)
        s = lines[i][1]; k, a = s["k"], s["a"]; t = L(i) - (.55 if i else .3); side = -1 if n % 2 else 1; rot = side * 1.3
        places[i] = p = dict(x=x, y=y, z=ZOOM, mark=(x, y + 350))
        if k == "person":
            img, who, role = a; w = face(img, "" if img is None else who, x - side * 1050, y, 1800, t, -rot, 2300)
            left = x + 60 if side > 0 else x - 1950
            size = min(330, 330 * 1850 / max(text_width(res, q, 330, "cond", .03) for q in two_lines(who)))
            role_w = text_width(res, role, 138, "labelm")
            if side > 0: left = x - 1050 + w / 2 + 230
            else: left = x + 1050 - w / 2 - 230 - max(role_w, *(text_width(res, q, size, "cond", .03) for q in two_lines(who)))
            add(Words(left, y - (120 if len(two_lines(who)) > 1 else -60), two_lines(who), role, L(i) + .15, size)); p["mark"] = (x - side * 1050, y + 640); stamp(s, i, *p["mark"], 240)
        elif k == "people":
            who = a; g = 4300 / len(who); h = 1450 if len(who) < 3 else 1300
            for j, (img, nm, role) in enumerate(who):
                px = x + (j - (len(who) - 1) / 2) * g; at = t if j == 0 else W(i, next((q for q in (nm.split()[0].capitalize(), nm.split()[-1].capitalize()) if spoken(doc, i, q)), .5 + .6 * j))
                face(img, nm if img else "", px, y - 230, h, at, (-1.4, 1.2, -1)[j], g * .86)
                size = min(210, 210 * g * .9 / text_width(res, nm, 210, "cond", .03))
                role_ = role if any(ch.islower() for ch in role) and role.capitalize() != nm.split()[-1].capitalize() else ""
                add(Words(px, y + h / 2 + 25, [nm], role_, at + .15, size, "center"))
            p["mark"], p["sw"] = (x, y - 100), 1300 if len(who) == 3 and name == "Overnight" else 3000
        elif k == "photo":
            img, label = a; r = frame(x, y, img, 0); w = min(3300, 1560 * r)
            add(Print(img, x, y - 130, w, rot * .6, t, label=label, label_t=L(i) + .5)); p["z"] = .77
        elif k == "doc":
            head, sub, text, mark = a; w, h = 3300, 2150
            size = 215 if len(text) < 60 else 165
            d = add(PaperDoc(x, y, w, h, rot * .7, t, header=((head, min(230, 2700 / (len(head) * .46)), "cond"), (sub, 92, "mono")), rows=int(h * .57 / (size * 1.28)) + 1, sentence=text, sentence_row=2, sentence_size=size, row_gap=size * 1.28, row_start=.36, seed=i + 3))
            for j, ((mx, my), mw) in enumerate(d.phrase_spans(res, mark)):
                add(PenMark("highlight", mx, my, mw + 60, 0, W(i, s["at"]) + .15 + .25 * j, .4, size * 1.05, rot=rot * .7, seed=j + 2))
            stamp(s, i, x + 850, y + 810, 210)
        elif k == "term":
            add(Terminal(x, y, a[0], [(r, min(W(i, at) - .3, 1e9 if j else t + .6)) for j, (r, at) in enumerate(a[1:])], t))
        elif k == "num":
            v, cap = a; img = s.get("img"); nx = x
            if img:
                face(img, "", x - 1150, y, 1700, t, -1.2, 2200); nx = x + 1150
            p["mark"] = (x + 900, y + 300)
            size = min(1000, (1900 if img else 3900) / (len(f"{s.get('prefix', '')}{v:,}{s.get('suffix', '')}") * .43))
            at = W(i, s["at"]) - .35
            # big numbers roll; a small one must not stand there one short of the truth
            add(Counter(nx, y + size * .22, size, v, t + .2, at + .5 - t, s.get("prefix", ""), s.get("suffix", ""), start=v if v <= 100 else 0, rgb=HILITE))
            wide = text_width(res, f"{s.get('prefix', '')}{v:,}{s.get('suffix', '')}", size, "cond", .03)
            add(Ring(nx, y - size * .14, wide + 560, size * 1.25, at + .7))
            add(Words(nx, y + size * .22 + 470, [cap[0].upper() + cap[1:]], "", t + .4, min(230, 230 * (2000 if img else 4000) / text_width(res, cap, 230, "cond", .03)), "center"))
        elif k == "big":
            text, sub = a; add(Poster(x, y, text, sub, t, max(t + .4, W(i, s["at"]) - .1), rot * .8))
        elif k == "flow":
            m = len(a); g = 4500 / m; w = g - (330 if m < 4 else 230)
            for j, (head, text, at) in enumerate(a):
                add(Tile(x + (j - (m - 1) / 2) * g, y, w, 1150, head, text, max(t, W(i, at) - .1) + .001 * j, g - w if j else 0))
        elif k == "hours":
            add(Hours(x, y, t + .3, W(i, s["at"])))
        elif k == "world":
            which, marks, routes = a; data = doc.map(which); b = data["frame"]; K = 4100 / (b[2] - b[0])
            K = min(K, 2060 / (b[3] - b[1])); m = add(GeoMap(data, K, (x - (b[0] + b[2]) / 2 * K, y - (b[1] + b[3]) / 2 * K), look="period" if story["look"] == "wall" else "explainer", relief_tile=2400))
            for country, (lat, lon) in COUNTRIES[which].items():
                add(Country(country, *m.w((math.radians(lon - LON0[which]) * math.cos(math.radians(LAT0[which])), -math.radians(lat - LAT0[which]))), t))
            if "fill" in s: add(Fill(m, [s["fill"]], RUST, L(i) + .3, alpha=.8))
            for pl, label, at, sd in marks: add(XMarker(*m.place(pl), label, W(i, at), side=sd, size=1.7 if which == "belize" else 1.35, label_size=92, label_rgb=(66, 30, 20) if story["look"] == "wall" else (252, 250, 245), shadow=story["look"] != "wall"))
            for f, g_, at in routes: add(Route(m.place(f), m.place(g_), W(i, at), 1.1, .16, 30, rgb=HILITE))
            p["z"] = .74
        if last:   # the red thread from place to place
            add(StringLine((last["x"], last["y"] - 1230), (x, y - 1230), L(i) - .9, .9, .05, 16, z=5, persist=True))
        last = p

    # overlays on a place that was already there
    where = {}
    cur = None
    for i, l in enumerate(lines):
        s = l[1]
        if s["k"] == "same":
            where[i] = s.get("back", cur); assert where[i] in places, f"{name}, line {i}: {where[i]} is no place of its own"
            p = places[where[i]]; off = p.setdefault("stamps", 0); p["stamps"] += 1
            stamp(s, i, p["mark"][0], p["mark"][1] - 400 * off, 250, p.get("sw", 1500))
        else:
            cur = where[i] = i

    # camera: travel while a line starts, then hold quite still (no slow zoom, no wobble) until the next one
    for i in range(len(lines)):
        p = places[where[i]]; x, y, z, r = p["x"], p["y"] + 230, p["z"], .3 if where[i] % 2 else -.3
        if lines[i][1]["k"] == "same": x, z = p["mark"][0] * .4 + x * .6, z * 1.05
        film.shot(0 if i == 0 else L(i) + .45, x, y, z, r, 2500, .42)
        film.shot((L(i + 1) if i + 1 < len(lines) else E(i) + .3) - .35, x, y, z, r, 2500, .42)
    w, h = COLS * CW, rows * CH                       # and at the end the whole wall
    film.shot(film.duration - .9, w / 2 - CW / 2, h / 2 - CH / 2, min(3840 / (w + 300), 2160 / (h * 1.04)), 0, 30000, .05)
    film.fade_in, film.fade_out = .5, .7
    return film, doc


def spoken(doc, i, w):
    try: return doc.W(i, w)
    except ValueError: return None


class Player(Renderer):
    """The engine's frame, plus the caption of our other films: it lights up with the voice"""

    def __init__(self, name, w, h):
        self.story = FILMS[name]; film, self.doc = build(name); super().__init__(film, w, h, self.doc)
        self.k = w / 1920; self.font = skia.Font(self.res.typeface("caption"), 50 * self.k); self.font.setSubpixel(True)
        self.laid = [self.wrap(l[0]) for l in self.story["lines"]]

    def wrap(self, text):
        words = text.split(); W = lambda ws: self.font.measureText(" ".join(ws)); limit = 1560 * self.k
        n = math.ceil(W(words) / limit); best = None
        if n == 1: return [words]
        if n == 2:
            best = min(range(1, len(words)), key=lambda k: max(W(words[:k]), W(words[k:]))); return [words[:best], words[best:]]
        for slack in range(2, 60, 2):  # the evenest lines that still fit into n rows
            out = [[]]
            for w in words:
                if out[-1] and W(out[-1] + [w]) > W(words) / n * (1 + slack / 100): out.append([])
                out[-1].append(w)
            if len(out) <= n: break
        return out

    def frame(self, n):
        img = super().frame(n); t = n / self.film.fps; i = None
        for j, l in enumerate(self.doc.lines):
            if t >= l["start"] - .25: i = j
        if i is None: return img
        l, k = self.doc.lines[i], self.k
        a = clamp((t - l["start"] + .25) / .2) * (1 - clamp((t - l["end"] - .45) / .3))
        if a <= 0: return img
        import numpy as np
        rgba = np.dstack([img, np.full(img.shape[:2], 255, np.uint8)]); surf = skia.Surface(rgba); c = surf.getCanvas()
        rowsn = self.laid[i]; lh = 62 * k; top = self.H - 48 * k - lh * (len(rowsn) - 1)
        g = skia.GradientShader.MakeLinear([skia.Point(0, top - 150 * k), skia.Point(0, self.H)], [skia.Color(4, 7, 6, 0), skia.Color(4, 7, 6, int(225 * a)), skia.Color(4, 7, 6, int(240 * a))], [0, .5, 1])
        p = skia.Paint(); p.setShader(g); c.drawRect(skia.Rect.MakeXYWH(0, top - 150 * k, self.W, self.H), p)
        total = sum(len(w[0]) for w in l["words"]); said = sum(len(w[0]) * clamp((t + .08 - w[1]) / max(.01, w[2] - w[1])) for w in l["words"]) / total
        letters, run, space = sum(len(w) for r in rowsn for w in r), 0, self.font.measureText(" ")
        for r, words in enumerate(rowsn):
            x = (self.W - self.font.measureText(" ".join(words))) / 2
            for w in words:
                on = run / letters < said - .001 or t > l["end"]
                c.drawString(w, x, top + r * lh, self.font, paint((255, 246, 234) if on else (150, 160, 154), a)); x += self.font.measureText(w) + space; run += len(w)
        surf.flushAndSubmit() if hasattr(surf, "flushAndSubmit") else None
        return rgba[..., :3]
