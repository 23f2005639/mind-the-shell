"""Puts Doom (out/hero, side, back, close: from doom.py) into the castle's rooms (out/places) and writes docs/art/.
finish.py [hero rooms glass]     without a name: everything. FIRE=folder with fire-tall, fire-flame, smoke-white, smoke-thin.png (public-domain photos from rawpixel)"""
import math
import os
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).parent
OUT, ART = HERE / "out", HERE.parent.parent / "docs/art"
FIRE = Path(os.environ.get("FIRE", OUT / "fire"))
ONLY = sys.argv[1:]
want = lambda n: not ONLY or n in ONLY
rng = np.random.default_rng(3)


def load(name, w=None, h=None, fx=.5, fy=.5):
    """A picture in linear light, B G R (A); cut to the shape w:h around fx, fy"""
    i = cv2.imread(str(OUT / name), cv2.IMREAD_UNCHANGED)
    i = (i[..., :3] if name.startswith("places") else i).astype(np.float32) / (65535 if i.dtype == np.uint16 else 255)
    if w:
        H, W = i.shape[:2]
        k = min(W / w, H / h)
        cw, ch = int(w * k), int(h * k)
        x, y = int((W - cw) * fx), int((H - ch) * fy)
        i = cv2.resize(i[y:y + ch, x:x + cw], (w, h), interpolation=cv2.INTER_AREA if k > 1 else cv2.INTER_CUBIC)
    i[..., :3] = np.clip(i[..., :3], 0, 1) ** 2.2
    return i


