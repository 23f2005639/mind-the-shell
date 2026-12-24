"""The moving pictures of Mind the Shell, one class per film. Silent; the sentence at the bottom tells the story, and
make.sh also writes those sentences to captions.json, so the page can show them as text.

    src/films/make.sh            all of them (needs manimgx: uv tool install --python 3.14 manimgx)
    src/films/make.sh Enter Pipe only these

Every code, hash and count in here is worked out, not typed in."""
import base64
import hashlib
import json
import os
from pathlib import Path
from string import ascii_lowercase as ABC

import numpy as np

import manimgx as m

FONTS = [str(Path(os.environ["MTS_SRC"]) / "fonts/static")]
SIGN, BODY, MONO = "Barlow", "Atkinson Hyperlegible Next", "Atkinson Hyperlegible Mono"
NIGHT, DEEP, PALE, DIM, SUN = "#1A111E", "#38243F", "#F3E9DC", "#AD9AAB", "#FFC64D"
LINE = {"linux": "#FF9A1F", "codes": "#FF5C86", "files": "#2CC7A4", "web": "#6BA1FF", "detective": "#B594FF"}
BAD, OK = "#FF7A59", "#6FE0B0"
L, R = -6.5, 6.5
m.config.background_color = NIGHT


def text(s, x=0, y=0, size=32, color=PALE, font=MONO, align="center", bold=False):
    """x is the left, middle or right end. The capitals stand in the middle of y, so words with and without tails share one line."""
    t = m.Text("H" + s, font=font, font_size=size, color=color, weight=m.BOLD if bold or font == SIGN else m.NORMAL, disable_ligatures=True, font_paths=FONTS)
    t.shift([0, y - t[0].get_center()[1], 0])
    g = m.VGroup(*t[1:])
    return g.shift([x - {"left": g.get_left(), "center": g.get_center(), "right": g.get_right()}[align][0], 0, 0])


def box(x, y, w, h, color=DEEP, fill=1, stroke=None):
    return m.Rectangle(width=w, height=h, color=color, fill_opacity=fill, stroke_width=4 if stroke else 0, stroke_color=stroke or color).move_to([x, y, 0])


def sign(s, x, y, color, size=30, pad=.28, ink=NIGHT):
    """A station sign: a coloured plate with a word on it"""
    t = text(s, x, y, size, ink, SIGN)
    return m.VGroup(box(x, y, t.width + 2 * pad, size / 100 + .34, color), t)


def photo(key, x, y, h=3.4, name=""):
    """A real photo, untouched, in a pale frame like a print on a wall. src/photos/photos.json says who took it."""
    p = m.ImageMobject(str(Path(os.environ["MTS_SRC"]) / f"photos/film/{key}.jpg")).scale_to_fit_height(h).move_to([x, y, 0])
    g = m.Group(box(x, y, p.width + .16, h + .16, PALE), p)
    if name:
        g.add(text(name, x, y - h / 2 - .38, 27, PALE, SIGN))
    return g


def page_(x, y, w=1.3, h=1.7, color=PALE, lines=4):
    """A sheet of paper with a few lines on it"""
    g = m.VGroup(box(x, y, w, h, color))
    for i in range(lines):
        g.add(box(x - w * .08 * (i % 2), y + h * .32 - i * h * .2, w * (.7 - .16 * (i % 2)), .07, NIGHT))
    return g


class Film(m.Scene):
    line = "linux"
    told, said = None, None

    def setup(self):
        self.said = []
        self.c = LINE[self.line]

    def tell(self, words, *play, rest=None, **kw):
        """A new sentence at the bottom, something happens, and there is time to read it."""
        self.said.append(words)
        new = text(words, 0, -3.35, 33, PALE, BODY)
        if new.width > 13.2:
            new.scale(13.2 / new.width)
        old, self.told = self.told, new
        self.play(m.FadeIn(new, run_time=.35), *([m.FadeOut(old, run_time=.2)] if old else []))
        if play:
            self.play(*play, **kw)
        self.wait(rest if rest is not None else .6 + len(words) * .042)

    def tear_down(self):
        out = os.environ.get("MTS_CAPTIONS")
        if out:
            Path(out, type(self).__name__ + ".json").write_text(json.dumps(self.said))


# ---------------------------------------------------------------- Linux line
class Enter(Film):
    def construct(self):
        plates = [("Terminal", "shows letters"), ("Shell", "reads your line"), ("Program", "does one job"), ("Kernel", "touches the disk")]
        xs = [-5.1, -1.7, 1.7, 5.1]
        track = m.Line([xs[0], 1.1, 0], [xs[-1], 1.1, 0], color=self.c, stroke_width=16)
        stops = m.VGroup(*[m.Circle(.24, color=PALE, fill_opacity=1, stroke_width=0).move_to([x, 1.1, 0]) for x in xs])
        names = m.VGroup(*[sign(n, x, 2.15, PALE) for (n, _), x in zip(plates, xs)])
        jobs = m.VGroup(*[text(j, x, 1.62, 23, DIM, BODY) for (_, j), x in zip(plates, xs)])
        self.play(m.Create(track), m.LaggedStart(*[m.FadeIn(s, scale=.4) for s in stops], lag_ratio=.25), run_time=1.1)
        self.tell("Four stops lie between your keyboard and your files.", m.LaggedStart(*[m.FadeIn(n) for n in names], lag_ratio=.2), m.FadeIn(jobs))
        train = m.VGroup(box(0, 0, 2.3, .62, SUN), text("ls photos", 0, 0, 27, NIGHT, bold=True)).move_to([xs[0], 1.1, 0])
        self.tell("You type a line and press Enter.", m.FadeIn(train, scale=.7))
        self.play(train.animate.move_to([xs[1], 1.1, 0]), run_time=.9)
        a, b = m.VGroup(box(-2.6, -.2, 1.0, .62, SUN), text("ls", -2.6, -.2, 28, NIGHT, bold=True)), m.VGroup(box(-.8, -.2, 1.9, .62, SUN), text("photos", -.8, -.2, 28, NIGHT, bold=True))
        self.tell("The shell cuts it at the space: a program, and what to work on.", m.TransformFromCopy(train, a), m.TransformFromCopy(train, b))
        path = m.VGroup(*[text(p, -3.6, -1.15 - i * .5, 25, DIM, align="left") for i, p in enumerate(("/usr/local/bin/ls", "/usr/bin/ls"))])
        self.tell("It looks for a file called ls, folder by folder. That list is PATH.", m.FadeIn(path), rest=.5)
        no, yes = text("no", .75, -1.15, 25, BAD, align="left"), text("found", .75, -1.65, 25, OK, align="left")
        self.play(m.FadeIn(no), run_time=.4)
        self.play(path[1].animate.set_color(OK), m.FadeIn(yes), run_time=.5)
        self.wait(.7)
        self.tell("The program starts. It may not touch the disk, so it asks the kernel.", m.FadeOut(a, b, path, no, yes), train.animate.move_to([xs[2], 1.1, 0]), run_time=.9, rest=.3)
        ask = text("what is in photos?", 3.4, .35, 25, SUN)
        self.play(m.FadeIn(ask, shift=.6 * m.RIGHT))
        self.wait(1.4)
        files = text("beach.jpg   cat.jpg", 3.4, -.35, 25, OK)
        self.tell("The kernel reads the disk and answers.", m.FadeIn(files, shift=.6 * m.LEFT))
        out = m.VGroup(box(-3.5, -1.35, 5.8, 1.9, "#0D0710"), text("$ ls photos", -6.1, -.85, 27, align="left"), text("beach.jpg   cat.jpg", -6.1, -1.38, 27, OK, align="left"), text("$", -6.1, -1.92, 27, align="left"))
        self.play(m.FadeIn(out[0]), run_time=.3)
        self.tell("The names come back to your screen, and the shell waits again.", m.FadeIn(out[1]), m.TransformFromCopy(files, out[2]), train.animate.move_to([xs[0], 1.1, 0]), run_time=1.3, rest=.2)
        self.add(out[2])
        self.play(m.FadeIn(out[3]))
        self.wait(2)


class Tree(Film):
    def construct(self):
        spots = {"/": (0, 2.75), "home": (-3.4, 1.35), "etc": (0, 1.35), "usr": (3.4, 1.35), "asha": (-3.4, -.05), "photos": (-5.2, -1.45), "notes": (-1.6, -1.45)}
        kids = [("/", "home"), ("/", "etc"), ("/", "usr"), ("home", "asha"), ("asha", "photos"), ("asha", "notes")]
        at = lambda n, up=0: np.array([spots[n][0], spots[n][1] + up, 0])
        roads = m.VGroup(*[m.Line(at(a, -.3), at(b, .3), color=self.c, stroke_width=12) for a, b in kids])
        plates = {n: sign(n, *spots[n], PALE, 30) for n in spots}
        self.play(m.FadeIn(plates["/"]))
        self.tell("Linux has one tree of folders. The top is called /", m.LaggedStart(*[m.Create(r) for r in roads], lag_ratio=.15), m.LaggedStart(*[m.FadeIn(plates[n]) for n in list(spots)[1:]], lag_ratio=.15), run_time=1.6)
        you = m.Circle(.2, color=SUN, fill_opacity=1, stroke_width=0)
        here = lambda n: at(n) + [plates[n].width / 2 + .32, 0, 0]
        you.move_to(here("photos"))
        shell = m.VGroup(box(4.7, -1.2, 4.7, 2.0, "#0D0710"))
        self.add(shell)
        self.tell("You always stand in one of them. pwd says which.", m.FadeIn(you, scale=3), m.FadeIn(q := text("$ pwd", 2.55, -.6, 27, align="left"), a := text("/home/asha/photos", 2.55, -1.1, 25, OK, align="left")))
        self.wait(.3)
        lines = [q, a]

        def go(cmd, stops, now, words):
            nonlocal lines
            self.play(*[m.FadeOut(o) for o in lines], run_time=.25)
            c, p = text("$ " + cmd, 2.55, -.6, 23, align="left"), text(now, 2.55, -1.1, 24, OK, align="left")
            self.tell(words, m.FadeIn(c), rest=.3)
            for s in stops:
                self.play(you.animate.move_to(here(s)), run_time=.65)
                self.wait(.15)
            self.play(m.FadeIn(p), run_time=.3)
            lines = [c, p]
            self.wait(1.6)
        go("cd ..", ["asha"], "/home/asha", "Two dots mean: one up.")
        go("cd ../../etc", ["home", "/", "etc"], "/etc", "You can string them together. Up, up, then down into etc.")
        go("cd /home/asha/notes", ["/", "home", "asha", "notes"], "/home/asha/notes", "Starts with / ? Then it counts from the top, wherever you stand.")
        go("cd", ["asha"], "/home/asha", "cd alone takes you home.")
        self.tell("Lost? pwd says where you are, ls says what is around you.", m.Indicate(you, color=SUN, scale_factor=1.7), rest=2.6)


