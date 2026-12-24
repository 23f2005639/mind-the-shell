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
NIGHT, DEEP, PALE, DIM, SUN = "#10203C", "#1B3157", "#EDF3F4", "#8FA3BC", "#FFD23F"
LINE = {"linux": "#F29F05", "codes": "#F0568C", "files": "#1FB59B", "web": "#5B95FF", "detective": "#A98BFF"}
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
        out = m.VGroup(box(-3.5, -1.35, 5.8, 1.9, "#0A1528"), text("$ ls photos", -6.1, -.85, 27, align="left"), text("beach.jpg   cat.jpg", -6.1, -1.38, 27, OK, align="left"), text("$", -6.1, -1.92, 27, align="left"))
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
        shell = m.VGroup(box(4.7, -1.2, 4.7, 2.0, "#0A1528"))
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
