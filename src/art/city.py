"""The Null King and his closed city: our own villain, built from nothing. A ruler without a head: an empty collar, and above it a burning
crossed-out zero, the sign for "null", nothing. One city, six views.

  safe.sh CAP=5G blender -b --factory-startup -P src/art/city.py -- --view king|linux|codes|files|web|detective [--scale .4] [--spp 48]"""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Euler, Vector

A = sys.argv[sys.argv.index("--") + 1:]
arg = lambda n, d: type(d)(A[A.index("--" + n) + 1]) if "--" + n in A else d
VIEW, OUT, R = arg("view", "king"), Path(__file__).parent / "out", random.Random(7)
EMBER, BONE = (1.0, .17, .03), (1.0, .62, .33)
TINT = {"king": EMBER, "linux": (1.0, .42, .04), "codes": (1.0, .10, .28), "files": (.05, .85, .60), "web": (.12, .38, 1.0), "detective": (.45, .22, 1.0)}[VIEW]

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = "CYCLES"
p = bpy.context.preferences.addons["cycles"].preferences
p.compute_device_type = "OPTIX"
p.get_devices()
for d in p.devices:
    d.use = d.type == "OPTIX"
S.cycles.device, S.cycles.samples, S.cycles.use_denoising, S.cycles.denoiser = "GPU", arg("spp", 160), True, "OPTIX"
S.cycles.max_bounces, S.cycles.volume_bounces, S.cycles.volume_step_rate = 5, 1, 2
S.render.resolution_x, S.render.resolution_y = int(1920 * arg("scale", 1.0)), int((1080 if VIEW == "king" else 820) * arg("scale", 1.0))
S.view_settings.view_transform, S.view_settings.look = "AgX", "AgX - Medium High Contrast"


def material(name, color, rough=.7, metal=0., glow=0., bump=0., scale=3.):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = (*color, 1), rough, metal
    if glow:
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*color, 1), glow
    if bump:
        n, k, c = t.nodes.new("ShaderNodeTexNoise"), t.nodes.new("ShaderNodeBump"), t.nodes.new("ShaderNodeTexCoord")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Roughness"].default_value, k.inputs["Strength"].default_value = scale, 8, .65, bump
        t.links.new(c.outputs["Object"], n.inputs["Vector"])
        t.links.new(n.outputs["Fac"], k.inputs["Height"])
        t.links.new(k.outputs["Normal"], b.inputs["Normal"])
    return m


STONE = material("stone", (.10, .085, .105), .85, bump=.5, scale=1.2)
IRON = material("iron", (.045, .038, .05), .38, .9, bump=.25, scale=6)
CLOTH = material("cloth", (.030, .016, .034), .82, bump=.35, scale=9)
FIRE = material("fire", EMBER, glow=34)
LAMP = material("lamp", BONE, glow=9)
LINE = material("line", TINT, glow=11)