class Pipe(Film):
    def construct(self):
        rows = ["asha,chai", "ravi,samosa", "zoya,chai", "omar,maggi", "lena,chai", "kabir,samosa"]
        items = [r.split(",")[1] for r in rows]
        xs = [-5.35, -1.75, 1.75, 5.2]
        y = lambda i: 1.55 - i * .56
        cmds = ["orders.csv", "cut -d, -f2", "sort", "uniq -c"]
        heads = m.VGroup(*[sign(c, x, 2.7, PALE if i == 0 else self.c, 28) for i, (c, x) in enumerate(zip(cmds, xs))])
        table = m.VGroup(*[text(r, xs[0], y(i), 28) for i, r in enumerate(rows)])
        self.play(m.FadeIn(heads[0], table))
        self.tell("What do people order most? Small programs in a row can tell.")
        pipes = m.VGroup(*[m.Line([a.get_right()[0], 2.7, 0], [b.get_left()[0], 2.7, 0], color=DIM, stroke_width=10) for a, b in zip(heads, heads[1:])])
        self.play(m.Create(pipes[0]), m.FadeIn(heads[1]))
        col = m.VGroup(*[text(t, xs[1], y(i), 28) for i, t in enumerate(items)])
        self.tell("cut keeps one column. | hands its output to the next program.", m.LaggedStart(*[m.TransformFromCopy(a, b) for a, b in zip(table, col)], lag_ratio=.2), run_time=1.8)
        order = sorted(range(6), key=lambda i: items[i])
        self.play(m.Create(pipes[1]), m.FadeIn(heads[2]), table.animate.set_opacity(.3))
        srt = m.VGroup(*[text(items[i], xs[2], y(k), 28) for k, i in enumerate(order)])
        self.tell("sort puts equal words next to each other.", m.LaggedStart(*[m.TransformFromCopy(col[i], srt[k]) for k, i in enumerate(order)], lag_ratio=.15), run_time=1.8)
        self.play(m.Create(pipes[2]), m.FadeIn(heads[3]), col.animate.set_opacity(.3))
        counts = [(w, items.count(w)) for w in sorted(set(items))]
        k, moves, res = 0, [], m.VGroup()
        for j, (w, n) in enumerate(counts):
            goal = text(f"{n} {w}", xs[3], y(j * 1.6), 34, OK if n == 3 else PALE)
            moves.append(m.TransformFromCopy(m.VGroup(*srt[k:k + n]), goal))
            k += n
            res.add(goal)
        self.tell("uniq melts equal neighbours into one, and -c counts them.", m.LaggedStart(*moves, lag_ratio=.5), run_time=2.4)
        whole = text("cut -d, -f2 orders.csv | sort | uniq -c", 0, -2.4, 34, SUN)
        self.tell("Four small steps, one line. Chai wins.", m.FadeIn(whole), rest=3)


