"""Doom, built from nothing in Blender: a hammered steel mask, a wool hood that really fell over his shoulders (cloth simulation), armour.
Fan art for free study notes. No film picture, scan or model of anybody else is used.

  safe.sh CAP=5G blender -b --factory-startup -P src/art/doom.py -- --view hero|side|eye|back|mask [--scale .5] [--spp 64] [--turn 30]"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

A = sys.argv[sys.argv.index("--") + 1:]
arg = lambda n, d: type(d)(A[A.index("--" + n) + 1]) if "--" + n in A else d
VIEW, OUT, RNG = arg("view", "hero"), Path(__file__).parent / "out", np.random.default_rng(5)
OUT.mkdir(exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"
prefs.get_devices()
for d in prefs.devices:
    d.use = d.type == "OPTIX"
S.cycles.device, S.cycles.samples, S.cycles.use_denoising, S.cycles.denoiser = "GPU", arg("spp", 128), True, "OPTIX"
S.cycles.max_bounces, S.cycles.caustics_reflective = 6, False
S.view_settings.view_transform, S.view_settings.look = "AgX", "AgX - Medium High Contrast"
S.world = bpy.data.worlds.new("w")
S.world.use_nodes = True
S.world.node_tree.nodes["Background"].inputs[0].default_value = (.0, .0, .0, 1)


# ---------------------------------------------------------------- materials
class Mat:
    """A Principled material and small helpers to wire textures into it"""
    def __init__(self, name, color=(.5, .5, .5), rough=.5, metal=0.):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.t = self.m.node_tree
        self.b = self.t.nodes["Principled BSDF"]
        self["Base Color"], self["Roughness"], self["Metallic"] = (*color, 1), rough, metal
        self.pos = self.node("ShaderNodeTexCoord").outputs["Object"]
        self.normal = None

    def __setitem__(self, k, v):
        i = self.b.inputs[k]
        if isinstance(v, bpy.types.NodeSocket):
            self.t.links.new(v, i)
        else:
            i.default_value = v

    def node(self, kind, inputs={}, **k):
        n = self.t.nodes.new(kind)
        for a, v in k.items():
            setattr(n, a, v)
        for a, v in inputs.items():
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, n.inputs[a])
            else:
                n.inputs[a].default_value = v
        return n

    def stretch(self, x, y, z, turn=(0, 0, 0)):
        return self.node("ShaderNodeMapping", {"Vector": self.pos, "Scale": (x, y, z), "Rotation": turn}).outputs[0]

    def noise(self, scale, detail=6., rough=.6, at=None, distort=0.):
        return self.node("ShaderNodeTexNoise", {"Vector": at or self.pos, "Scale": scale, "Detail": detail, "Roughness": rough, "Distortion": distort}).outputs["Fac"]

    def ramp(self, v, a, b, lo=0., hi=1.):
        return self.node("ShaderNodeMapRange", {"Value": v, "From Min": a, "From Max": b, "To Min": lo, "To Max": hi}, interpolation_type="SMOOTHSTEP").outputs[0]

    def math(self, op, a, b=0.):
        return self.node("ShaderNodeMath", {0: a, 1: b}, operation=op).outputs[0]

    def mix(self, f, a, b):
        n = self.t.nodes.new("ShaderNodeMix")
        n.data_type = "RGBA"
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, n.inputs[i])
            else:
                n.inputs[i].default_value = (*v, 1) if i and len(v) == 3 else v
        return n.outputs[2]

    def bump(self, height, strength, distance=.02):
        k = {"Height": height, "Strength": strength, "Distance": distance}
        if self.normal:
            k["Normal"] = self.normal
        self.normal = self.node("ShaderNodeBump", k).outputs[0]
        self["Normal"] = self.normal


def steel(name, color=(.30, .31, .30), worn=True, scale=1.):
    """Old hammered steel. A mesh can carry two attributes: dirt (seams, holes) and edge (rubbed bright)"""
    m = Mat(name, color, .38, 1.)
    big, fine = m.noise(2.2 * scale, 5), m.noise(16 * scale, 8, .7)
    scratch = m.ramp(m.noise(9 * scale, 3, .5, m.stretch(1, 1, 22, (.5, .9, .3))), .60, .74)
    scratch2 = m.ramp(m.noise(8 * scale, 3, .5, m.stretch(24, 1, 1, (.2, .4, 1.1))), .62, .76)
    lines = m.math("MAXIMUM", scratch, scratch2)
    tone = m.mix(m.ramp(big, .35, .68), tuple(c * .42 for c in color), color)
    tone = m.mix(m.ramp(fine, .52, .70), tone, tuple(c * .30 for c in color))
    if worn:
        dirt, edge = (m.node("ShaderNodeAttribute", attribute_name=n).outputs["Fac"] for n in ("dirt", "edge"))
        rust = m.mix(m.noise(30 * scale, 4), (.020, .012, .008), (.10, .036, .014))
        tone = m.mix(m.math("MULTIPLY", dirt, m.ramp(fine, .25, .6, .45, 1.)), tone, rust)
        tone = m.mix(m.math("MULTIPLY", edge, m.ramp(fine, .30, .55)), tone, (.72, .70, .64))
        m["Metallic"] = m.ramp(dirt, .3, .9, 1., .25)
    m["Base Color"] = m.mix(m.math("MULTIPLY", lines, .5), tone, (.62, .62, .58))
    m["Roughness"] = m.math("ADD", m.ramp(fine, .3, .7, .24, .50), m.ramp(big, .3, .7, .0, .12))
    dents = m.node("ShaderNodeTexVoronoi", {"Vector": m.pos, "Scale": 9. * scale, "Smoothness": 1.}, feature="SMOOTH_F1").outputs["Distance"]
    m.bump(dents, .32, .035)
    m.bump(fine, .16, .02)
    m.bump(lines, .22, .006)
    return m.m


def wool(name, color=(.011, .034, .019)):
    m = Mat(name, color, .96)
    big, felt, fibre = m.noise(2.6, 6), m.noise(70, 4, .75), m.noise(26, 5, .7, m.stretch(1, 1, .22, (.3, .2, .1)))
    m["Base Color"] = m.mix(m.ramp(big, .3, .7), tuple(c * .50 for c in color), tuple(c * 1.30 for c in color))
    m["Sheen Weight"], m["Sheen Roughness"], m["Sheen Tint"] = .22, .5, (.40, .85, .52, 1)
    m.bump(big, .40, .06)
    m.bump(fibre, .30, .025)
    m.bump(felt, .40, .010)
    return m.m


def plain(name, color, rough, metal=0., bump=.2, scale=8.):
    m = Mat(name, color, rough, metal)
    n = m.noise(scale, 8, .65)
    m["Base Color"] = m.mix(m.ramp(n, .3, .7), tuple(c * .35 for c in color), tuple(c * 1.3 for c in color))
    m.bump(n, bump, .03)
    return m.m


# ---------------------------------------------------------------- shapes
def grid(name, P, mat, wrap=False, attrs={}, smooth=True):
    """A net of points (rows, columns, 3) -> mesh"""
    h, w = P.shape[:2]
    q = np.arange(h * w).reshape(h, w)
    if wrap:
        q = np.concatenate([q, q[:, :1]], 1)
    F = np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(name)
    me.vertices.add(h * w)
    me.vertices.foreach_set("co", P.reshape(-1).astype(np.float32))
    me.loops.add(F.size)
    me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32))
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32))
    me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth", np.full(len(F), smooth))
    for k, v in attrs.items():
        me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", v.ravel().astype(np.float32))
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    S.collection.objects.link(o)
    return o


def modify(o, kind, **k):
    m = o.modifiers.new(kind, kind)
    for a, v in k.items():
        setattr(m, a, v)
    return m


def primitive(op, mat, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), bevel=0., **k):
    getattr(bpy.ops.mesh, "primitive_" + op)(location=loc, rotation=rot, **k)
    o = bpy.context.object
    o.scale = scale
    o.data.materials.append(mat)
    if bevel:
        bpy.ops.object.transform_apply(location=False, rotation=False)
        modify(o, "BEVEL", width=bevel, segments=3)
    for f in o.data.polygons:
        f.use_smooth = True
    return o


smooth = lambda v, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))


def inside(X, Z, pts):
    """How deep a point lies inside a polygon (negative outside)"""
    P = np.array(pts, float)
    d, sign = np.full(X.shape, 1e9), np.zeros(X.shape, bool)
    for (x1, z1), (x2, z2) in zip(P, np.roll(P, -1, 0)):
        ex, ez, wx, wz = x2 - x1, z2 - z1, X - x1, Z - z1
        t = np.clip((wx * ex + wz * ez) / (ex * ex + ez * ez), 0, 1)
        d = np.minimum(d, np.hypot(wx - ex * t, wz - ez * t))
        sign ^= ((z1 > Z) != (z2 > Z)) & (X < ex * (Z - z1) / (ez + 1e-12) + x1)
    return np.where(sign, d, -d)


def blur(a, r):
    """Box blur, three times: close to a round one"""
    for axis in (0, 1) * 3:
        c = np.cumsum(np.pad(a, [(r + 1, r) if i == axis else (0, 0) for i in (0, 1)], mode="edge"), axis)
        n = a.shape[axis]
        a = (np.take(c, np.arange(2 * r + 1, n + 2 * r + 1), axis) - np.take(c, np.arange(0, n), axis)) / (2 * r + 1)
    return a


def field(shape, cells, seed):
    """Soft random hills between -1 and 1"""
    g = np.random.default_rng(seed).uniform(-1, 1, (cells + 3, cells + 3))
    y, x = np.meshgrid(np.linspace(0, cells, shape[0]), np.linspace(0, cells, shape[1]), indexing="ij")
    i, j = y.astype(int), x.astype(int)
    fy, fx = smooth(y - i, 0, 1), smooth(x - j, 0, 1)
    return (g[i, j] * (1 - fx) + g[i, j + 1] * fx) * (1 - fy) + (g[i + 1, j] * (1 - fx) + g[i + 1, j + 1] * fx) * fy


def mask(mat, n=1500):
    """The mask: a distance from the middle of the head for every direction. X runs around the head, Z up; the left half mirrors the right"""
    x, z = np.linspace(-1.62, 1.62, n), np.linspace(-1.24, 1.42, int(n * .86))
    X, Z = np.meshgrid(x, z)
    U, turn = np.abs(X), X / .86
    # the head underneath: narrower at the jaw, closing at the crown
    wide = .80 - .17 * smooth(-Z, .15, 1.15) - .60 * smooth(Z, .75, 1.55) ** 1.6
    deep = .93 - .10 * smooth(-Z, .2, 1.1) - .62 * smooth(Z, .70, 1.55) ** 1.6
    R = 1 / np.sqrt((np.sin(turn) / wide) ** 2 + (np.cos(turn) / deep) ** 2)
    front = np.clip(np.cos(turn), 0, 1)
    H = np.zeros_like(X)
    H += .10 * smooth(-Z, .72, 1.08) * np.exp(-(U / .34) ** 2)                                   # chin
    H += .05 * np.exp(-((Z - .52) / .20) ** 2) * np.exp(-(U / .75) ** 4)                         # the bone over the eyes
    plate = lambda pts, up, edge=.016: up * smooth(inside(U, Z, pts), -edge * .3, edge)
    # brow: two heavy plates that meet in a frown
    brow = [(-.01, .30), (.10, .285), (.36, .375), (.74, .555), (.80, .80), (.62, 1.16), (-.01, 1.24)]
    H += plate(brow, .062) + .070 * smooth(inside(U, Z, brow), -.004, .02) * np.exp(-(inside(U, Z, brow) / .085) ** 2) * smooth(-Z, -.72, -.50)
    H -= .030 * np.exp(-(U / .010) ** 2) * smooth(Z, .40, .46)                                   # the seam between them
    band = [(.0, .86), (.70, .80), (.70, .885), (.0, .955)]
    H += plate(band, .022, .012)
    # cheeks
    cheek = [(.205, .085), (.40, .055), (.72, .205), (.84, .16), (.835, -.38), (.62, -.70), (.44, -.60), (.235, -.27)]
    H += plate(cheek, .056)
    H += .035 * np.exp(-((U - .58) / .20) ** 2 - ((Z - .02) / .12) ** 2)
    # jaw and lips
    jaw = [(-.01, -.335), (.17, -.335), (.40, -.63), (.585, -.745), (.50, -1.02), (.26, -1.20), (-.01, -1.22)]
    H += plate(jaw, .040)
    H += .052 * np.exp(-((Z + .515 + .10 * U) / .060) ** 2) * smooth(-U, -.40, -.25) + .058 * np.exp(-((Z + .755 + .12 * U) / .058) ** 2) * smooth(-U, -.37, -.22)
    # nose: a straight flat ridge with hard sides
    t = np.clip((.40 - Z) / .70, 0, 1)
    tall, half, flat = .085 + .245 * t ** 1.15, .070 + .105 * t ** 1.4, .024 + .022 * t
    nose = tall * (1 - smooth(U, flat, half) ** .85) * smooth(Z, -.345, -.255) * smooth(-Z, -.56, -.36)
    H = np.maximum(H, H * .35 + nose)
    # holes: the eyes and the mouth
    eye = [(.150, .185), (.175, .275), (.36, .330), (.655, .455), (.700, .395), (.640, .235), (.440, .115), (.265, .115)]
    e = inside(U, Z, eye)
    H -= .42 * smooth(e, -.002, .030)
    H += .024 * np.exp(-((e + .020) / .014) ** 2)                                                # a rolled lip around each eye
    m = np.minimum(.285 - U, .040 - np.abs(Z + .628 + .16 * U ** 1.5))
    bars = smooth(np.abs((X / .064 + .5) % 1 - .5), .30, .38)
    H -= .20 * smooth(m, -.003, .012) * (1 - .62 * (1 - bars))
    # lines cut into the steel
    for (x1, z1), (x2, z2) in (((.17, -.28), (.40, -.62)), ((.88, .62), (1.02, -.72)), ((1.02, -.72), (.60, -1.05)), ((1.30, 1.1), (1.30, -1.1)), ((.80, .80), (1.30, .86)), ((.93, .10), (1.30, .06))):
        ex, ez = x2 - x1, z2 - z1
        s = np.clip(((U - x1) * ex + (Z - z1) * ez) / (ex * ex + ez * ez), 0, 1)
        H -= .026 * np.exp(-(np.hypot(U - x1 - ex * s, Z - z1 - ez * s) / .010) ** 2)
    # rivets, and the round hinge at the temple
    for rx, rz, rr in ((.755, .100, .026), (.770, -.33, .026), (.60, -.60, .024), (.285, -.02, .022), (.10, .905, .020), (.36, .885, .020), (.61, .845, .020), (.47, -.96, .022), (.24, -1.10, .022), (.66, .66, .024), (1.12, .52, .026), (1.16, -.40, .026)):
        d = np.hypot(U - rx, Z - rz) / rr
        H += np.where(d < 1, rr * .75 * np.sqrt(np.clip(1 - d * d, 0, 1)), 0) - .010 * np.exp(-((d - 1.18) / .16) ** 2)
    d = np.hypot(U - 1.10, Z - .16)
    H += .050 * smooth(-d, -.150, -.135) + .035 * smooth(-d, -.085, -.072) - .030 * smooth(-np.abs(Z - .16 + (U - 1.10) * .4), -.014, -.006) * (d < .066)
    H += .0075 * field(X.shape, 26, 3) + .010 * field(X.shape, 9, 4) + .006 * field(X.shape, 44, 6) * smooth(field(X.shape, 7, 8), .1, .5)   # dents
    soft = blur(H, n // 110)
    dirt = smooth(soft - H, .006, .030)
    edge = smooth(H - blur(H, n // 260), .0035, .012) * (1 - dirt)
    R = R + H * (.35 + .65 * front)
    P = np.stack([R * np.sin(turn), -R * np.cos(turn), Z], -1)
    # the nose must point straight ahead, not away from the middle
    P[..., 1] -= 0
    return grid("mask", P, mat, attrs={"dirt": dirt, "edge": edge})


def eyes(look=(0, -1, 0)):
    m = Mat("eye", (.5, .5, .5), .05)
    d = m.node("ShaderNodeVectorMath", {0: m.node("ShaderNodeTexCoord").outputs["Normal"], 1: Vector(look).normalized()}, operation="DOT_PRODUCT").outputs["Value"]
    a = m.node("ShaderNodeMath", {0: d}, operation="ARCCOSINE").outputs[0]            # angle from where he looks
    nx = m.node("ShaderNodeSeparateXYZ", {0: m.node("ShaderNodeTexCoord").outputs["Normal"]}).outputs
    round_ = m.math("ARCTAN2", nx[0], nx[2])                                                          # fibres run from the pupil outwards
    ray = m.noise(1., 7, .72, m.node("ShaderNodeCombineXYZ", {0: m.math("MULTIPLY", round_, 9.), 1: m.math("MULTIPLY", a, 3.2)}).outputs[0], .35)
    iris = m.mix(m.ramp(ray, .34, .66), (.004, .07, .026), (.16, .95, .36))
    iris = m.mix(m.ramp(a, .23, .33, .55, 0.), iris, (.42, .62, .10))
    iris = m.mix(m.ramp(a, .40, .52), iris, (.004, .03, .012))
    c = m.mix(m.ramp(a, .50, .56), iris, (.30, .27, .24))
    c = m.mix(m.ramp(a, .20, .235), (.001, .001, .001), c)
    m["Base Color"] = c
    glow = m.math("MULTIPLY", m.ramp(a, .22, .26), m.ramp(a, .54, .48))
    m["Emission Color"], m["Emission Strength"] = iris, m.math("MULTIPLY", glow, arg("glow", .16))
    m["Coat Weight"], m["Coat Roughness"] = 1., .02
    skin = plain("skin", (.05, .028, .02), .6, bump=.4, scale=20)
    for s in (-1, 1):
        primitive("uv_sphere_add", m.m, (s * .345, -.545, .262), segments=96, ring_count=64, radius=.150).name = "eyeball"
        # lids: two thin shells, the upper one low
        for up, a0 in ((1, 19), (-1, 27)):
            T, F = np.meshgrid(np.linspace(-1.35, 1.35, 90), np.linspace(0, 1, 40))
            F = math.radians(a0) * np.cos(T * 1.12) ** .8 * (1 - F) + math.radians(100) * F
            r = .162 + .05 * np.clip((F - 1.) / 1., 0, 1)
            lid = np.stack([s * .345 + r * np.sin(T) * np.cos(F * .9), -.545 - r * np.cos(T) * np.cos(F * .9), .262 + up * r * np.sin(F * .9)], -1)
            grid("lid", lid, skin)
    primitive("uv_sphere_add", plain("dark", (.002, .002, .002), 1.), (0, .05, .1), scale=(.62, .60, 1.05), segments=48, ring_count=32, radius=1).name = "inside"
    return m.b.inputs["Emission Strength"].links[0].from_node.inputs[1]


def light(kind, loc, to, power, color, size=1., size_y=None):
    l = bpy.data.lights.new("l", kind)
    l.energy, l.color = power, color
    if kind == "AREA":
        l.size = size
        if size_y:
            l.shape, l.size_y = "RECTANGLE", size_y
    o = bpy.data.objects.new("l", l)
    o.location, o.rotation_euler = loc, (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    S.collection.objects.link(o)
    return o


def camera(loc, to, lens, w, h, blur_=0., shift=(0, 0)):
    c = bpy.data.cameras.new("c")
    c.lens, c.clip_start, c.shift_x, c.shift_y = lens, .02, *shift
    if blur_:
        c.dof.use_dof, c.dof.focus_distance, c.dof.aperture_fstop = True, (Vector(to) - Vector(loc)).length, blur_
    o = bpy.data.objects.new("c", c)
    o.location, o.rotation_euler = loc, (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    S.collection.objects.link(o)
    S.camera = o
    S.render.resolution_x, S.render.resolution_y = int(w * arg("scale", 1.)), int(h * arg("scale", 1.))
    return o


def render(name, clear=True):
    S.render.film_transparent = clear
    S.render.image_settings.file_format, S.render.image_settings.color_mode, S.render.image_settings.color_depth = "PNG", "RGBA" if clear else "RGB", "16"
    S.render.filepath = str(OUT / f"{name}.png")
    bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------- cloth that really falls
def drape(sheets, solids, frames=46):
    """Let the sheets fall onto the solids; what is left are ordinary, thick, smooth meshes"""
    for o in solids:
        c = modify(o, "COLLISION")
        o.collision.thickness_outer, o.collision.cloth_friction = .03, 30
    for o, pins, mass in sheets:
        g = o.vertex_groups.new(name="pin")
        for i, w in pins:
            g.add([i], w, "REPLACE")
        c = modify(o, "CLOTH").settings
        c.quality, c.mass, c.air_damping, c.vertex_group_mass, c.pin_stiffness = 7, mass, 2.2, "pin", 1.
        c.tension_stiffness, c.compression_stiffness, c.shear_stiffness, c.bending_stiffness = 22, 12, 8, .35
        k = o.modifiers["CLOTH"].collision_settings
        k.collision_quality, k.distance_min, k.use_self_collision, k.self_distance_min = 3, .03, o.name == "cape", .03
        o.modifiers["CLOTH"].point_cache.frame_end = frames
    kept = OUT / "cloth.npz"
    if not kept.exists() or "--fresh" in A:
        S.frame_start, S.frame_end = 1, frames
        for f in range(1, frames + 1):
            S.frame_set(f)
        at, fell = bpy.context.evaluated_depsgraph_get(), {}
        for o, _, _ in sheets:
            v = o.evaluated_get(at).data.vertices
            fell[o.name] = np.empty(len(v) * 3, np.float32)
            v.foreach_get("co", fell[o.name])
        np.savez(kept, **fell)
    fell = np.load(kept)
    for o, _, _ in sheets:
        o.modifiers.clear()
        o.data.vertices.foreach_set("co", fell[o.name])
        o.data.update()
        me = o.data
        for f in me.polygons:
            f.use_smooth = True
        modify(o, "SMOOTH", factor=.5, iterations=3)
        modify(o, "SOLIDIFY", thickness=.045, offset=0)
        modify(o, "SUBSURF", levels=2, render_levels=2)
    for o in solids:
        o.modifiers.clear()


def hood_sheet(mat):
    nu, nv = 130, 72
    a, v = np.meshgrid(np.radians(np.linspace(-138, 138, nu)), np.linspace(0, 1, nv))
    y = -1.16 + 2.75 * v
    w = np.interp(v, [0, .15, .5, .82, 1], [.95, 1.12, 1.24, .98, .10])
    h = np.interp(v, [0, .15, .5, .82, 1], [1.56, 1.68, 1.66, 1.28, .30])
    lean = .46 * np.clip(np.cos(a), 0, 1) * (1 - v) ** 2                                         # the peak hangs forward over the brow
    x = w * np.sin(a) * (1 + .10 * np.clip(-np.cos(a), 0, 1))
    z = -.02 + h * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** (.92 + .12 * (1 - v)) - .55 * np.clip(-np.cos(a), 0, 1) * (1 + .6 * v)
    y = y - lean + .16 * (1 - np.clip(np.cos(a), 0, 1)) * (1 - v)
    x = x + .030 * np.sin(a * 9 + v * 7) + .02 * np.sin(v * 23 + a * 4)
    o = grid("hood", np.stack([x, y, z], -1), mat)
    top = np.exp(-(a / .55) ** 2) * np.exp(-(v / .30) ** 2) + .8 * np.exp(-(a / .5) ** 2) * np.exp(-((v - .45) / .3) ** 2)
    edge = np.exp(-(v / .05) ** 2) * .55
    P = np.clip(np.maximum(top, edge), 0, 1).ravel()
    return o, [(int(i), float(P[i])) for i in np.flatnonzero(P > .03)], .30


def cowl(mat):
    """The loose cloth around the neck: five heavy folds that sag in front"""
    n, m = 900, 420
    a, v = np.meshgrid(np.linspace(0, math.tau, n, endpoint=False), np.linspace(0, 1, m))          # 0 is in front
    c = np.cos(a)
    w = np.stack([np.sin(a), c])
    wob = .42 * np.sin(a * 2 + .7) + .22 * np.sin(a * 5 + 2.) + .10 * np.sin(a * 9 + .4)
    ph = v * 3.7 + .30 * np.clip(c, 0, 1) ** 2 + wob * (.4 + v)
    f = np.abs(np.sin(np.pi * ph)) ** .62                                                          # round backs, sharp valleys
    r = .84 + .52 * v ** 1.2 + .23 * f * (.5 + .7 * v) * (1 + .35 * np.sin(a * 3 + v * 5)) + .012 * np.sin(a * 37 + v * 30) * v
    z = -1.02 - 1.12 * v - .30 * np.clip(c, 0, 1) ** 2 * (.25 + v) + .10 * np.sin(np.pi * 2 * ph)
    P = np.stack([r * 1.04 * w[0], -.02 - r * (.92 + .10 * np.clip(c, 0, 1)) * w[1], z], -1)
    return grid("cowl", P, mat, wrap=True)


def cape_sheet(mat, long=5.6, wide=101):
    nu, nv = 150, 112
    a, v = np.meshgrid(np.radians(np.linspace(-wide, wide, nu)), np.linspace(0, 1, nv))            # 0 is straight behind him
    r = 1.12 + long * v
    fold = .05 * np.sin(a * 16 + 1.3 * np.sin(a * 5)) * (1 + 3 * v)
    P = np.stack([(r + fold) * np.sin(a) * 1.12, .10 + (r + fold) * np.cos(a) * .92, -1.48 - .30 * v + .04 * np.sin(a * 13)], -1)
    edge = [j * nu + i for j in range(int(nv * .20)) for i in (0, 1, nu - 2, nu - 1)]              # held where the clasps are
    return grid("cape", P, mat), [(i, 1.) for i in range(nu * 3)] + [(i, .9) for i in edge], .42


def long_cloak(mat):
    """From the shoulders to the floor, for the view from behind"""
    n, m = 1100, 420
    a, t = np.meshgrid(np.linspace(0, math.tau, n, endpoint=False), np.linspace(0, 1, m))
    c, s = np.cos(a), np.sin(a)
    wide = np.interp(t, [0, .05, .12, .22, .55, 1], [.95, 1.75, 2.42, 2.62, 2.45, 3.35])
    deep = np.interp(t, [0, .05, .12, .22, .6, 1], [.85, 1.15, 1.38, 1.45, 1.6, 2.9])
    f = np.sin(a * 11 + 1.8 * np.sin(a * 3 + 1.) + .8 * np.sin(t * 3)) + .45 * np.sin(a * 23 + 2 * np.sin(a * 5) + 2 * t)
    k = (.03 + .135 * smooth(t, .06, .60)) * f + .016 * field(a.shape, 30, 12)
    z = np.interp(t, [0, .05, .12, .22, 1], [-1.22, -1.52, -1.92, -2.9, -11.4]) + .05 * np.sin(a * 5)
    return grid("cloak", np.stack([wide * (1 + k) * s, .10 + deep * (1 + k * 1.3) * c, z], -1), mat, wrap=True)


# ---------------------------------------------------------------- armour
def shell(center, axis, radii, a0, a1, mat, turn0=0., turn1=math.tau, rivets=0, thick=.045):
    """One lame: a band of an egg-shaped shell around an axis, with a rolled rim and rivets"""
    ax = Vector(axis).normalized()
    e1 = ax.orthogonal().normalized()
    e2 = ax.cross(e1)
    n, m = 240, 40
    T, F = np.meshgrid(np.linspace(turn0, turn1, n), np.linspace(math.radians(a0), math.radians(a1), m))
    k = np.linspace(0, 1, m)[:, None] * np.ones((1, n))
    lip = 1 + .040 * np.exp(-((k - .955) / .030) ** 2) - .012 * np.exp(-((k - .87) / .02) ** 2) + .008 * field(T.shape, 11, 9)
    d = [np.array(q) for q in (e1, e2, ax)]
    P = (np.sin(F) * np.cos(T))[..., None] * d[0] + (np.sin(F) * np.sin(T))[..., None] * d[1] + np.cos(F)[..., None] * d[2]
    P = P * lip[..., None] * np.array(radii) + np.array(center)
    edge, dirt = np.exp(-((k - .955) / .02) ** 2) * .8, np.exp(-((k - .87) / .03) ** 2) * .7
    o = grid("lame", P, mat, attrs={"edge": edge, "dirt": dirt})
    modify(o, "SOLIDIFY", thickness=thick, offset=-1)
    for i in range(rivets):
        q = P[int(m * .78), int((i + .5) / rivets * (n - 1))]
        primitive("uv_sphere_add", mat, tuple(q), segments=20, ring_count=12, radius=.040)
    return o


def torso(mat, belt):
    """A coat of small square plates, narrow at the waist"""
    n, m = 1100, 1100
    A_, Z = np.meshgrid(np.linspace(-math.pi * .62, math.pi * .62, n), np.linspace(-6.4, -1.5, m))
    t = np.clip((-1.5 - Z) / 4.9, 0, 1)
    wide = np.interp(t, [0, .12, .35, .78, 1], [1.15, 1.72, 1.82, 1.42, 1.62])
    deep = np.interp(t, [0, .12, .35, .78, 1], [.80, 1.02, 1.16, .92, 1.02])
    u, w = A_ * 1.62 / .27, Z / .285
    row = np.floor(w)
    fx, fz = np.abs((u + .5 * (row % 2)) % 1 - .5) * 2, np.abs(w % 1 - .5) * 2
    sq = smooth(-np.maximum(fx, fz), -.90, -.76)
    H = .040 * sq + .020 * smooth(-np.maximum(fx, fz), -.55, -.42) - .010 * smooth(-np.maximum(fx, fz), -.34, -.26)
    H += .028 * np.sqrt(np.clip(1 - (np.hypot(fx, fz) / .17) ** 2, 0, 1))
    H += .10 * np.exp(-(A_ / .07) ** 2) * 0 + .02 * field(A_.shape, 12, 2)
    P = np.stack([(wide + H) * np.sin(A_), -(deep + H) * np.cos(A_), Z], -1)
    soft = blur(H, 9)
    grid("torso", P, mat, attrs={"dirt": smooth(soft - H, .004, .016), "edge": smooth(H - soft, .004, .014)})
    for z, h, up in ((-5.55, .52, .13), (-5.16, .11, .17), (-5.94, .11, .17)):
        a = np.linspace(-math.pi * .62, math.pi * .62, 200)
        k = np.linspace(-1, 1, 20)[:, None]
        bulge = up + .02 * np.sqrt(np.clip(1 - k ** 4, 0, 1))
        grid("belt", np.stack([(1.44 + bulge) * np.sin(a), -(.93 + bulge) * np.cos(a), z + k * h / 2 + 0 * a], -1), belt)
    return


def arm(side, mat, mail, to=(2.92, -.28, -5.6)):
    a, b = Vector((side * 2.30, .06, -2.55)), Vector((side * to[0], to[1], to[2]))
    d = (b - a).normalized()
    e1 = d.cross(Vector((0, 1, 0))).normalized()
    e2 = d.cross(e1)
    n, m = 420, 420
    T, K = np.meshgrid(np.linspace(0, math.tau, n, endpoint=False), np.linspace(0, 1, m))
    u, w = T / math.tau * 46, K * 34
    ring = np.hypot(((u + .5 * (np.floor(w) % 2)) % 1 - .5), (w % 1 - .5))
    H = .030 * np.exp(-((ring - .36) / .10) ** 2)
    R = np.interp(K, [0, .25, .7, 1], [.62, .60, .50, .46]) + H
    P = np.array(a) + K[..., None] * np.array(b - a) + (R * np.cos(T))[..., None] * np.array(e1) + (R * np.sin(T))[..., None] * np.array(e2)
    grid("mail", P, mail, wrap=True, attrs={"dirt": smooth(-H, -.014, -.003), "edge": smooth(H, .02, .03)})
    for k, (r0, r1) in ((.52, (.66, .60)), (.62, (.64, .58)), (.72, (.62, .57)), (.86, (.66, .56)), (1.0, (.60, .52))):
        kk = np.linspace(0, 1, 26)[:, None]
        t = np.linspace(0, math.tau, 160, endpoint=False)
        R = r0 + (r1 - r0) * kk + .035 * np.exp(-((kk - .06) / .05) ** 2)
        P = np.array(a) + (k + kk * .115 - .06)[..., None] * np.array(b - a) + (R * np.cos(t))[..., None] * np.array(e1) + (R * np.sin(t))[..., None] * np.array(e2)
        modify(grid("band", P, mat, wrap=True, attrs={"edge": np.exp(-((kk - .06) / .04) ** 2) + 0 * t}), "SOLIDIFY", thickness=.04, offset=-1)


def clasp(x, y, z, turn, mat, r=.40):
    n, m = 300, 120
    T, Q = np.meshgrid(np.linspace(0, math.tau, n, endpoint=False), np.linspace(0, 1, m))
    H = .10 * np.sqrt(np.clip(1 - Q ** 6, 0, 1)) + .035 * np.exp(-((Q - .90) / .05) ** 2) + .025 * np.exp(-((Q - .60) / .03) ** 2) - .02 * np.exp(-((Q - .75) / .02) ** 2)
    spokes = smooth(np.cos(T * 8), .55, .8) * smooth(Q, .24, .28) * smooth(-Q, -.56, -.52)
    beads = np.exp(-((((T / math.tau * 28) % 1) - .5) / .22) ** 2) * np.exp(-((Q - .75) / .055) ** 2)
    H += .024 * spokes + .035 * beads + .07 * np.sqrt(np.clip(1 - (Q / .2) ** 2, 0, 1))
    c, s = math.cos(turn), math.sin(turn)
    X, Z, Y = r * Q * np.cos(T), r * Q * np.sin(T), -H
    soft = blur(H, 3)
    o = grid("clasp", np.stack([x + X * c - Y * s, y + X * s + Y * c, z + Z], -1), mat, wrap=True, attrs={"dirt": smooth(soft - H, .001, .008), "edge": smooth(H - soft, .001, .006)})
    return o


def chain(a, b, sag, mat, n=17):
    a, b = Vector(a), Vector(b)
    q = [a.lerp(b, i / (n - 1)) + Vector((0, -.05 * math.sin(math.pi * i / (n - 1)), -sag * (1 - (2 * i / (n - 1) - 1) ** 2))) for i in range(n)]
    for i in range(n - 1):
        d = q[i + 1] - q[i]
        e = d.to_track_quat("X", "Z").to_euler()
        primitive("torus_add", mat, tuple((q[i] + q[i + 1]) / 2), (e.x + (math.pi / 2 if i % 2 else .25), e.y, e.z), (1.55, 1, 1), major_radius=d.length * .46, minor_radius=.028, major_segments=32, minor_segments=12)


def body(cloth, arms=(1, -1)):
    """Everything below the mask"""
    dark, coat, mail, bronze = steel("armour", (.16, .17, .165)), steel("coat", (.050, .062, .052), scale=1.4), steel("mail", (.12, .125, .12), scale=2), steel("bronze", (.42, .27, .12))
    belt = plain("belt", (.035, .022, .014), .55, bump=.4, scale=14)
    torso(coat, belt)
    for s in (-1, 1):
        for i in range(5):  # the shoulder: five lames, each tucked under the one above
            a = math.radians(26 + 13 * i)
            shell((s * (1.62 + .10 * i), .06, -2.34 - .10 * i), (s * math.sin(a), -.10, math.cos(a)), (1.10 - .035 * i, 1.04 - .02 * i, .98 - .02 * i), 4 if i else 0, 42 + 2 * i, dark, rivets=0 if i % 2 else 18)
        clasp(s * 1.02, -1.42, -2.02, s * .34, bronze)
        if s in arms:
            arm(s, dark, mail)
    chain((-.70, -1.56, -2.06), (.70, -1.56, -2.06), .34, bronze)
    chain((-.72, -1.52, -2.16), (.72, -1.52, -2.16), .62, bronze, 21)
    primitive("cube_add", bronze, (0, -1.13, -5.55), scale=(.36, .05, .30), bevel=.03, size=2)
    primitive("cube_add", belt, (0, -1.17, -5.55), scale=(.25, .05, .19), bevel=.02, size=2)


def joint(a, b, r0, r1, mat, lames=3, tip=False):
    """A piece of a steel finger or wrist: a tapering tube of overlapping rings"""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    e1 = d.orthogonal().normalized()
    e2 = d.cross(e1)
    n, m = 72, 24 * lames
    t, k = np.meshgrid(np.linspace(0, math.tau, n, endpoint=False), np.linspace(0, 1, m))
    saw = (k * lames) % 1
    R = (r0 + (r1 - r0) * k) * (1 + .10 * (1 - saw) - .07 * smooth(saw, .90, 1.))
    if tip:
        R *= np.sqrt(np.clip(1 - np.clip((k - .55) / .45, 0, 1) ** 2.4, .0004, 1))
    P = np.array(a) + k[..., None] * np.array(b - a) + (R * np.cos(t))[..., None] * np.array(e1) + (R * np.sin(t))[..., None] * np.array(e2)
    return grid("joint", P, mat, wrap=True, attrs={"edge": smooth(-saw, -.10, -.02), "dirt": smooth(saw, .90, .97)})


def raised_arm(mat, mail):
    """His right arm: the elbow at his side, the forearm forward, the open hand up. Gives back where the fire burns"""
    shoulder, elbow, wrist = Vector((-2.35, .02, -2.6)), Vector((-2.72, -.75, -4.75)), Vector((-1.75, -3.30, -3.72))
    joint(shoulder, elbow, .60, .54, mail, 14)
    primitive("uv_sphere_add", mat, tuple(elbow), scale=(1.0, 1.0, 1.0), segments=64, ring_count=32, radius=.60)
    joint(elbow, elbow.lerp(wrist, .62), .60, .50, mat, 4)
    joint(elbow.lerp(wrist, .50), wrist, .60, .40, mat, 2)
    f = (wrist - elbow).normalized()
    side = f.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(f).normalized()
    f = (f * .92 + up * .10).normalized()
    palm = wrist + f * .55
    joint(wrist - f * .06, wrist + f * .30, .36, .34, mat, 3)
    o = primitive("uv_sphere_add", mat, tuple(palm), segments=64, ring_count=32, radius=1)            # the palm, a flat egg
    from mathutils import Matrix
    M = Matrix((side, f, up)).transposed()
    o.rotation_euler, o.scale = M.to_euler(), (.44, .50, .17)
    turn = lambda v, about, deg: Matrix.Rotation(math.radians(deg), 3, about) @ v
    for i, (at, fan, long, curl) in enumerate(((-.33, 15, .92, (12, 34, 34)), (-.11, 4, 1.04, (8, 28, 32)), (.11, -6, 1.00, (14, 34, 34)), (.32, -18, .84, (22, 38, 34)))):
        p, d = palm + side * at + f * .40 + up * .02, turn(f, up, fan)
        axis = d.cross(up).normalized()
        for j, (part, r0, r1) in enumerate(((.46, .125, .115), (.32, .112, .10), (.26, .098, .055))):
            d = turn(d, axis, curl[j])
            q = p + d * long * part
            primitive("uv_sphere_add", mat, tuple(p), segments=28, ring_count=16, radius=r0 * 1.12)
            joint(p, q, r0, r1, mat, 2, j == 2)
            p = q
    p, d = palm - side * .36 - f * .16, turn(turn(f, up, 58), f, 20)
    for j, (part, r0, r1) in enumerate(((.40, .15, .13), (.32, .125, .11), (.27, .105, .06))):
        d = turn(d, side, 24)
        q = p + d * part
        primitive("uv_sphere_add", mat, tuple(p), segments=28, ring_count=16, radius=r0 * 1.1)
        joint(p, q, r0, r1, mat, 2, j == 2)
        p = q
    return palm + up * .55 + f * .15


def figure(arms=(1, -1), long=5.6, look=(0, -1, 0), head=(0, 0)):
    """The whole man; the cloth falls over a hidden dummy, which is taken away afterwards"""
    cloth = wool("wool")
    dummy = plain("dummy", (0, 0, 0), 1.)
    d = [primitive("uv_sphere_add", dummy, at, scale=k, segments=48, ring_count=32, radius=1) for at, k in (
        ((0, .06, .12), (.93, 1.06, 1.42)), ((0, .10, -1.7), (.80, .74, 1.0)), ((0, .14, -3.6), (1.86, 1.16, 2.5)), ((1.72, .06, -2.42), (1.16, 1.10, 1.04)), ((-1.72, .06, -2.42), (1.16, 1.10, 1.04)), ((2.6, 0, -4.2), (.72, .72, 1.9)), ((-2.6, 0, -4.2), (.72, .72, 1.9)))]
    for o in d:
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        o.select_set(False)
    drape([hood_sheet(cloth), cape_sheet(cloth, long)], d)
    cowl(cloth)
    for o in d:
        bpy.data.objects.remove(o)
    mask(steel("steel"))
    glow = eyes(look)
    body(cloth, arms)
    if any(head):  # the head turns and bows inside the loose neck cloth
        from mathutils import Matrix
        T = Matrix.Translation((0, .1, -1.1))
        M = T @ Matrix.Rotation(math.radians(head[0]), 4, "Z") @ Matrix.Rotation(math.radians(head[1]), 4, "X") @ T.inverted()
        for o in bpy.data.objects:
            if o.name.split(".")[0] in ("mask", "hood", "lid", "eyeball", "inside"):
                o.matrix_world = M @ o.matrix_world
    return glow


GREEN, GOLD = (.16, 1., .38), (1., .66, .26)
if VIEW == "mask":  # only to look at the steel
    mask(steel("steel"))
    eyes()
    a = math.radians(arg("turn", 0.))
    at = (9 * math.sin(a), -9 * math.cos(a), .3)
    light("AREA", (-4, -3, 2.5), (0, -.5, 0), 260, GREEN, 2)
    light("AREA", (4, -4, 3), (0, -.5, 0), 300, (1, .86, .70), 1.6)
    light("AREA", (0, 3.5, 3), (0, 0, .4), 300, GREEN, 3)
    camera(at, (0, -.35, .02), 100, 1000, 1200)
    render(f"mask-{arg('turn', 0.):.0f}", False)
elif VIEW == "hero":  # from the front, waist up, without a background: the page puts the hall and its title behind him
    figure()
    light("AREA", (-3.2, 4.4, 4.6), (-.6, 0, -.6), 1500, GREEN, 3)              # the tall window behind him
    light("AREA", (3.4, 4.2, 4.2), (.6, 0, -.8), 1300, (.55, 1., .40), 3)
    light("AREA", (-7.5, -.2, -1.0), (-1.2, -.4, -1.8), 620, GOLD, 1.2)         # fire bowls left and right
    light("AREA", (7.5, .2, -1.0), (1.2, -.4, -1.8), 620, GOLD, 1.2)
    light("AREA", (-2.6, -7.5, 3.4), (0, -.6, -.6), 210, (.72, 1., .84), 2.4)   # just enough to read the mask
    light("AREA", (1.6, -6.0, -3.6), (0, -.8, -.4), 60, GOLD, 1.2)
    camera((0, -15.5, .15), (0, -.4, -1.45), 80, 2000, 2000)
    render("hero")
elif VIEW == "side":  # he looks into the green fire in his hand; the fire itself is painted in by finish.py, where this script writes its place
    figure(arms=(1,), look=(-.10, -.90, -.40), head=(-24, 9))
    fire = raised_arm(steel("gauntlet", (.20, .21, .205)), steel("mail2", (.12, .125, .12), scale=2))
    for h, p in ((.45, 105), (1.2, 82), (2.1, 40)):
        light("POINT", tuple(fire + Vector((0, 0, h))), (0, 0, 0), p, (.10, 1., .30)).data.shadow_soft_size = .30
    light("AREA", (-2.5, 6.5, 5.0), (-.4, .2, -.8), 900, (.30, 1., .48), 3)
    light("AREA", (-9, .5, 5.2), (-.6, -.2, -.6), 170, (.62, 1., .78), 3)
    a = math.radians(-60)
    cam = camera((15 * math.sin(a), -15 * math.cos(a), .4), (-.55, -1.3, -1.28), 45, 2560, 1326, shift=(-.13, .0))
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update()
    q, top = world_to_camera_view(S, cam, fire), world_to_camera_view(S, cam, fire + Vector((0, 0, 1)))
    (OUT / "side.txt").write_text(f"{q.x:.4f} {1 - q.y:.4f} {top.y - q.y:.4f}")
    render("side")
elif VIEW == "back":  # from behind, down to the floor: he stands small in the castle's rooms
    cloth = wool("wool")
    figure(long=5.6, arms=())
    for o in [o for o in bpy.data.objects if o.name.split(".")[0] in ("cape", "lame", "torso", "belt", "clasp", "cowl", "Torus", "Cube") or o.name.startswith("Sphere")]:
        bpy.data.objects.remove(o)
    long_cloak(cloth)
    light("AREA", (0, -11, 7), (0, 0, -2), 4200, (.62, 1., .74), 5)
    light("AREA", (-9, -5, 4), (0, 0, -3), 1700, GREEN, 3)
    light("AREA", (9, -5, 4), (0, 0, -3), 1700, GREEN, 3)
    light("AREA", (-13, 7, 5), (0, 0, -4), 3000, (.50, 1., .66), 1.5)          # from the side, so every fold has a bright and a dark half
    light("AREA", (13, 5, 1), (0, 0, -5), 1100, (.9, .95, .6), 1.5)
    camera((0, 34, -1.0), (0, 0, -4.7), 78, 1400, 2100)
    render("back")
elif VIEW == "close":  # his face in the dark, for the last words of the page
    figure(look=(-.42, -.9, -.02))
    light("AREA", (4.2, 3.2, 3.6), (.3, -.2, .3), 900, GREEN, 2)
    light("AREA", (-3.4, -2.4, 1.6), (0, -.7, .1), 150, (.40, 1., .55), .9)
    light("AREA", (3.6, -5.0, -1.4), (0, -.7, -.2), 95, GOLD, .8)
    a = math.radians(-30)
    camera((8.6 * math.sin(a), -8.6 * math.cos(a), .10), (0, -.35, .12), 52, 2560, 1100, .7, shift=(-.20, 0))
    render("close")
elif VIEW == "eye":  # the opening film: light finds the mask, the eyes wake, and we fall into one of them. --tall for phones
    glow = figure()
    N, tall = 96, "--tall" in A
    move = light("AREA", (-6, -2, 2), (0, -.5, 0), 0, GREEN, .9)
    warm = light("AREA", (5, -3.4, 1.2), (0, -.6, 0), 0, (1., .74, .42), 1.0)
    rim = light("AREA", (3.2, 3.4, 3.6), (.2, -.2, .5), 0, GREEN, 2.5)
    cam = camera((0, -8, 0), (0, 0, 0), 60, *((864, 1536) if tall else (1920, 1080)))
    c, target = cam.data, Vector((.345, -.69, .262))
    c.dof.use_dof, c.clip_start = True, .004
    sm = lambda v, a, b: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (v - a) / (b - a))))
    for f in range(N):
        fr, w = f + 1, sm(f, 0, 58)
        a = math.radians(-150 + 118 * w)                                                            # the green light walks around him
        move.location = (6.2 * math.sin(a), -6.2 * math.cos(a) * .8, 2.2 - .6 * w)
        move.rotation_euler = (Vector((0, -.5, .05)) - move.location).to_track_quat("-Z", "Y").to_euler()
        move.data.energy, warm.data.energy, rim.data.energy = 330 * sm(f, 0, 14), 130 * sm(f, 22, 56), 300 * sm(f, 0, 20)
        glow.default_value = .012 + .24 * sm(f, 44, 56) + .16 * sm(f, 70, 92)
        dive = sm(f, 54, 95) ** 1.25
        far = (12.5 if tall else 7.6) - 1.0 * w
        d = far ** (1 - dive) * .062 ** dive                                                        # always the same share closer, so it feels like falling
        k = sm(f, 52, 78)
        at = Vector((0, -.45, .06)).lerp(target, k)
        way = Vector((.10 - .10 * w, -1, -.06 + .06 * w)).lerp(Vector((0, -1, 0)), k).normalized()
        cam.location = at + way * d
        cam.rotation_euler = (at - cam.location).to_track_quat("-Z", "Y").to_euler()
        c.lens, c.dof.focus_distance, c.dof.aperture_fstop = 60 - 14 * k, max(.05, d - .16 * (1 - k)), 1.2 + 26 * dive ** 3
        for o, props in ((move, ("location", "rotation_euler")), (cam, ("location", "rotation_euler")), (move.data, ("energy",)), (warm.data, ("energy",)), (rim.data, ("energy",)), (c, ("lens", "dof.focus_distance", "dof.aperture_fstop"))):
            for q in props:
                o.keyframe_insert(q, frame=fr)
        glow.keyframe_insert("default_value", frame=fr)
    S.render.use_motion_blur, S.render.motion_blur_shutter = True, .35
    S.render.use_persistent_data = True
    folder = OUT / ("eye-tall" if tall else "eye")
    folder.mkdir(exist_ok=True)
    S.render.image_settings.file_format, S.render.image_settings.color_mode = "PNG", "RGB"
    for f in ([int(v) for v in arg("only", "").split(",")] if "--only" in A else range(N)):
        S.frame_set(f + 1)
        S.render.filepath = str(folder / f"{f:03d}.png")
        bpy.ops.render.render(write_still=True)