def add(name, verts, faces, mat, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    for f in me.polygons:
        f.use_smooth = smooth
    o = bpy.data.objects.new(name, me)
    S.collection.objects.link(o)
    return o


def boxes(name, items, mat, bevel=0.):
    """Many boxes in one mesh: (x, y, z of the foot's middle, width, depth, height, turn)"""
    V, F = [], []
    for x, y, z, w, d, h, a in items:
        n, c, s = len(V), math.cos(a), math.sin(a)
        for dz in (0, h):
            for px, py in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)):
                V.append((x + px * c - py * s, y + px * s + py * c, z + dz))
        F += [[n + i for i in f] for f in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    o = add(name, V, F, mat)
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments = bevel, 2
    return o


def tube(points, r, mat, closed=False):
    c = bpy.data.curves.new("tube", "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.resolution_u = "3D", r, 4, 12
    s = c.splines.new("NURBS" if closed else "POLY")
    s.points.add(len(points) - 1)
    for q, v in zip(s.points, points):
        q.co = (*v, 1)
    s.use_cyclic_u = closed
    c.materials.append(mat)
    o = bpy.data.objects.new("tube", c)
    S.collection.objects.link(o)
    return o


def light(kind, loc, to, power, color, size=1.):
    l = bpy.data.lights.new("l", kind)
    l.energy, l.color = power, color
    if kind == "AREA":
        l.size = size
    elif kind != "SUN":
        l.shadow_soft_size = size
    o = bpy.data.objects.new("l", l)
    o.location, o.rotation_euler = loc, (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    S.collection.objects.link(o)


def camera(loc, to, lens, blur=0.):
    c = bpy.data.cameras.new("c")
    c.lens, c.clip_end = lens, 900
    if blur:
        c.dof.use_dof, c.dof.focus_distance, c.dof.aperture_fstop = True, (Vector(to) - Vector(loc)).length, blur
    o = bpy.data.objects.new("c", c)
    o.location, o.rotation_euler = loc, (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    S.collection.objects.link(o)
    S.camera = o


def null_sign(x, y, z, r, thick, mat=FIRE, turn=0.):
    """The crossed-out zero: a tall ring with a bar through it, its ends sticking out"""
    P = lambda a, b: (a * math.cos(turn), a * math.sin(turn), b)
    both = [tube([P(r * .74 * math.cos(t), r * math.sin(t)) for t in [i * math.tau / 32 for i in range(32)]], thick, mat, True),
            tube([P(-r * .82, -r * 1.12), P(r * .82, r * 1.12)], thick * .85, mat)]
    for o in both:
        o.location = (x, y, z)
    return both


def sky(low, high, strength):
    w = bpy.data.worlds.new("w")
    S.world = w
    w.use_nodes = True
    t = w.node_tree
    g, r, s, m = (t.nodes.new(n) for n in ("ShaderNodeTexCoord", "ShaderNodeValToRGB", "ShaderNodeSeparateXYZ", "ShaderNodeMath"))
    n = t.nodes.new("ShaderNodeTexNoise")
    mp = t.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.2, 1.2, 6)
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Roughness"].default_value = 2.2, 9, .62
    t.links.new(g.outputs["Generated"], mp.inputs[0])
    t.links.new(mp.outputs[0], n.inputs["Vector"])
    t.links.new(g.outputs["Generated"], s.inputs[0])
    m.operation = "MULTIPLY_ADD"
    m.inputs[1].default_value = .34
    t.links.new(n.outputs["Fac"], m.inputs[0])
    t.links.new(s.outputs["Z"], m.inputs[2])
    t.links.new(m.outputs[0], r.inputs[0])
    e = r.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = .10, (*low, 1), .62, (*high, 1)
    t.links.new(r.outputs[0], t.nodes["Background"].inputs[0])
    t.nodes["Background"].inputs[1].default_value = strength


def fog(density, color=(.75, .55, .60), size=400, height=60):
    o = boxes("fog", [(0, 100, -20, size, size, height, 0)], bpy.data.materials.new("fog"))
    m = o.data.materials[0]
    m.use_nodes = True
    t = m.node_tree
    t.nodes.remove(t.nodes["Principled BSDF"])
    v = t.nodes.new("ShaderNodeVolumePrincipled")
    v.inputs["Color"].default_value, v.inputs["Density"].default_value, v.inputs["Anisotropy"].default_value = (*color, 1), density, .55
    t.links.new(v.outputs[0], t.nodes["Material Output"].inputs["Volume"])


def city(rows, near, far, spread, low, high, gap=0., lit=.10):
    """Towers without doors, and here and there one lit window"""
    T, W = [], []
    for _ in range(rows):
        y = near + (far - near) * R.random() ** .8
        x = R.uniform(-spread, spread) * (.35 + y / far)
        if abs(x) < gap * (.4 + y / far):
            continue
        w, d, h = R.uniform(3, 9), R.uniform(3, 9), R.uniform(low, high) * (.6 + .8 * y / far)
        T.append((x, y, -14, w, d, h + 14, 0))
        if R.random() < .6:
            T.append((x + R.uniform(-1, 1), y, h, w * .55, d * .55, h * R.uniform(.1, .35), 0))
        for _ in range(int(h * lit * 2)):
            W.append((x + R.uniform(-.42, .42) * w, y - d / 2 - .02, R.uniform(0, h * .95), .22, .05, .34, 0))
    boxes("towers", T, STONE, .06)
    boxes("windows", W, LAMP)


def cloak(x, y, z, H, W):
    """Folds of cloth falling from the shoulders and spreading over the ground"""
    n, k, V, F = 220, 60, [], []
    for j in range(k + 1):
        t = j / k
        r = W * (.40 + .16 * t + 1.05 * t ** 3.2)
        for i in range(n):
            a = i * math.tau / n
            fold = 1 + (.035 + .15 * t) * math.sin(a * 13 + 1.6 * math.sin(a * 3)) * (.35 + .65 * t) + .04 * t * math.sin(a * 31 + 5 * t)
            V.append((x + r * fold * math.cos(a), y + r * fold * math.sin(a) * .62, z + H * (1 - t) ** .92))
    for j in range(k):
        for i in range(n):
            q = j * n + i
            F.append((q, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, q + n))
    add("cloak", V, F, CLOTH, True)


def collar(x, y, z, r, h):
    """A fan of iron blades around an empty neck, tallest behind, open in front"""
    V, F, n = [], [], 19
    for i in range(n):
        a = math.radians(-40 + 260 * i / (n - 1))
        up = h * (.42 + .58 * max(0, math.sin(a)) ** .8)
        c, s = math.cos(a), math.sin(a)
        for t, wide, lean in ((0, .21, 0), (.55, .25, .30), (.86, .17, .56), (1, .015, .74)):
            q, w = r * (1 + lean * 1.25), r * wide
            for e in (-1, 1):
                for d in (-.035, .035):
                    V.append((x + (q + d * r) * c - e * w * s, y + ((q + d * r) * s + e * w * c) * .85, z + up * t))
        k = i * 16
        for j in range(3):
            m = k + j * 4
            F += [(m, m + 2, m + 6, m + 4), (m + 1, m + 5, m + 7, m + 3), (m, m + 4, m + 5, m + 1), (m + 2, m + 3, m + 7, m + 6)]
    add("collar", V, F, IRON)
    boxes("neck", [(x, y, z - .35, r * 1.2, r * 1.0, .3, 0)], CLOTH)


def king(x, y, z, k=1.):
    cloak(x, y, z, 6.1 * k, 2.6 * k)
    plates = []
    for side in (-1, 1):  # shoulders of stacked iron slabs, each a little further out
        for i in range(6):
            plates.append((x + side * (.70 + .27 * i) * k, y, z + (5.60 - .12 * i - .035 * i * i) * k, .78 * k, (1.75 - .13 * i) * k, .30 * k, 0))
    boxes("shoulders", plates, IRON, .035 * k)
    collar(x, y, z + 5.80 * k, .60 * k, 1.75 * k)
    spin = null_sign(x, y, z + 8.95 * k, .95 * k, .062 * k)
    light("POINT", (x, y - .25 * k, z + 8.9 * k), (0, 0, 0), 900 * k * k, EMBER, .5 * k)
    for side in (-1, 1):  # the sign's two faces throw light, so it sweeps around when the sign turns
        l = bpy.data.lights.new("face", "AREA")
        l.energy, l.color, l.size, l.spread = 700 * k * k, EMBER, 1.2 * k, math.radians(120)
        o = bpy.data.objects.new("face", l)
        o.location, o.rotation_euler = (x, y, z + 8.95 * k), (math.radians(60) * side, 0, 0)
        S.collection.objects.link(o)
        spin.append(o)
    return spin


sky((.42, .115, .05), (.030, .016, .042), .55)
if VIEW == "king":
    boxes("ledge", [(9.5, 8, -3, 30, 12, 2.2, 0), (9.5, 3.2, -.8, 13, 1.2, .35, 0), (9.5, 4.2, -.45, 11.5, 1.2, .35, 0)], STONE, .08)
    spin = king(8.6, 6.5, -.12, 1.16)
    city(330, 40, 230, 150, 10, 34, 0, .05)
    boxes("spire", [(-26, 120, -10, 15, 15, 62, .3), (-26, 120, 50, 9, 9, 26, .3), (-26, 120, 74, 3.6, 3.6, 24, .3)], STONE, .2)
    fog(.0065)
    light("SUN", (-60, 160, 40), (0, 0, 0), 2.4, (1, .38, .16))
    light("AREA", (26, -4, 12), (9, 6, 4), 1500, (.40, .38, 1), 5)
    light("AREA", (15, 17, 9), (9, 6, 5), 2600, (1, .30, .12), 4)
    camera((1.6, -11.6, .8), (4.2, 6, 5.55), 27)
elif VIEW == "linux":  # the machine hall: aisles of black cabinets
    M, D = [], []
    for side in (-1, 1):
        for i in range(26):
            y = 2 + i * 4.2
            for x in (8.6, 15, 22):
                M.append((side * x, y, 0, 4.4, 3.4, 8.5 + (x > 9) * 4 + R.random() * 1.2, 0))
                for _ in range(16):
                    D.append((side * (x - 2.22), y + R.uniform(-1.4, 1.4), R.uniform(.6, 8.6), .03, R.choice((.09, .09, .5)), .07, 0))
    boxes("cabinets", M, IRON, .05)
    boxes("dots", D, LINE)
    boxes("floor", [(0, 60, -.4, 90, 140, .4, 0)], IRON)
    boxes("rail", [(-.55, 60, 0, .09, 130, .05, 0), (.55, 60, 0, .09, 130, .05, 0)], LINE)
    null_sign(0, 100, 13, 6.5, .42)
    light("POINT", (0, 90, 12), (0, 0, 0), 60000, EMBER, 4)
    light("AREA", (0, -6, 15), (0, 24, 2), 1500, (1, .5, .28), 8)
    fog(.011)
    camera((2.8, -7, 2.5), (-9.5, 40, 7.6), 25)
elif VIEW == "codes":  # the vault door
    G, tau = [], math.tau
    boxes("wall", [(0, 9, -12, 90, 3, 40, 0)], STONE, .1)
    for r, d, n in ((8.4, 1.2, 60), (6.6, 1.6, 26), (4.7, 2.1, 26), (2.7, 2.6, 12)):
        tube([(6 + r * math.cos(i * tau / 48), 7.2 - d * .5, 4.6 + r * math.sin(i * tau / 48)) for i in range(48)], .46, IRON, True)
        for i in range(n):
            a = i * tau / n + r
            tube([(6 + q * math.cos(a), 6.5 - d * .5, 4.6 + q * math.sin(a)) for q in (r - .95, r - .62)], .055, LINE if i % (n // 3) == 0 else IRON)
    for i in range(3):
        a = i * tau / 3 + .4
        tube([(6 + q * math.cos(a), 5.0, 4.6 + q * math.sin(a)) for q in (.4, 7.6)], .24, IRON)
    null_sign(6, 4.6, 4.6, 1.5, .11)
    light("POINT", (6, 3.2, 4.6), (0, 0, 0), 700, EMBER, .5)
    light("AREA", (-14, -8, 16), (5, 8, 4), 2600, (1, .42, .5), 6)
    light("AREA", (20, -10, 2), (6, 8, 4), 700, (.4, .4, 1), 6)
    boxes("floor", [(0, 0, -5.4, 90, 40, .4, 0)], IRON)
    fog(.012)
    camera((-1.6, -13, 3.2), (1.6, 8, 4.2), 30)
elif VIEW == "files":  # the archive: a canyon of drawers
    M, D, L = [], [], []
    for side in (-1, 1):
        for i in range(20):
            for j in range(11):
                y, z = 1 + i * 3.1, -8 + j * 2.5
                M.append((side * (7.4 + R.random() * .25), y, z, 3, 2.9, 2.3, 0))
                open_ = R.random() < .07
                if open_:
                    M.append((side * 5.4, y, z + .3, 2.6, 2.2, 1.6, 0))
                    L.append((side * 5.3, y, z + 1.92, 2.2, 1.8, .03, 0))
                D.append((side * (5.76 if not open_ else 4.02), y, z + 1.0, .08, .8, .14, 0))
    boxes("drawers", M, STONE, .07)
    boxes("handles", D, IRON)
    boxes("open", L, LINE)
    boxes("bridge", [(0, 26, -1.2, 14, 2.4, .4, 0), (0, 47, 7, 14, 2.4, .4, 0)], IRON, .05)
    null_sign(0, 66, 9, 5, .34)
    light("POINT", (0, 58, 9), (0, 0, 0), 42000, EMBER, 3)
    light("AREA", (0, -6, 20), (0, 20, 0), 1800, (.35, .8, .8), 8)
    fog(.014)
    camera((0, -7, 2.4), (0, 40, 5.2), 26)
elif VIEW == "web":  # lines strung between towers
    city(170, 26, 190, 120, 14, 38, 10, .05)
    ends = [(R.uniform(-42, 42), R.uniform(20, 110), R.uniform(14, 34)) for _ in range(26)]
    boxes("masts", [(x, y, -14, .8, .8, z + 14, 0) for x, y, z in ends], IRON)
    for i, a in enumerate(ends):
        for b in sorted(ends, key=lambda e: (Vector(e) - Vector(a)).length)[1:4]:
            n = 14
            tube([(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t - 4 * t * (1 - t) * 3.2) for t in [k / n for k in range(n + 1)]], .06, LINE if i % 2 else IRON)
    null_sign(24, 150, 48, 11, .75)
    light("POINT", (24, 140, 46), (0, 0, 0), 160000, EMBER, 6)
    light("SUN", (60, 120, 30), (0, 0, 0), 1.6, (1, .36, .18))
    fog(.0075)
    camera((0, -16, 13), (3, 60, 21), 30)
else:  # detective: one lit window in a dark front
    F, D = [], []
    for i in range(-9, 13):
        for j in range(9):
            F.append((i * 2.6, 9, -6 + j * 3.1, 1.75, .3, 2.75, 0))
            if (i, j) != (3, 3):
                D.append((i * 2.6 + 1.3, 9.4, -6 + j * 3.1 + .4, .82, .1, 1.9, 0))
    boxes("front", F + [(3, 9.15, -6 + j * 3.1 + 2.5, 62, .5, .62, 0) for j in range(9)], STONE, .05)
    boxes("dark", D, IRON)
    boxes("lit", [(3 * 2.6 + 1.3, 9.5, 3.7, .82, .1, 1.9, 0)], material("one", TINT, glow=22))
    boxes("lit2", [(3 * 2.6 + 1.3, 9.35, 3.7, .34, .1, .95, 0)], IRON)
    light("POINT", (3 * 2.6 + 1.3, 7.6, 4.6), (0, 0, 0), 420, TINT, .4)
    light("AREA", (-24, -14, 20), (2, 9, 4), 1700, (1, .34, .16), 5)
    null_sign(-17, 5, 13.5, 1.9, .13)
    light("POINT", (-17, 4, 13.5), (0, 0, 0), 900, EMBER, .5)
    fog(.012)
    camera((-3.6, -15, 3.2), (1.4, 9, 5.0), 30)

frames = arg("frames", 0)
if frames:  # a loop: the sign turns once
    S.render.use_persistent_data, S.frame_start, S.frame_end, S.render.fps = True, 1, frames, 24
    for o in spin:
        base = o.rotation_euler.to_matrix()
        o.rotation_mode = "QUATERNION"
        last = None
        for f in range(1, frames + 2):
            q = (Euler((0, 0, math.tau * (f - 1) / frames)).to_matrix() @ base).to_quaternion()
            if last and q.dot(last) < 0:
                q.negate()
            o.rotation_quaternion, last = q, q.copy()
            o.keyframe_insert("rotation_quaternion", frame=f)
    S.render.filepath = str(OUT / "loop/f")
    bpy.ops.render.render(animation=True)
else:
    S.render.filepath = str(OUT / f"{VIEW}.png")
    bpy.ops.render.render(write_still=True)