class Rights(Film):
    def construct(self):
        x0, step = -4.05, .9
        s = "rw-r-----"
        who = ["owner", "group", "everybody"]
        cells, vals = m.VGroup(), [4, 2, 1] * 3
        cx = lambda i: x0 + i * step + (i // 3) * .45
        for i, ch in enumerate("rwxrwxrwx"):
            on = s[i] != "-"
            cells.add(m.VGroup(box(cx(i), 1.15, .78, .95, self.c if on else DEEP), text(ch if on else "-", cx(i), 1.15, 42, NIGHT if on else DIM, bold=True)))
        self.play(m.FadeIn(top := text("-" + s + "  report.txt", 0, 2.75, 38, DIM)))
        self.tell("ls -l starts every line with ten signs. Nine of them are switches.", m.LaggedStart(*[m.FadeIn(c, shift=.2 * m.DOWN) for c in cells], lag_ratio=.07))
        mids = [cx(3 * g + 1) for g in range(3)]
        self.tell("Three for the owner, three for the group, three for everybody else.", m.LaggedStart(*[m.FadeIn(text(w, x, 2.0, 27, PALE, BODY)) for w, x in zip(who, mids)], lag_ratio=.3))
        nums = m.VGroup(*[text(str(v), cx(i), .25, 32, SUN if s[i] != "-" else DIM) for i, v in enumerate(vals)])
        self.tell("Read counts 4, write counts 2, run counts 1.", m.LaggedStart(*[m.FadeIn(n) for n in nums], lag_ratio=.06))
        sums = [sum(v for v, c in zip(vals[g * 3:g * 3 + 3], s[g * 3:g * 3 + 3]) if c != "-") for g in range(3)]
        assert sums == [6, 4, 0]
        big = m.VGroup(*[text(str(n), x, -.85, 84, OK, SIGN) for n, x in zip(sums, mids)])
        self.tell("Add up the ones that are on, group by group.", m.LaggedStart(*[m.TransformFromCopy(nums[g * 3:g * 3 + 3], big[g]) for g in range(3)], lag_ratio=.4), run_time=1.8)
        self.tell("So this file is 640. Why 4, 2, 1? No two mixes give the same sum.", m.FadeIn(cmd := text("chmod 640 report.txt", 0, -2.25, 36, SUN)), rest=3)
        new = "rwxr-xr-x"
        flips = []
        for i, ch in enumerate(new):
            if (ch != "-") != (s[i] != "-"):
                flips += [cells[i][0].animate.set_fill(self.c), m.Transform(cells[i][1], text(ch, cx(i), 1.15, 42, NIGHT, bold=True)), nums[i].animate.set_color(SUN)]
        self.tell("Switch more on, and the number follows: 755, the usual one for programs.", *flips, *[m.Transform(big[g], text(str(n), mids[g], -.85, 84, OK, SIGN)) for g, n in enumerate((7, 5, 5))], m.Transform(cmd, text("chmod 755 report.txt", 0, -2.25, 36, SUN)), m.Transform(top, text("-" + new + "  report.txt", 0, 2.75, 38, DIM)), run_time=1.4, rest=3)


class Deleted(Film):
    def construct(self):
        folder = m.VGroup(sign("folder", -4.6, 2.5, PALE), box(-4.6, .9, 3.2, 2.0, DEEP))
        disk = m.VGroup(sign("disk", 4.4, 2.5, PALE), box(4.4, .9, 3.4, 2.0, DEEP))
        name = m.VGroup(box(-4.6, .9, 2.6, .7, self.c), text("plan.txt", -4.6, .9, 30, NIGHT, bold=True))
        data = m.VGroup(*[text(w, 4.4, 1.3 - i * .42, 27) for i, w in enumerate(("meet at noon", "by the mill"))])
        road = m.Arrow([-3.2, .9, 0], [2.6, .9, 0], color=self.c, stroke_width=10, buff=0)
        self.play(m.FadeIn(folder, disk))
        self.tell("A file is two things: a name in a folder, and the data on the disk.", m.FadeIn(name), m.GrowArrow(road), m.FadeIn(data))
        prog = m.VGroup(box(0, -1.55, 4.0, .85, SUN), text("a running program", 0, -1.55, 28, NIGHT, BODY, bold=True))
        hold = m.Arrow([1.3, -1.1, 0], [3.4, -.15, 0], color=SUN, stroke_width=10, buff=0)
        self.tell("A program opens the file. Now it holds the data too.", m.FadeIn(prog), m.GrowArrow(hold))
        self.tell("rm takes away the name. That is all it does.", m.FadeIn(text("$ rm plan.txt", -4.6, -.7, 28, BAD)), m.FadeOut(name, shift=.4 * m.DOWN), m.FadeOut(road), run_time=1.1)
        self.tell("Every folder says it is gone. But somebody still holds the data.", m.Indicate(data, color=SUN, scale_factor=1.12))
        fd = text("cat /proc/PID/fd/5", 0, -2.4, 32, OK)
        self.tell("Linux shows what a program holds, and you can read it from there.", m.FadeIn(fd), rest=2.6)
        self.tell("When the last holder lets go, the data goes too.", m.FadeOut(prog, hold, fd), data.animate.set_opacity(.12), run_time=1.4, rest=2.4)


class Kitchen(Film):
    def construct(self):
        xs = (-4.7, 0, 4.7)
        plates = m.VGroup(*[sign(a, x, 2.6, PALE) for a, x in zip(("cupboard", "worktop", "cook"), xs)])
        shelf = m.VGroup(box(xs[0], .75, 3.1, 2.7, DEEP), *[box(xs[0], .75 + dy, 3.1, .08, DIM) for dy in (-.45, .45)])
        table, cook = box(xs[1], -.15, 3.4, .22, DIM), m.Circle(.75, color=self.c, fill_opacity=1, stroke_width=0).move_to([xs[2], .75, 0])
        self.play(m.LaggedStart(*[m.FadeIn(p) for p in plates], lag_ratio=.2), m.FadeIn(shelf, table, cook))
        self.tell("A computer works like a kitchen.")
        goods = m.VGroup(*[m.VGroup(box(xs[0] - .8 + (i % 3) * .8, 1.62 - (i // 3) * .9, .55, .5, SUN if i == 4 else "#6B4C74")) for i in range(9)])
        names = m.VGroup(*[text(n, x, -1.35, 34, OK, SIGN) for n, x in zip(("disk", "memory", "processor"), xs)])
        self.tell("The cupboard is the disk. Everything you keep is in there.", m.LaggedStart(*[m.FadeIn(g) for g in goods], lag_ratio=.05), m.FadeIn(names[0]))
        copy = goods[4].copy()
        self.tell("What you use now is put on the worktop: that is the memory.", copy.animate.move_to([xs[1], .4, 0]).scale(1.7), m.FadeIn(names[1]), run_time=1.3)
        steps = m.VGroup(*[text(t, xs[2], .75, 30, NIGHT, SIGN) for t in ("take", "add", "stir")])
        self.tell("The cook is the processor. It does one small step after another.", m.FadeIn(names[2], steps[0]), rest=.4)
        for a_, b_ in ((0, 1), (1, 2), (2, 0), (0, 1), (1, 2), (2, 0), (0, 1), (1, 2)):
            self.play(m.FadeOut(steps[a_]), m.FadeIn(steps[b_]), run_time=.16)
        self.wait(1.4)
        self.tell("It has no idea what it is cooking. It is just very, very fast.", m.Indicate(cook, color=SUN))
        self.tell("Power off: the worktop is wiped clean. The cupboard stays full.", m.FadeOut(copy, steps[2]), cook.animate.set_opacity(.3), run_time=1.2, rest=3)


class Caretaker(Film):
    def construct(self):
        apps = ["browser", "game", "music", "camera"]
        hard = ["disk", "memory", "screen", "Wi-Fi"]
        xs = (-4.8, -1.6, 1.6, 4.8)
        top = m.VGroup(*[sign(a, x, 2.5, PALE) for a, x in zip(apps, xs)])
        low = m.VGroup(*[m.VGroup(box(x, -1.9, 2.3, .8, DEEP), text(h, x, -1.9, 30, PALE, SIGN)) for h, x in zip(hard, xs)])
        self.play(m.FadeIn(top, low))
        wild = m.VGroup(*[m.Line([a, 2.15, 0], [b, -1.45, 0], color=BAD, stroke_width=7) for i, a in enumerate(xs) for j, b in enumerate(xs) if (i + 2 * j) % 3 != 1])
        self.tell("Every program wants everything, all at the same time.", m.LaggedStart(*[m.Create(w) for w in wild], lag_ratio=.06), run_time=1.6)
        desk = m.VGroup(box(0, .3, 12.4, 1.0, self.c), text("operating system", 0, .3, 44, NIGHT, SIGN))
        self.tell("So one program stands in between, and holds all the keys.", m.FadeOut(wild), m.FadeIn(desk), run_time=1.1)
        ask = text("please save this photo", xs[3], 1.4, 24, SUN, BODY)
        self.tell("The others have to ask. The camera says: please save this photo.", m.FadeIn(ask, shift=.3 * m.DOWN), rest=1)
        dot = m.Circle(.16, color=SUN, fill_opacity=1, stroke_width=0).move_to([xs[3], .95, 0])
        self.play(m.FadeIn(dot))
        self.play(dot.animate.move_to([xs[0], .95, 0]), run_time=1)
        self.play(dot.animate.move_to([xs[0], -1.35, 0]), low[0][0].animate.set_fill(OK), low[0][1].animate.set_color(NIGHT), run_time=.8)
        self.wait(1.4)
        self.tell("And when one program falls over, the others don't even notice.", m.FadeOut(ask, dot), m.Rotate(top[1], -.35), top[1].animate.set_opacity(.35), run_time=1)
        self.tell("Windows, macOS, Android and Linux all do this job.", rest=3)


class Hobby(Film):
    def construct(self):
        p = photo("linus", -4.9, .75, 3.6, "Linus Torvalds")
        self.play(m.FadeIn(p, shift=.3 * m.UP))
        self.tell("Helsinki, 1991. A student writes a small system for himself.", m.FadeIn(core := m.VGroup(box(.2, 1.0, 1.5, 1.0, self.c), text("Linux", .2, 1.0, 34, NIGHT, SIGN))))
        r_ = np.random.default_rng(5)
        spots = [(x, y) for x in np.arange(-1.9, 6.8, .62) for y in np.arange(-1.9, 3.3, .62) if abs(x - .2) > 1.0 or abs(y - 1.0) > .75]
        r_.shuffle(spots)
        dots = m.VGroup(*[m.Circle(.13, color=PALE, fill_opacity=1, stroke_width=0).move_to([x, y, 0]) for x, y in spots])
        self.tell("He puts it on the internet, with the whole recipe, for free.", m.LaggedStart(*[m.FadeIn(d) for d in dots[:9]], lag_ratio=.25), run_time=1.6)
        self.tell("Strangers repair it, and send their changes back. Then more strangers.", m.LaggedStart(*[m.FadeIn(d) for d in dots[9:]], lag_ratio=.03), run_time=2.6)
        where = m.VGroup(*[m.VGroup(box(2.6, 2.4 - i * 1.15, 6.4, .85, DEEP), text(t, 2.6, 2.4 - i * 1.15, 32, PALE, SIGN)) for i, t in enumerate(("most phones: Android", "most of the web's servers", "the 500 fastest computers", "a helicopter on Mars"))])
        self.tell("Today it is nearly everywhere.", m.FadeOut(dots, core), m.LaggedStart(*[m.FadeIn(w, shift=.3 * m.RIGHT) for w in where], lag_ratio=.45), run_time=2.6, rest=1.6)
        self.tell("It began with somebody who wanted to know how it works.", where[3][0].animate.set_fill(self.c), where[3][1].animate.set_color(NIGHT), rest=3)


class Vanish(Film):
    def construct(self):
        n, X, Y = 60, lambda i: -6.1 + (i % 12) * .72, lambda i: 2.7 - (i // 12) * .92
        files = m.VGroup(*[page_(X(i), Y(i), .5, .66, PALE, 2) for i in range(n)])
        self.play(m.LaggedStart(*[m.FadeIn(f) for f in files], lag_ratio=.01), run_time=1.2)
        self.tell("Pixar, 1998. Years of work on one film, all in one folder.", m.FadeIn(sign("the film", 4.6, 2.6, self.c)))
        cmd = text("$ rm -r ...", 4.6, 1.5, 38, BAD)
        self.tell("Somebody types a delete command, in the wrong place.", m.FadeIn(cmd))
        order = np.random.default_rng(3).permutation(n)
        gone, left = order[:54], order[54:]
        self.tell("The files begin to disappear.", m.LaggedStart(*[m.FadeOut(files[i], scale=.3) for i in gone], lag_ratio=.05), run_time=4.2, rest=.8)
        self.tell("Within minutes, nine tenths of the film are gone.", m.FadeIn(text("90% gone", 4.6, .4, 54, BAD, SIGN)))
        self.tell("The backups? They had stopped working weeks ago. Nobody had checked.", m.FadeIn(b := text("backup: failed", 4.6, -.6, 34, DIM)))
        home = m.VGroup(box(-2.2, -2.2, 3.6, .8, OK), text("a copy at home", -2.2, -2.2, 34, NIGHT, SIGN))
        self.tell("But one colleague had been working from home, with a copy.", m.FadeIn(home, shift=.4 * m.UP))
        self.tell("That copy saved the film.", m.LaggedStart(*[m.FadeIn(files[i]) for i in gone], lag_ratio=.02), run_time=2, rest=1.6)
        self.tell("rm asks no questions. And a backup nobody has tested is only a hope.", rest=3)


# ---------------------------------------------------------------- Codes line
class Base64(Film):
    line = "codes"

    def construct(self):
        word = b"Tea"
        table = ABC.upper() + ABC + "0123456789+/"
        said = base64.b64encode(word).decode()
        X = lambda i, per: -5.75 + i * .46 + (i // per) * (.5 if per == 8 else .333)
        mid = lambda k, per: (X(k * per, per) + X(k * per + per - 1, per)) / 2
        bits = "".join(f"{c:08b}" for c in word)
        frame = lambda k, per, col: m.Rectangle(width=per * .46 + .06, height=.8, color=col, stroke_width=5).move_to([mid(k, per), 1.0, 0])
        letters = m.VGroup(*[text(chr(c), mid(k, 8), 2.7, 60, PALE, SIGN) for k, c in enumerate(word)])
        self.play(m.LaggedStart(*[m.FadeIn(a) for a in letters], lag_ratio=.25))
        nums = m.VGroup(*[text(str(c), mid(k, 8), 1.95, 28, DIM) for k, c in enumerate(word)])
        self.tell("To a computer, letters are numbers. T is 84.", m.FadeIn(nums))
        row = m.VGroup(*[text(b, X(i, 8), 1.0, 34) for i, b in enumerate(bits)])
        f8 = m.VGroup(*[frame(k, 8, DIM) for k in range(3)])
        self.tell("And numbers are switches, eight for each letter.", m.LaggedStart(*[m.FadeIn(b, shift=.2 * m.DOWN) for b in row], lag_ratio=.04), m.Create(f8), run_time=1.6)
        self.tell("Base64 leaves the switches alone and only moves the fences: every six.", m.FadeOut(f8), *[b.animate.shift([X(i, 6) - X(i, 8), 0, 0]) for i, b in enumerate(row)], run_time=1.3, rest=.1)
        f6 = m.VGroup(*[frame(k, 6, self.c) for k in range(4)])
        self.play(m.LaggedStart(*[m.Create(f) for f in f6], lag_ratio=.25))
        self.wait(1.4)
        vals = [int(bits[i:i + 6], 2) for i in range(0, 24, 6)]
        assert "".join(table[v] for v in vals) == said
        n6 = m.VGroup(*[text(str(v), mid(k, 6), .2, 30, SUN) for k, v in enumerate(vals)])
        self.tell("Six switches count from 0 to 63, so 64 harmless signs are enough.", m.LaggedStart(*[m.FadeIn(n) for n in n6], lag_ratio=.2))
        grid = m.VGroup(*[text(c, -5.75 + (i % 32) * .371, -1.75 - (i // 32) * .5, 24, DIM) for i, c in enumerate(table)])
        self.tell("Look each number up in the list.", m.FadeIn(grid), rest=.3)
        out = m.VGroup(*[text(table[v], mid(k, 6), -.7, 60, OK, SIGN) for k, v in enumerate(vals)])
        for k, v in enumerate(vals):
            self.play(grid[v].animate.set_color(SUN).scale(1.5), run_time=.3)
            self.play(m.TransformFromCopy(grid[v], out[k]), run_time=.6)
        self.wait(.6)
        self.tell(f"Tea became {said}. No key was used, so anybody can walk back.", m.FadeOut(grid), m.FadeIn(text(f"echo {said} | base64 -d", 0, -2.1, 34, SUN)), rest=3)


class Caesar(Film):
    line = "codes"

    def construct(self):
        k, note = 3, "meet me here at three"
        up, low, W = 1.9, .95, .47
        x = lambda i: (i - 12.5) * W
        top = m.VGroup(*[text(c, x(i), up, 30) for i, c in enumerate(ABC)])
        rail = m.VGroup(box(0, up, 26 * W + .2, .7, DEEP), top)
        ghost = m.VGroup(*[text(ABC[i % 26], x(i), low, 30, NIGHT, bold=True) for i in range(26 + k)])
        train = m.VGroup(box((k) * W / 2, low, (26 + k) * W + .1, .7, self.c), ghost)
        window = m.VGroup(box(-7.9, low, 3.35, .8, NIGHT), box(7.9, low, 3.35, .8, NIGHT))
        self.add(train, window, rail)
        self.tell("Two alphabets, like two trains side by side.")
        self.tell("Move the lower one three places. That number is the key.", train.animate.shift([-k * W, 0, 0]), run_time=1.6)
        word, code = "meet", "".join(ABC[(ABC.index(c) + k) % 26] for c in "meet")
        a = m.VGroup(*[text(c, -1.2 + i * .8, -.4, 54, PALE, SIGN) for i, c in enumerate(word)])
        self.play(m.FadeIn(a))
        said = "Read down: every letter gets a new one."
        self.tell(said, rest=.1)
        b = m.VGroup(*[text(c, -1.2 + i * .8, -1.45, 54, self.c, SIGN) for i, c in enumerate(code)])
        for i, c in enumerate(word):
            ring = m.Rectangle(width=.46, height=1.75, color=SUN, stroke_width=6).move_to([x(ABC.index(c)), (up + low) / 2, 0])
            self.play(m.Create(ring), a[i].animate.set_color(SUN), run_time=.35)
            self.play(m.FadeIn(b[i], shift=.4 * m.DOWN), run_time=.3)
            self.play(m.FadeOut(ring), run_time=.2)
        self.wait(1)
        whole = "".join(ABC[(ABC.index(c) + k) % 26] if c in ABC else c for c in note)
        self.tell("Somebody catches a longer message, and doesn't know the key.", m.FadeOut(a, b, train, rail, window), m.FadeIn(big := text(whole, 0, 2.6, 46, self.c)))
        count = [whole.count(c) for c in ABC]
        base = -2.2
        bars = m.VGroup(*[box(x(i), base + n * .27, .34, max(n * .54, .02), DIM) for i, n in enumerate(count)])
        names = m.VGroup(*[text(c, x(i), base - .3, 25, DIM) for i, c in enumerate(ABC)])
        self.tell("So they count. Which letter comes most often?", m.FadeIn(names), m.LaggedStart(*[m.GrowFromEdge(b, m.DOWN) for b in bars], lag_ratio=.04), run_time=1.6)
        best = int(np.argmax(count))
        assert ABC[best] == ABC[(4 + k) % 26] and sorted(count)[-2] < count[best]
        self.tell("In English, e is the busiest letter. Here it is h.", bars[best].animate.set_fill(SUN), names[best].animate.set_color(SUN))
        self.tell("From e to h is three steps. The key is out.", m.Transform(big, text(note, 0, 2.6, 46, OK)), run_time=1.2, rest=3)


class Pad(Film):
    line = "codes"

    def construct(self):
        a, key, b = "10110100", "01101110", "11010010"
        xor = lambda p, q: "".join(str(int(i != j)) for i, j in zip(p, q))
        X = lambda i, x0: x0 + i * .52
        row = lambda s, x0, y, col: m.VGroup(*[text(c, X(i, x0), y, 40, col, bold=True) for i, c in enumerate(s)])
        label = lambda s, x, y: text(s, x, y, 26, DIM, BODY, align="right")
        x0 = -3.0
        msg, k1, out = row(a, x0, 2.5, PALE), row(key, x0, 1.7, SUN), row(xor(a, key), x0, .7, self.c)
        self.play(m.FadeIn(msg, label("message", x0 - .5, 2.5)))
        self.tell("A message in switches, and a key: random switches, just as many.", m.FadeIn(k1, l1 := label("key", x0 - .5, 1.7)))
        rule = m.VGroup(text("same: 0", 3.0, 2.5, 32, DIM, align="left"), text("different: 1", 3.0, 1.9, 32, DIM, align="left"))
        self.tell("XOR asks one question per column: are the two different?", m.FadeIn(rule), rest=.4)
        self.play(m.FadeIn(label("locked", x0 - .5, .7)), m.LaggedStart(*[m.TransformFromCopy(m.VGroup(msg[i], k1[i]), out[i]) for i in range(8)], lag_ratio=.3), run_time=2.4)
        assert xor(xor(a, key), key) == a
        self.tell("Do it again with the same key, and the message is back.", m.Indicate(k1, color=SUN), m.Indicate(msg, color=OK))
        self.tell("With a random key, used one time, nobody can ever break this.", rest=2)
        k2 = row(key, x0, -.35, SUN)
        out2 = row(xor(b, key), x0, -1.15, self.c)
        self.tell("Now the mistake: a second message with the same key.", m.FadeOut(rule), m.TransformFromCopy(k1, k2), m.FadeIn(out2, l2 := label("same key", x0 - .5, -.35), label("locked too", x0 - .5, -1.15)))
        both = xor(xor(a, key), xor(b, key))
        assert both == xor(a, b)
        res = row(both, 2.3, -.2, OK)
        self.tell("Mix the two locked ones with each other. The key falls out.", m.TransformFromCopy(m.VGroup(*out, *out2), res), m.FadeOut(k1, k2, l1, l2), run_time=1.6)
        self.tell("What is left is one message on top of the other. Guess one, read both.", m.FadeIn(text("message 1 and 2, no key", 4.1, -.95, 26, DIM, BODY)), rest=3)


class Hash(Film):
    line = "codes"

    def construct(self):
        h = lambda s: hashlib.sha256(s.encode()).hexdigest()[:20]
        funnel = m.VGroup(m.Polygon([-2.2, 2.6, 0], [.2, 1.7, 0], [.2, .5, 0], [-2.2, -.4, 0], color=self.c, fill_opacity=1, stroke_width=0), text("SHA-256", -1.0, 1.1, 30, NIGHT, SIGN))
        self.play(m.FadeIn(funnel))
        a, b = text("kite", -4.6, 1.9, 42), text("Kite", -4.6, .3, 42)
        ha, hb = text(h("kite"), .7, 1.6, 34, OK, align="left"), text(h("Kite"), .7, .6, 34, OK, align="left")
        self.tell("A hash turns any text into a fingerprint of fixed length.", m.FadeIn(a), rest=.2)
        self.play(m.TransformFromCopy(a, ha), run_time=1)
        self.wait(1)
        self.tell("Change one letter, and everything changes.", m.FadeIn(b), rest=.1)
        self.play(m.TransformFromCopy(b, hb), run_time=1)
        self.play(m.LaggedStart(*[m.Indicate(c, color=SUN) for c, p, q in zip(hb, h("Kite"), h("kite")) if p != q], lag_ratio=.05), run_time=1.4)
        self.tell("There is no way back through the machine. Not even with a key.", m.Wiggle(funnel))
        self.play(m.FadeOut(funnel, a, b, ha, hb))
        people = [("asha", "kite"), ("ravi", "river"), ("kabir", "kite")]
        cols = m.VGroup(*[m.VGroup(text(n, -5.9, 2.3 - i * .8, 34, align="left"), text(h(p), -2.6, 2.3 - i * .8, 34, OK, align="left")) for i, (n, p) in enumerate(people)])
        self.tell("Websites keep hashes, not passwords. Look at this stolen list.", m.LaggedStart(*[m.FadeIn(c) for c in cols], lag_ratio=.3))
        self.tell("Two are the same. So those two have the same password.", cols[0].animate.set_color(SUN), cols[2].animate.set_color(SUN))
        salts = ["x7Qp", "m2Zt", "9kLw"]
        salted = m.VGroup(*[m.VGroup(text(n, -5.9, -.6 - i * .8, 34, align="left"), text(s, -4.0, -.6 - i * .8, 34, self.c, align="left"), text(h(s + p), -2.6, -.6 - i * .8, 34, OK, align="left")) for i, ((n, p), s) in enumerate(zip(people, salts))])
        self.tell("The cure is salt: a few random letters for each person, mixed in first.", m.LaggedStart(*[m.FadeIn(c) for c in salted], lag_ratio=.3))
        self.tell("Same password, different fingerprints. The list tells nothing now.", rest=3)


class Courier(Film):
    line = "codes"

    def construct(self):
        p = photo("osama", -5.2, 1.0, 3.1)
        house = m.VGroup(sign("the house", -1.9, 2.7, PALE), box(-1.9, 1.2, 2.3, 1.9, DEEP))
        cafe = m.VGroup(sign("internet café", 4.9, 2.7, PALE), box(4.9, 1.2, 2.6, 1.9, DEEP))
        self.play(m.FadeIn(p, house))
        no = m.VGroup(text("no phone", -1.9, 1.55, 27, BAD, BODY), text("no internet", -1.9, .95, 27, BAD, BODY))
        self.tell("Half the world is listening for him. There is nothing to hear.", m.FadeIn(no))
        note = page_(-1.9, 1.2, .8, 1.05)
        self.tell("He types his emails on a computer that is connected to nothing.", m.FadeOut(no), m.FadeIn(note))
        stick = m.VGroup(box(-1.9, -.35, 1.0, .42, self.c), box(-1.27, -.35, .28, .28, PALE))
        self.tell("Then he saves them on a USB stick.", m.FadeIn(stick), note.animate.scale(.25).move_to([-1.9, -.35, 0]).set_opacity(0), run_time=1)
        road = m.DashedLine([-1.9, -.95, 0], [4.9, -.95, 0], color=DIM, stroke_width=6)
        self.tell("A courier carries it to an internet café, far away.", m.Create(road), m.FadeIn(cafe), run_time=.8, rest=.1)
        self.play(stick.animate.shift([6.6, 0, 0]), run_time=2.2)
        self.tell("He pastes the text into an email, and sends it from there.", m.LaggedStart(*[m.ShowPassingFlash(m.Circle(r, color=self.c, stroke_width=8).move_to([4.9, 1.2, 0]), time_width=1) for r in (.4, .7, 1.0)], lag_ratio=.3), run_time=1.6)
        self.tell("The answers come home the same way. For years, nobody notices.", stick.animate.shift([-6.6, 0, 0]), run_time=2.2)
        eye = m.VGroup(m.Circle(.75, color=SUN, stroke_width=9).move_to([1.5, -.35, 0]), m.Line([2.05, -.9, 0], [2.6, -1.45, 0], color=SUN, stroke_width=14))
        self.tell("But the courier is a person. And a person can be followed.", stick.animate.shift([3.4, 0, 0]), m.FadeIn(eye), run_time=1.6)
        self.tell("In 2011 he led them to the house.", stick.animate.shift([-3.4, 0, 0]), eye.animate.shift([-3.4, 0, 0]), run_time=1.8, rest=2.6)


class Drafts(Film):
    line = "codes"

    def construct(self):
        a, b = photo("petraeus", -5.2, 1.05, 3.0), photo("broadwell", 5.2, 1.05, 3.0)
        self.play(m.FadeIn(a, b))
        wire = m.Line([-3.8, 1.0, 0], [3.8, 1.0, 0], color=DIM, stroke_width=7)
        ear = m.VGroup(m.Circle(.42, color=SUN, stroke_width=8).move_to([0, 1.75, 0]), text("listening", 0, 2.6, 26, SUN, BODY))
        mail = page_(-3.3, 1.0, .7, .9)
        self.tell("Normally, an email travels. And on its way it can be caught.", m.Create(wire), m.FadeIn(ear, mail), rest=.1)
        self.play(mail.animate.move_to([0, 1.0, 0]), run_time=1)
        self.play(m.Indicate(ear[0], color=BAD), mail[0].animate.set_fill(BAD), run_time=.7)
        self.wait(.8)
        acc = m.VGroup(box(0, .75, 4.0, 2.5, DEEP), sign("one shared account", 0, 2.35, self.c, 28), text("Drafts", 0, 1.55, 34, PALE, SIGN))
        self.tell("So these two shared one account, and never pressed Send.", m.FadeOut(wire, ear, mail), m.FadeIn(acc))
        d = page_(-3.0, .45, .75, 1.0)
        self.tell("One writes a draft, and leaves it there.", m.FadeIn(d), rest=.1)
        self.play(d.animate.move_to([0, .45, 0]), run_time=.9)
        self.wait(.7)
        self.tell("The other logs in to the same account, and reads it.", d.animate(rate_func=m.there_and_back).scale(1.35), run_time=1.2)
        self.tell("Nothing was ever sent. So there was nothing to catch.", rest=1.8)
        srv = m.VGroup(box(0, -1.75, 7.6, .85, PALE), text("the provider's computer kept it all", 0, -1.75, 28, NIGHT, BODY, bold=True))
        self.tell("But a draft has to lie somewhere.", m.FadeIn(srv, shift=.3 * m.UP), m.GrowArrow(m.Arrow([0, -.15, 0], [0, -1.25, 0], color=SUN, stroke_width=9, buff=0)))
        self.tell("Once the FBI knew the account, it could read everything.", srv[0].animate.set_fill(SUN), rest=3)


class Queen(Film):
    line = "codes"

    def construct(self):
        p = photo("mary", -5.1, .95, 3.3, "Mary, Queen of Scots")
        self.play(m.FadeIn(p))
        barrel = lambda x, y: m.VGroup(box(x, y, 1.15, 1.35, "#9A5B2A"), *[box(x, y + dy, 1.25, .1, "#3A2030") for dy in (-.4, .4)])
        k = barrel(-2.2, .6)
        self.tell("1586. A queen in prison writes in code, and hides it in beer barrels.", m.FadeIn(k))
        man = m.VGroup(sign("Walsingham's man", 1.9, 2.6, self.c, 28), box(1.9, .7, 4.4, 2.9, DEEP))
        self.tell("But the beer man works for her enemy.", m.FadeIn(man), k.animate.move_to([.4, .6, 0]), run_time=1.2)
        code = "phhw ph khuh dw wkuhh"
        letters = "".join(c for c in code if c != " ")
        best = sorted(set(letters), key=lambda c: (-letters.count(c), c))[:5]
        counts = m.VGroup(*[m.VGroup(box(.9 + i * .5, -.2 + letters.count(c) * .11, .34, letters.count(c) * .22, SUN if i == 0 else DIM), text(c, .9 + i * .5, -.45, 24)) for i, c in enumerate(best)])
        self.tell("Every letter is opened. He counts the signs, and reads them.", m.FadeOut(k), m.FadeIn(text("copied, counted, read", 1.9, 1.75, 27, PALE, BODY)), m.LaggedStart(*[m.FadeIn(c) for c in counts], lag_ratio=.2), run_time=1.6)
        self.tell("Then it is sealed again, and sent on. Nobody suspects anything.", rest=1.4)
        note = m.ImageMobject(str(Path(os.environ["MTS_SRC"]) / "photos/film/postscript.jpg")).scale_to_fit_height(4.3).move_to([2.6, .75, 0])
        self.tell("Once he adds a few lines of his own, in her code: who are the men?", m.FadeOut(man, counts, *[o for o in self.mobjects if o not in (p, self.told) and o is not man and o is not counts]), m.FadeIn(box(2.6, .75, note.width + .16, 4.46, PALE), note))
        self.tell("This is that note. It still exists.", rest=2.4)
        self.tell("She trusted her code, so she wrote everything down. It cost her life.", rest=3)


# ---------------------------------------------------------------- Files line
class Magic(Film):
    line = "files"

    def construct(self):
        kinds = [("holiday.txt", "89 50 4e 47", ". P N G", "a picture"), ("invoice.pdf", "7f 45 4c 46", ". E L F", "a program"), ("poem.mp3", "1f 8b 08 00", ". . . .", "squeezed with gzip")]
        xs = [-4.4, 0, 4.4]
        cards = m.VGroup()
        for (name, *_), x in zip(kinds, xs):
            cards.add(m.VGroup(box(x, .55, 3.5, 3.5, DEEP), box(x, 1.95, 3.5, .7, PALE), text(name, x, 1.95, 29, NIGHT, bold=True)))
        self.play(m.LaggedStart(*[m.FadeIn(c, shift=.3 * m.UP) for c in cards], lag_ratio=.2))
        self.tell("Three files. The names say: a text, a PDF, a song.")
        self.tell("But a name is only a sticker. Anybody can write a new one.", *[m.Wiggle(c[2]) for c in cards])
        hexes = m.VGroup(*[text(k[1], x, .9, 30, SUN) for k, x in zip(kinds, xs)])
        self.tell("So look inside, at the very first bytes.", m.LaggedStart(*[m.FadeIn(h) for h in hexes], lag_ratio=.3))
        asc = m.VGroup(*[text(k[2], x, .3, 30, DIM) for k, x in zip(kinds, xs)])
        self.tell("Most kinds of file start with their own mark, the magic bytes.", m.FadeIn(asc))
        real = m.VGroup(*[sign(k[3], x, -.6, self.c, 28) for k, x in zip(kinds, xs)])
        self.tell("The file command reads that mark, not the sticker.", m.LaggedStart(*[m.FadeIn(r, scale=1.4) for r in real], lag_ratio=.35), m.FadeIn(text("$ file *", 0, -2.0, 36, SUN)), run_time=1.6, rest=3)


class Clocks(Film):
    line = "files"

    def construct(self):
        X = lambda minute: -5.7 + minute * .31
        def rail(y, name, events, col):
            g = m.VGroup(m.Line([X(0), y, 0], [X(35), y, 0], color=col, stroke_width=12))
            for t, w in events:
                g.add(m.Circle(.17, color=PALE, fill_opacity=1, stroke_width=0).move_to([X(t), y, 0]), text(f"14:{t:02}", X(t), y - .42, 24), text(w, X(t), y + .42, 24, PALE, BODY))
            return g
        lib = rail(1.6, "library", [(6, "bell"), (19, "side door opens")], self.c)
        gate = rail(-1.0, "gate", [(11, "bell"), (20, "bicycle out"), (26, "bicycle in")], SUN)
        self.play(m.FadeIn(sign("library clock", -5.3, 2.75, self.c, 26), sign("gate clock", -5.45, .15, SUN, 26)))
        self.tell("Two machines wrote down the same afternoon.", m.FadeIn(lib), m.FadeIn(gate))
        bells = m.DashedLine([X(6), .95, 0], [X(11), -.35, 0], color=PALE, stroke_width=5)
        self.tell("Both heard one bell, but at different times. Their clocks disagree.", m.Create(bells))
        self.tell("There was only one bell. So slide them until the bells meet.", lib.animate.shift([X(11) - X(6), 0, 0]), m.Transform(bells, m.DashedLine([X(11), .95, 0], [X(11), -.35, 0], color=PALE, stroke_width=5)), run_time=2)
        self.play(m.FadeIn(text("library + 5 minutes", 3.4, 2.75, 30, OK)))
        down = m.DashedLine([X(24), .95, 0], [X(24), -1.7, 0], color=OK, stroke_width=6)
        self.tell("Now ask again: when the side door opened, where was the bicycle?", m.Create(down))
        self.tell("14:19 there is 14:24 here. The bicycle was out.", m.FadeIn(text("14:24", X(24), -1.95, 32, OK, bold=True)), m.Indicate(gate[4:7], color=OK), rest=3)


class Floppy(Film):
    line = "files"

    def construct(self):
        p = photo("floppy", -5.0, .9, 3.3)
        self.play(m.FadeIn(p))
        self.tell("A murderer asks the police: can you trace a floppy disk?", m.FadeIn(q := text("“Be honest.”", 1.6, 2.4, 44, PALE, SIGN)))
        self.tell("They answer with an advertisement in the paper: it will be OK.", m.FadeIn(ad := m.VGroup(box(1.6, 1.2, 5.6, .9, PALE), text("Rex, it will be OK", 1.6, 1.2, 32, NIGHT, BODY, bold=True))))
        self.tell("So he sends one. On it is a single, harmless text.", m.FadeOut(q, ad), m.FadeIn(a := m.VGroup(page_(-.8, 1.3, 1.5, 1.9), text("Test A", -.8, -.05, 26))))
        ghost = m.VGroup(page_(3.4, 1.3, 1.5, 1.9, "#6B4C74"), text("deleted", 3.4, -.05, 26, BAD))
        self.tell("But a deleted file doesn't disappear. Its remains are still there.", m.FadeIn(ghost))
        notes = m.VGroup(box(1.55, -1.5, 9.0, 1.5, DEEP), text("saved at:  Christ Lutheran Church", -2.6, -1.2, 28, SUN, align="left"), text("saved by:  Dennis", -2.6, -1.8, 28, SUN, align="left"))
        self.tell("And with it the notes that the program had written along.", m.FadeIn(notes))
        self.tell("One web search later the police have a name.", m.Indicate(notes[2], color=OK, scale_factor=1.1))
        self.tell("Thirty-one years of hiding, ended by two lines he never saw.", rest=3)


class Cents(Film):
    line = "files"

    def construct(self):
        p = photo("stoll", -5.1, .95, 3.3, "Clifford Stoll")
        self.play(m.FadeIn(p))
        a = m.VGroup(box(1.6, 2.45, 7.0, .62, DIM), text("computer time used", -1.7, 2.45, 27, NIGHT, BODY, "left", True))
        b = m.VGroup(box(1.4, 1.65, 6.6, .62, DIM), text("computer time paid for", -1.7, 1.65, 27, NIGHT, BODY, "left", True))
        self.tell("1986. Two programs add up the same bills. They should agree.", m.FadeIn(a, b))
        self.tell("They don't. 75 cents are missing.", m.FadeIn(d := text("75 cents", 4.9, .75, 40, SUN, SIGN, "center")))
        self.tell("Most people would shrug. He looks, and finds nine seconds.", m.FadeIn(n := text("9 seconds, paid by nobody", -1.9, .75, 28, OK, BODY, "left")))
        paper = m.VGroup(box(1.3, -.9, 6.8, 2.2, PALE))
        self.tell("Somebody is inside. So he lets a printer write down every key.", m.FadeOut(a, b, d, n), m.FadeIn(paper.shift([0, 1.6, 0])), rest=.1)
        for i, t in enumerate(("> who is logged in?", "> search: nuclear", "> copy the file", "> bye")):
            self.play(m.FadeIn(text(t, -1.8, 1.45 - i * .5, 27, NIGHT, align="left")), run_time=.45)
        self.wait(1.2)
        way = m.VGroup(*[sign(c, x, -1.75, PALE if i < 2 else self.c, 27) for i, (c, x) in enumerate((("Berkeley", -4.6), ("Virginia", -.7), ("Hanover", 2.9), ("KGB", 5.7)))])
        rails = m.VGroup(*[m.Line([u.get_right()[0], -1.75, 0], [v.get_left()[0], -1.75, 0], color=self.c, stroke_width=9) for u, v in zip(way, way[1:])])
        self.tell("Time by time, he compares his notes with the phone companies'.", m.FadeIn(way[0]), m.LaggedStart(*[m.AnimationGroup(m.Create(l), m.FadeIn(w)) for l, w in zip(rails, way[1:])], lag_ratio=.8), run_time=3)
        self.tell("At the end of the line sits a spy. All because of 75 cents.", rest=3)


# ---------------------------------------------------------------- Web line
class Trip(Film):
    line = "web"

    def construct(self):
        me, srv = m.VGroup(sign("your browser", -5.1, 2.7, PALE), box(-5.1, .5, 2.9, 3.4, DEEP)), m.VGroup(sign("the server", 5.1, 2.7, PALE), box(5.1, .5, 2.9, 3.4, DEEP))
        rails = m.VGroup(m.Line([-3.6, 1.3, 0], [3.6, 1.3, 0], color=self.c, stroke_width=10), m.Line([-3.6, -.5, 0], [3.6, -.5, 0], color=self.c, stroke_width=10))
        self.play(m.FadeIn(me, srv), m.Create(rails))
        addr = text("/menu?dish=chai", -5.1, 1.3, 20, SUN)
        self.tell("You ask for a page. Your browser turns that into a few lines of text.", m.FadeIn(addr))
        def letter(lines, y, col):
            g = m.VGroup(box(0, y, 4.3, .4 + .4 * len(lines), PALE))
            for i, t in enumerate(lines):
                g.add(text(t, -1.95, y + (len(lines) - 1) * .2 - i * .4, 22, NIGHT if i else col, align="left", bold=i == 0))
            return g
        req = letter(["GET /menu?dish=chai", "Host: canteen", "Cookie: id=81f3"], 1.3, "#1848A8")
        req.move_to([-3.4, 1.3, 0]).set_opacity(0)
        self.play(req.animate.set_opacity(1).move_to([0, 1.3, 0]), run_time=1.2)
        self.tell("That is the request. Every word in it was written on your side.", rest=2)
        self.play(req.animate.move_to([3.6, 1.3, 0]).set_opacity(0), run_time=.9)
        work = m.VGroup(text("reads files", 5.1, .9, 25, SUN, BODY), text("asks the", 5.1, .4, 25, SUN, BODY), text("database", 5.1, .05, 25, SUN, BODY))
        self.tell("The server runs its program. You never see that part.", m.LaggedStart(*[m.FadeIn(w) for w in work], lag_ratio=.4))
        res = letter(["200 OK", "Set-Cookie: id=81f3", "<h1>Chai, 10</h1>"], -.5, "#0B7A5F")
        res.move_to([3.4, -.5, 0]).set_opacity(0)
        self.play(res.animate.set_opacity(1).move_to([0, -.5, 0]), run_time=1.2)
        self.tell("Back comes the response: a number, some notes, and the page as text.", rest=2)
        self.play(res.animate.move_to([-3.6, -.5, 0]).set_opacity(0), m.FadeOut(addr), run_time=.9)
        self.tell("Your browser draws it.", m.FadeIn(text("Chai, 10", -5.1, .9, 46, PALE, SIGN)))
        self.tell("Remember this: what is on your side, you can read and change.", m.Create(m.Rectangle(width=3.1, height=4.9, color=SUN, stroke_width=7).move_to([-5.1, .95, 0])), rest=3)


class Quote(Film):
    line = "web"

    def construct(self):
        import sqlite3
        db = sqlite3.connect(":memory:")
        db.execute("CREATE TABLE dishes (name, hidden)")
        db.executemany("INSERT INTO dishes VALUES (?,?)", menu := [("chai", 0), ("samosa", 0), ("secret cake", 1)])
        size, y = 34, 1.3
        def ask(q):
            parts = [("WHERE name = '", PALE), (q, SUN), ("' AND hidden = 0", PALE)]
            whole = text("".join(p for p, _ in parts).replace(" ", "\u00a0"), -6.2, y, size, align="left")
            i = 0
            for p, col in parts:
                n = len(p.replace(" ", ""))
                whole[i:i + n].set_color(col) if n else None
                i += n
            rows = [r[0] for r in db.execute("SELECT name FROM dishes WHERE name = '" + q + "' AND hidden = 0")]
            return whole, rows
        head = text("SELECT name FROM dishes", -6.2, 2.05, size, align="left")
        plates = m.VGroup(*[m.VGroup(box(-3.9 + i * 3.9, -.75, 3.5, .85, DEEP), text(n, -3.9 + i * 3.9, -.75, 30, DIM)) for i, (n, _) in enumerate(menu)])
        def light(rows):
            return [a for p, (n, _) in zip(plates, menu) for a in (p[0].animate.set_fill(OK if n in rows else DEEP), p[1].animate.set_color(NIGHT if n in rows else DIM))]
        now, rows = ask("chai")
        self.play(m.FadeIn(sign("your text", 5.2, 2.75, SUN, 26), plates))
        self.tell("A website asks its database a question, with your word glued into it.", m.FadeIn(head, now))
        self.tell("chai: one dish fits.", *light(rows))
        nxt, _ = ask("x")
        bad = text("WHERE name = 'x'' AND hidden = 0".replace(" ", "\u00a0"), -6.2, y, size, align="left")
        bad[11:13].set_color(SUN)
        self.tell("Now type an extra quote. The database gets lost, and complains.", m.FadeOut(now), m.FadeIn(bad), *light([]), rest=.3)
        err = text("database error", 0, .35, 32, BAD)
        self.play(m.FadeIn(err))
        self.wait(1.6)
        evil, rows = ask("' OR 1=1 --")
        assert len(rows) == 3
        self.tell("That error is a clue: your quote closed theirs.", rest=1.2)
        self.play(m.FadeOut(bad, err), m.FadeIn(evil))
        self.tell("So close it on purpose, and add: or one is one. Always true.", rest=1.6)
        tail = evil[-len("'ANDhidden=0"):]
        self.tell("Two dashes turn the rest into a comment. The check is gone.", tail.animate.set_opacity(.25))
        self.tell("Every dish fits now, the secret one too.", *light(rows), rest=2)
        cure = text("WHERE name = ?".replace(" ", "\u00a0"), -6.2, y, size, OK, align="left")
        self.tell("The cure: send the question and the word separately. Then text stays text.", m.FadeOut(evil), m.FadeIn(cure), *light([]), rest=3)


class Climb(Film):
    line = "web"

    def construct(self):
        steps = ["/", "srv", "canteen", "recipes"]
        ys = [2.5, 1.35, .2, -.95]
        plates = m.VGroup(*[sign(n, -3.4, y, PALE if i < 3 else self.c, 30) for i, (n, y) in enumerate(zip(steps, ys))])
        road = m.Line([-3.4, 2.5, 0], [-3.4, -.95, 0], color=self.c, stroke_width=12)
        etc = sign("etc", .4, 1.35, PALE, 30)
        branch = m.Line([-3.4, 2.5, 0], [.4, 1.35, 0], color=self.c, stroke_width=12)
        self.add(road, branch)
        self.play(m.FadeIn(plates, etc))
        ask = lambda s, col=SUN: text("file=" + s, .6, -.3, 32, col, align="left")
        now = ask("chai.txt")
        you = m.Circle(.2, color=SUN, fill_opacity=1, stroke_width=0).move_to([-2.2, ys[3], 0])
        self.tell("This website opens recipes. You choose the name in the address.", m.FadeIn(now, you))
        nxt = text("file=../../../etc/passwd", .6, -.3, 30, SUN, align="left")
        self.tell("But two dots mean one folder up, also for a website.", m.FadeOut(now), m.FadeIn(nxt), rest=.6)
        for i, y in ((2, ys[2]), (1, ys[1]), (0, ys[0])):
            self.play(you.animate.move_to([-2.2, y, 0]), m.Indicate(nxt[5 + (2 - i) * 3:8 + (2 - i) * 3], color=PALE), run_time=.75)
        self.play(you.animate.move_to([1.2, 1.35, 0]), run_time=.8)
        self.tell("Three times up, then down into etc. Out of the shelf, into the machine.", rest=1.8)
        fence = m.Rectangle(width=2.9, height=1.0, color=OK, stroke_width=8).move_to([-3.4, ys[3], 0])
        self.tell("The cure: work out the whole path first. Is it still on the shelf?", you.animate.move_to([-2.2, ys[3], 0]), m.Create(fence), nxt.animate.set_color(BAD).set_opacity(.5), rest=3)


class Wall(Film):
    line = "web"

    def construct(self):
        wall = m.VGroup(sign("guest wall", 0, 2.75, self.c), box(0, .9, 5.4, 2.9, DEEP))
        a = m.VGroup(text("nice chai!", 0, 1.9, 28, PALE, BODY), text("open on sunday?", 0, 1.4, 28, PALE, BODY))
        self.play(m.FadeIn(wall, a))
        self.tell("A website keeps what visitors write, and shows it to everybody.")
        note = text("<script>...</script>", 0, .7, 27, SUN)
        self.tell("Somebody leaves a note that isn't words. It is code.", m.FadeIn(note, shift=1.2 * m.UP))
        people = m.VGroup(*[m.VGroup(box(x, -1.75, 2.9, 1.3, PALE), text(n, x, -1.45, 26, NIGHT, BODY, bold=True)) for n, x in (("asha", -4.6), ("ravi", 0), ("zoya", 4.6))])
        self.tell("Then other people open the page.", m.LaggedStart(*[m.FadeIn(p, shift=.4 * m.UP) for p in people], lag_ratio=.3))
        runs = m.VGroup(*[text("code runs here", p[0].get_center()[0], -2.05, 25, "#B8301A", BODY, bold=True) for p in people])
        self.tell("Each browser gets the note as part of the page, and obeys it.", m.LaggedStart(*[m.TransformFromCopy(note, r) for r in runs], lag_ratio=.35), run_time=1.8)
        self.tell("It runs as them: with their login, on a website they trust.", *[p[0].animate.set_fill(SUN) for p in people])
        safe = text("&lt;script&gt;...", 0, .7, 27, OK)
        self.tell("The cure: write < as &lt; before printing. Then it is only letters.", m.FadeOut(note, runs), m.FadeIn(safe), *[p[0].animate.set_fill(PALE) for p in people], rest=3)


class Web(Film):
    line = "web"

    def construct(self):
        p = photo("tim", -5.1, .95, 3.3, "Tim Berners-Lee")
        self.play(m.FadeIn(p))
        at = [(-1.6, 2.2), (.7, 2.6), (3.2, 2.1), (5.7, 2.5), (-1.3, .3), (1.4, .7), (3.9, .1), (6.0, .6), (.2, -1.3), (2.8, -1.6), (5.2, -1.4)]
        docs = m.VGroup(*[page_(x, y, .75, .95, PALE, 3) for x, y in at])
        self.tell("CERN, 1989. Thousands of papers on hundreds of computers.", m.LaggedStart(*[m.FadeIn(d) for d in docs], lag_ratio=.06))
        self.tell("Nobody can find anything, and people leave with what they know.", *[docs[i].animate.set_opacity(.25) for i in (1, 6, 8)])
        self.tell("His idea: give every document an address.", *[docs[i].animate.set_opacity(1) for i in (1, 6, 8)], m.LaggedStart(*[m.FadeIn(m.Circle(.13, color=SUN, fill_opacity=1, stroke_width=0).move_to([x + .37, y + .47, 0])) for x, y in at], lag_ratio=.05))
        links = [(0, 5), (5, 2), (2, 7), (4, 0), (4, 8), (8, 9), (9, 6), (6, 10), (6, 5), (1, 3), (1, 5), (10, 7), (3, 7), (9, 5)]
        lines = m.VGroup(*[m.Line([*at[i], 0], [*at[j], 0], color=self.c, stroke_width=6) for i, j in links])
        self.play(m.FadeOut(docs, run_time=.01))
        self.add(lines[:0], docs)
        self.tell("And let documents point to each other.", m.LaggedStart(*[m.Create(l) for l in lines], lag_ratio=.12), m.FadeIn(docs), run_time=2.4)
        self.tell("His boss writes on the paper: vague but exciting.", rest=1.6)
        nx = photo("next", 2.2, .6, 3.9)
        self.tell("This was the first web server. If it was off, the web was off.", m.FadeOut(lines, docs, *[o for o in self.mobjects if isinstance(o, m.Circle)]), m.FadeIn(nx), rest=2.4)
        self.tell("In 1993 it was given to everybody, for free.", rest=3)


class Cards(Film):
    line = "web"

    def construct(self):
        p = photo("gonzalez", -5.1, .95, 3.3, "Albert Gonzalez")
        self.play(m.FadeIn(p))
        form = m.VGroup(box(-1.1, 2.1, 3.2, .8, PALE), text("your name", -1.1, 2.1, 28, "#8A7888", BODY))
        db = m.VGroup(sign("card payments", 4.4, 2.7, PALE, 28), box(4.4, .7, 3.6, 3.0, DEEP))
        self.tell("A company handles card payments for shops all over America.", m.FadeIn(db), m.FadeIn(form))
        evil = text("' OR 1=1 --", -1.1, 2.1, 27, "#B02A10", bold=True)
        self.tell("One box on its website trusts whatever is typed into it.", m.FadeOut(form[1]), m.FadeIn(evil))
        self.tell("That was the first door. Behind it they left programs of their own.", m.Create(m.Line([.55, 2.1, 0], [2.55, 1.3, 0], color=BAD, stroke_width=10)))
        r_ = np.random.default_rng(4)
        cards = m.VGroup(*[box(4.4 + r_.uniform(-1.4, 1.4), .7 + r_.uniform(-1.2, 1.2), .29, .2, SUN) for _ in range(70)])
        self.tell("Those copied every card that passed by.", m.LaggedStart(*[m.FadeIn(c) for c in cards], lag_ratio=.01), rest=.2)
        self.play(m.LaggedStart(*[c.animate.move_to([-2.4 + (i % 14) * .36, -.1 - (i // 14) * .36, 0]) for i, c in enumerate(cards)], lag_ratio=.015), run_time=2.4)
        self.tell("130 million of them.", m.FadeIn(text("130,000,000", .1, -2.35, 58, SUN, SIGN)))
        self.tell("It started with a quote too many.", m.Indicate(evil, color=BAD, scale_factor=1.25), rest=3)


class Hero(Film):
    line = "web"

    def construct(self):
        p = photo("samy", -5.1, .95, 3.3, "Samy Kamkar")
        self.play(m.FadeIn(p))
        self.tell("2005. One profile page, with a hidden script in it.", m.FadeIn(s0 := m.VGroup(box(-1.9, .9, .9, 1.1, SUN), text("samy", -1.9, .9, 22, NIGHT, bold=True))))
        spots = sorted([(x, y) for x in np.arange(-.75, 6.9, .66) for y in np.arange(-1.7, 3.2, .7)], key=lambda q: (q[0] + 1.9) ** 2 + (q[1] - .9) ** 2 * 1.4)
        pages = m.VGroup(*[box(x, y, .46, .56, DEEP) for x, y in spots])
        self.tell("Around it: everybody else on MySpace.", m.FadeIn(pages))
        self.tell("Somebody looks at his page. Now the script is on theirs, too.", pages[0].animate.set_fill(SUN), m.Create(m.Line([-1.45, .9, 0], [*spots[0], 0], color=SUN, stroke_width=7)))
        i, wave = 1, 3
        self.tell("Their friends look. And the friends of their friends.", rest=.1)
        clock = None
        while i < len(pages):
            now = pages[i:i + wave]
            self.play(m.LaggedStart(*[q.animate.set_fill(SUN) for q in now], lag_ratio=.02), run_time=.62)
            i, wave = i + wave, int(wave * 2.1)
        self.wait(.8)
        self.tell("Before a day is over: one million friends.", m.FadeIn(m.VGroup(box(3.1, .8, 6.4, 1.5, NIGHT), text("1,000,000", 3.1, .8, 84, SUN, SIGN))))
        self.tell("MySpace had to switch itself off to stop it.", *[q.animate.set_fill("#2A1B30") for q in pages], run_time=1.2, rest=3)


# ---------------------------------------------------------------- Detective line
class Zones(Film):
    line = "detective"

    def construct(self):
        cities = [("New York", -5), ("London", 0), ("Dubai", 4), ("Delhi", 5.5), ("Tokyo", 9)]
        xs = [-5.2, -2.6, 0, 2.6, 5.2]
        utc = 18.0
        def hand(x, hour, big):
            ang = np.pi / 2 - 2 * np.pi * ((hour % 12) / 12 if big else hour % 1)
            n = .48 if big else .74
            return m.Line([x, .9, 0], [x + n * np.cos(ang), .9 + n * np.sin(ang), 0], color=NIGHT, stroke_width=11 if big else 6)
        faces, digital = m.VGroup(), m.VGroup()
        for (c, off), x in zip(cities, xs):
            t = (utc + off) % 24
            night = t < 6 or t >= 20
            faces.add(m.VGroup(m.Circle(.98, color=DIM if night else PALE, fill_opacity=1, stroke_width=0).move_to([x, .9, 0]), hand(x, t, True), hand(x, t, False), text(c, x, 2.4, 30, PALE, SIGN)))
            digital.add(text(f"{int(t):02}:{int(t % 1 * 60):02}", x, -.6, 36, SUN))
        self.play(m.LaggedStart(*[m.FadeIn(f, scale=.8) for f in faces], lag_ratio=.12))
        self.tell("One moment. Five cities, five different clocks.", m.FadeIn(digital))
        offs = m.VGroup(*[text("UTC" if o == 0 else f"UTC{'+' if o > 0 else '-'}{int(abs(o))}{':30' if o % 1 else ''}", x, -1.3, 27, self.c) for (_, o), x in zip(cities, xs)])
        self.tell("So everybody measures from one clock, called UTC.", m.LaggedStart(*[m.FadeIn(o) for o in offs], lag_ratio=.15))
        clue = m.VGroup(box(0, -2.3, 11.2, .8, PALE), text("“lunch break”, posted 23:30 on your phone in Delhi", 0, -2.3, 28, NIGHT, BODY, bold=True))
        self.tell("Now a clue. Who has lunch when it is almost midnight in Delhi?", m.FadeIn(clue))
        self.tell("Delhi is 5:30 ahead, so take that away: 18:00 UTC.", m.Indicate(digital[3], color=OK), m.Indicate(digital[1], color=OK))
        self.tell("Lunch is around one o'clock. That is five hours less than UTC.", m.Indicate(faces[0], scale_factor=1.12), digital[0].animate.set_color(OK), *[f.animate.set_opacity(.3) for f in faces[1:]], rest=3)


class Window(Film):
    line = "detective"

    def construct(self):
        marks = {"tower": (-1.9, 2.3), "bridge": (-.2, .7), "mill": (2.6, 2.1)}
        homes = {"A": (-5.0, -1.2), "B": (-1.2, -2.0), "C": (5.3, -.2)}
        col = {"tower": self.c, "bridge": SUN, "mill": OK}
        plates = m.VGroup(*[sign(n, *p, col[n], 28) for n, p in marks.items()])
        dots = {n: m.VGroup(m.Circle(.33, color=PALE, fill_opacity=1, stroke_width=0).move_to([*p, 0]), text(n, *p, 30, NIGHT, SIGN)) for n, p in homes.items()}
        self.play(m.FadeIn(plates))
        photo = m.VGroup(box(3.2, -2.15, 4.7, 1.2, PALE), text("bridge  tower  mill", 3.2, -2.35, 24, NIGHT, bold=True), text("the photo, left to right", 3.2, -1.85, 23, NIGHT, BODY))
        self.tell("A photo from a window shows three things, from left to right.", m.FadeIn(photo))
        self.tell("Three houses are possible. Stand in each one, on the map.", m.LaggedStart(*[m.FadeIn(d, scale=2) for d in dots.values()], lag_ratio=.3))
        def order(h):  # left to right as seen from the house, looking at the middle of the three marks
            v = {n: np.array(p) - homes[h] for n, p in marks.items()}
            mid = sum(x / np.linalg.norm(x) for x in v.values())
            return sorted(marks, key=lambda n: -np.arctan2(mid[0] * v[n][1] - mid[1] * v[n][0], mid @ v[n]))
        seen = {h: order(h) for h in homes}
        fits = [h for h in homes if seen[h] == ["bridge", "tower", "mill"]]
        assert len(fits) == 1, seen
        d = lambda h, n: (v := np.array([*marks[n], 0]) - [*homes[h], 0]) / np.linalg.norm(v)  # one step from the house to the mark
        for h in homes:
            lines = m.VGroup(*[m.Line(np.array([*homes[h], 0]) + .42 * d(h, n), np.array([*marks[n], 0]) - .62 * d(h, n), color=col[n], stroke_width=7) for n in seen[h]])
            lab = text(" ".join(seen[h]), homes[h][0], homes[h][1] - .55, 23, PALE)
            self.tell(f"House {h}: {', '.join(seen[h])}.", m.LaggedStart(*[m.Create(l) for l in lines], lag_ratio=.35), m.FadeIn(lab), rest=1.4)
            self.play(m.FadeOut(lines), run_time=.3)
        win = fits[0]
        self.tell(f"Only house {win} sees them in the order of the photo.", dots[win][0].animate.set_fill(OK).scale(1.35), *[dots[h].animate.set_opacity(.25) for h in homes if h != win], rest=3)


class Search(Film):
    line = "detective"

    def construct(self):
        p = photo("ulbricht", -5.1, .95, 3.3)
        q = m.VGroup(box(1.5, 2.55, 7.2, .8, PALE), text("silk road", -1.8, 2.55, 32, NIGHT, align="left", bold=True))
        self.tell("A hidden market. Three agencies look for its boss, for two years.", m.FadeIn(q))
        years = m.VGroup(m.Line([-2.0, .9, 0], [6.6, .9, 0], color=self.c, stroke_width=12))
        r_ = np.random.default_rng(8)
        xs = sorted(6.4 - 7.2 * r_.random(46) ** 1.9)
        dots = m.VGroup(*[m.Circle(.12, color=PALE, fill_opacity=1, stroke_width=0).move_to([x, 1.15 + .27 * (i % 4), 0]) for i, x in enumerate(xs) if x > -.6])
        self.tell("Thousands of pages write about it. All of them later.", m.Create(years), m.FadeIn(text("2011", -1.8, .45, 26, DIM), text("2013", 6.3, .45, 26, DIM)), m.LaggedStart(*[m.FadeIn(d) for d in dots], lag_ratio=.02), run_time=1.6)
        first = m.Circle(.2, color=SUN, fill_opacity=1, stroke_width=0).move_to([-1.8, 1.25, 0])
        self.tell("A tax officer asks something else: who wrote about it first?", dots.animate.set_opacity(.2), m.FadeIn(first, scale=3), run_time=1.2)
        a = m.VGroup(box(-3.9, -1.0, 4.6, 1.1, DEEP), text("altoid", -3.9, -.78, 30, SUN), text("recommends the shop", -3.9, -1.22, 24, PALE, BODY))
        self.tell("Somebody called altoid, days before anyone else.", m.FadeIn(a), m.Create(m.Line([-1.8, 1.0, 0], [-3.2, -.42, 0], color=SUN, stroke_width=6)))
        b = m.VGroup(box(2.8, -1.0, 7.0, 1.1, DEEP), text("altoid, eight months later", 2.8, -.78, 27, SUN), text("offers a job, gives an address", 2.8, -1.22, 24, PALE, BODY))
        self.tell("The same name turns up again, looking for a programmer.", m.FadeIn(b), m.Create(m.Line([-1.6, -1.0, 0], [-.7, -1.0, 0], color=SUN, stroke_width=6)))
        self.tell("With an email address. And the address is his real name.", m.FadeIn(p.scale(.84).move_to([-5.1, 1.45, 0])), m.FadeOut(years, dots, first), rest=2.2)
        self.tell("No hacking. Only the right question, and patience.", rest=3)


class Pool(Film):
    line = "detective"

    def construct(self):
        p = photo("mcafee", -5.1, .95, 3.3, "John McAfee")
        self.play(m.FadeIn(p))
        self.tell("December 2012. He is on the run, and nobody knows where.")
        print_ = m.VGroup(box(-1.0, 1.0, 2.9, 3.4, PALE), box(-1.0, 1.35, 2.5, 2.3, "#6B4C74"), text("we are with him!", -1.0, -.35, 24, NIGHT, BODY, bold=True))
        self.tell("Two reporters post a photo with him. They don't say where they are.", m.FadeIn(print_))
        back = m.VGroup(box(4.3, 1.0, 5.4, 3.4, DEEP), text("what else is in the file", 4.3, 2.35, 28, PALE, SIGN))
        rows = m.VGroup(*[text(t, 1.9, 1.6 - i * .55, 26, c, align="left") for i, (t, c) in enumerate((("camera: iPhone", DIM), ("day and time", DIM), ("latitude: north 15", SUN), ("longitude: west 88", SUN)))])
        self.tell("But the phone had written notes into the picture.", m.FadeIn(back), m.LaggedStart(*[m.FadeIn(r) for r in rows], lag_ratio=.35), run_time=1.8)
        grid = m.VGroup(*[m.Line([-2.4, y, 0], [7.0, y, 0], color="#5A4064", stroke_width=3) for y in np.arange(-1.2, 3.2, .7)], *[m.Line([x, -1.4, 0], [x, 3.1, 0], color="#5A4064", stroke_width=3) for x in np.arange(-2.2, 7.1, .9)])
        up, over = m.Line([-2.4, .55, 0], [7.0, .55, 0], color=SUN, stroke_width=7), m.Line([3.2, -1.4, 0], [3.2, 3.1, 0], color=SUN, stroke_width=7)
        self.tell("Two numbers. One says how far north, the other how far west.", m.FadeOut(print_, back, rows), m.FadeIn(grid), m.Create(up), m.Create(over), run_time=1.5)
        pin = m.VGroup(m.Circle(.3, color=BAD, fill_opacity=1, stroke_width=0).move_to([3.2, .55, 0]), sign("a swimming pool in Guatemala", 3.2, -.55, PALE, 30))
        self.tell("They cross in Guatemala, beside a swimming pool.", m.FadeIn(pin, scale=2))
        self.tell("Two days later he was in custody.", rest=1.6)
        self.tell("Before you post a picture, ask what else is in it.", rest=3)