def glow(a, much=.5, cut=.35):
    h, w = a.shape[:2]
    hot, out = np.clip(a - cut, 0, None), a.copy()
    for s, k in ((6, .30), (22, .26), (70, .22)):
        q = max(1, s // 3)
        out += cv2.resize(cv2.GaussianBlur(cv2.resize(hot, (w // q, h // q), interpolation=cv2.INTER_AREA), (0, 0), s / q), (w, h)) * k * much
    return out


def smooth(v, a, b):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def develop(a, grain=.010, edge=.35):
    """Linear light -> the picture: soft shoulder, darker corners, a little grain"""
    h, w = a.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    a = a * (1 - edge * (((x / w - .5) ** 2 + (y / h - .5) ** 2) * 2))[..., None]
    a = np.where(a > .6, .6 + .4 * np.tanh((a - .6) / .4), a)
    o = np.clip(a, 0, 1) ** (1 / 2.2)
    n = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), .8)
    o += (n / n.std() * grain * (.35 + np.sqrt(np.clip(o.mean(2), 0, 1))))[..., None]
    return (np.clip(o, 0, 1) * 255 + rng.random((h, w, 1))).clip(0, 255).astype(np.uint8)


def save(name, i, q=82, small=None):
    cv2.imwrite(str(ART / f"{name}.webp"), i, [cv2.IMWRITE_WEBP_QUALITY, q])
    if small:
        cv2.imwrite(str(ART / f"{name}-small.webp"), cv2.resize(i, (small, round(i.shape[0] * small / i.shape[1])), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, q])
    print(name, i.shape[1], "x", i.shape[0], os.path.getsize(ART / f"{name}.webp") // 1024, "KB")


def over(back, front, k=1.):
    a = front[..., 3:] * k
    return back * (1 - a) + front[..., :3] * a


def clouds(h, w, cells, seed, octaves=5):
    r, out, amp = np.random.default_rng(seed), np.zeros((h, w), np.float32), 1.
    for o in range(octaves):
        c = cells * 2 ** o
        out += amp * cv2.resize(r.random((max(2, round(c * h / w)) + 1, c + 1)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
        amp *= .55
    return (out - out.min()) / (out.max() - out.min())


def flame(name, w, h, flip=False):
    """The photo of a flame, as green fire: dark green at the edges, almost white in the middle"""
    i = cv2.imread(str(FIRE / name), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
    g = i[..., :3].max(2) * (i[..., 3] if i.shape[2] == 4 else 1)
    ys, xs = np.where(g > .12)
    g = cv2.resize(g[ys.min():ys.max() + 1, xs.min():xs.max() + 1], (w, h), interpolation=cv2.INTER_AREA)
    g = g[:, ::-1] if flip else g
    g = np.clip(g, 0, 1) ** 1.9
    y = np.linspace(1, 0, h)[:, None]
    x = np.linspace(-1, 1, w)[None]
    g *= smooth(1 - y, .0, .25) * smooth(y + .10 * (1 - x * x), .10, .34) * smooth(-np.abs(x), -1., -.72)     # no edge of the photo may show
    return np.dstack([g * .34 + g ** 4 * .7, g * 1.15 + g ** 4 * .8, g * .08 + g ** 4 * 1.0]) * 1.5


def add_at(a, b, x, y):
    """Adds light b with its bottom middle at x, y"""
    H, W = a.shape[:2]
    h, w = b.shape[:2]
    x0, y0 = int(x - w / 2), int(y - h)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    a[Y0:Y1, X0:X1] += b[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]


def stand(a, x, foot, tall, light=(1, 1, 1), dark=.0, mist=.16):
    """Doom from behind, standing in the room: x and foot are the place of his feet, tall his height, all as shares of the picture"""
    H, W = a.shape[:2]
    b = cv2.imread(str(OUT / "back.png"), cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535
    ys, xs = np.where(b[..., 3] > .05)
    b = b[ys.min():ys.max(), xs.min():xs.max()]
    h = int(tall * H)
    b = cv2.resize(b, (int(b.shape[1] * h / b.shape[0]), h), interpolation=cv2.INTER_AREA)
    b[..., :3] = b[..., :3] ** 2.2 * np.array(light[::-1], np.float32) + dark * np.array(light[::-1], np.float32)
    t = np.linspace(0, 1, h)[:, None]
    b[..., 3] *= 1 - smooth(t, 1 - mist, 1.) * .92
    w = b.shape[1]
    X, Y = int(x * W - w / 2), int(foot * H - h)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    a *= (1 - .75 * np.exp(-(((xx - x * W) / (w * .62)) ** 2 + ((yy - foot * H + h * .02) / (h * .05)) ** 2)))[..., None]
    part = a[Y:Y + h, X:X + w]
    part[:] = over(part, b)
    return a


# ---------------------------------------------------------------- the pictures
if want("hero"):
    a = load("places/hall.png", 2400, 1350)
    y, x = np.mgrid[0:1350, 0:2400].astype(np.float32)
    a *= (.62 + .75 * np.exp(-(((x - 1200) / 620) ** 2 + ((y - 430) / 520) ** 2)))[..., None]
    save("hall", develop(glow(a, .9, .25), edge=.7), 80, 1200)
    m = clouds(500, 1400, 5, 11)
    yy, xx = np.mgrid[0:500, 0:1400].astype(np.float32)
    k = smooth(m, .42, .95) * smooth(yy / 500, 0, .55) * smooth(-np.abs(xx / 700 - 1), -1, -.7) * .75
    save("mist", (np.dstack([np.full((500, 1400), .62), np.full((500, 1400), .72), np.full((500, 1400), .62), k]) * 255).astype(np.uint8), 60)

if want("rooms"):
    face = load("close.png")
    ROOMS = {  # what stands in each room, wide and tall: x, foot, height, light, a little fill
        "linux": ((.735, .88, .60, (.30, .27, .30), 0), (.50, .755, .37, (.26, .25, .28), 0)), "codes": ((.262, .955, .66, (.42, .27, .22), 0), None),
        "files": ((.300, .975, .58, (.42, .27, .22), 0), None), "web": ((.755, .925, .55, (.16, .22, .55), 0), (.50, .785, .31, (.16, .22, .55), 0)), "detective": (None, None), "setup": (None, None)}
    for name, (wide, tall) in ROOMS.items():
        a = load(f"places/{name}-wide.png", 1920, 823)
        if wide:
            a = stand(a, *wide)
        if name == "detective":  # he looks in through the rain: a reflection in the window
            r = cv2.resize(face[:, 1350:2560], (430, 391), interpolation=cv2.INTER_AREA)[..., :3].mean(2)
            m = np.zeros(a.shape[:2], np.float32)
            m[36:427, 1290:1720] = r
            sky = smooth(a[..., 0] - a[..., 2] * .8, .004, .03)
            a += (cv2.GaussianBlur(m, (0, 0), 1.6) * sky * 1.5)[..., None] * np.array([1.25, 1., .95], np.float32)
        if name == "setup":  # and he looks out of the old screen
            i = load("places/setup-wide.png", 1920, 823)
            lit = smooth(i[..., 1] - i[..., 2], .10, .22)
            lit[:, :1130], lit[:, 1320:], lit[:380], lit[545:] = 0, 0, 0, 0
            r = cv2.resize(face[60:1100, 1420:2500], (190, 183), interpolation=cv2.INTER_AREA)[..., :3].mean(2) ** .55
            m = np.zeros(a.shape[:2], np.float32)
            m[372:555, 1128:1318] = r / r.max()
            k = cv2.GaussianBlur(lit, (0, 0), 1.5)
            lines = .82 + .18 * np.sin(np.arange(823) * math.pi / 1.5)[:, None]
            a = a * (1 - k * .93)[..., None] + (k * (.05 + 1.0 * cv2.GaussianBlur(m, (0, 0), .8)) * lines)[..., None] * np.array([.30, .95, .24], np.float32)
        save(name, develop(glow(a * 1.08, .7, .3), edge=.3), 80, 960)
        if name == "setup":
            continue
        a = load(f"places/{name}-tall.png", 1000, 1500)
        if tall:
            a = stand(a, *tall)
        save(f"{name}-tall", develop(glow(a * 1.12, .7, .3), edge=.3), 80)

if want("glass"):
    def panes(w, h, n, seed, lead):
        """Stained glass that can be laid side by side: uneven panes, lead between them, light behind"""
        r = np.random.default_rng(seed)
        p, c = r.random((n, 2)) * (w, h), r.random(n)
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.stack([np.hypot(np.minimum(np.abs(x - px), w - np.abs(x - px)), (y - py) * 1.25) for px, py in p])
        o = np.sort(d, 0)
        who, seam = d.argmin(0), smooth(o[1] - o[0], lead * .5, lead * 1.4)
        hue = np.array([(.10, .42, .12), (.06, .30, .10), (.16, .60, .20), (.10, .62, .78), (.08, .45, .62), (.05, .20, .07), (.30, .55, .20)], np.float32)[(c * 7).astype(int)]
        light = .55 + .75 * clouds(h, w, 9, seed + 1, 4)
        g = hue[who] * (light * (.75 + .5 * r.random(n)[who]))[..., None] * seam[..., None]
        return (np.clip(g, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)
    save("glass", panes(1600, 60, 64, 4, 5.5), 84)
    save("pane", (panes(520, 130, 26, 9, 2.4) * .34).astype(np.uint8), 80)
