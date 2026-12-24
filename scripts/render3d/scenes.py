"""3D scenes behind the "What I do" and "Tools I use" cards, rendered with Blender (pip install bpy).

The keyboard scenes read their labels from $CAPS (made by keycaps.py).

    python scenes.py SCENE OUT_DIR [--frames 0,12] [--samples 32]
"""
import argparse
import math
import os
import random

import bpy
from mathutils import Vector

N = 40  # frames in a loop
W, H = 704, 336
TAU = math.tau


# ------------------------------------------------------------- helpers
def mat(name, color, rough=.3, metal=0., coat=0., emit=0., trans=0.):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = .06
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["Emission Color"].default_value = (*color, 1)
    b.inputs["Emission Strength"].default_value = emit
    return m


def setm(m, color=None, emit=None):
    b = m.node_tree.nodes["Principled BSDF"]
    if color:
        b.inputs["Base Color"].default_value = (*color, 1)
        b.inputs["Emission Color"].default_value = (*color, 1)
    if emit is not None:
        b.inputs["Emission Strength"].default_value = emit


RED, WHITE, INK, GREY = (.8, .006, .02), (.86, .85, .85), (.006, .004, .005), (.55, .47, .48)


def finish(o, m, parent=None):
    o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = True
    o.parent = parent
    return o


def box(size, loc, m, parent=None, r=.05, seg=5, flat=False):
    """Rounded box. flat=True rounds only the outline seen from the front (Y axis) by r."""
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if flat:
        o.data.attributes.new("bevel_weight_edge", "FLOAT", "EDGE")
        for e in o.data.edges:
            a, b = (o.data.vertices[i].co for i in e.vertices)
            o.data.attributes["bevel_weight_edge"].data[e.index].value = 1. if abs(a.y - b.y) > 1e-4 else 0.
        c = o.modifiers.new("corner", "BEVEL")
        c.limit_method, c.width, c.segments = "WEIGHT", min(r, min(size[0], size[2]) * .485), 12
        r = min(size[1] * .3, size[2] * .12, .03)
    b = o.modifiers.new("bevel", "BEVEL")
    b.width, b.segments, b.limit_method, b.angle_limit = r, seg, "ANGLE", math.radians(40)
    n = o.modifiers.new("n", "WEIGHTED_NORMAL")
    n.keep_sharp = True
    o.location = loc
    return finish(o, m, parent)


def ball(r, loc, m, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=48, ring_count=24)
    o = bpy.context.object
    o.location = loc
    return finish(o, m, parent)


def rod(a, b, r, m, parent=None):
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=(b - a).length, vertices=16)
    o = bpy.context.object
    o.location = (a + b) / 2
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return finish(o, m, parent)


def empty(rot=(0, 0, 0), loc=(0, 0, 0)):
    o = bpy.data.objects.new("rig", None)
    bpy.context.collection.objects.link(o)
    o.rotation_euler = [math.radians(a) for a in rot]
    o.location = loc
    return o


def outline(points, thick, m, parent=None, bevel=.05):
    """Extrude a closed 2D outline with rounded edges."""
    c = bpy.data.curves.new("o", "CURVE")
    c.dimensions, c.fill_mode, c.extrude, c.bevel_depth, c.bevel_resolution, c.offset = "2D", "BOTH", thick / 2, bevel, 5, -bevel
    s = c.splines.new("POLY")
    s.points.add(len(points) - 1)
    for p, (x, y) in zip(s.points, points):
        p.co = (x, y, 0, 1)
    s.use_cyclic_u = True
    o = bpy.data.objects.new("o", c)
    bpy.context.collection.objects.link(o)
    c.materials.append(m)
    o.parent = parent
    return o


def ease(t, a, b):
    """Smooth 0 to 1 as t goes from a to b."""
    t = min(1, max(0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def light(kind_size, energy, loc, target=(0, 0, .6), color=(1, 1, 1)):
    d = bpy.data.lights.new("l", "AREA")
    d.size, d.energy, d.color = kind_size, energy, color
    o = bpy.data.objects.new("l", d)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.collection.objects.link(o)


def studio(cam, target, lens=60, floor=0., world=.54):
    s = bpy.context.scene
    d = bpy.data.cameras.new("c")
    d.lens = lens
    o = bpy.data.objects.new("c", d)
    o.location = cam
    o.rotation_euler = (Vector(target) - Vector(cam)).to_track_quat("-Z", "Y").to_euler()
    d.dof.use_dof, d.dof.focus_distance, d.dof.aperture_fstop = True, (Vector(target) - Vector(cam)).length, 1.6
    bpy.context.collection.objects.link(o)
    s.camera = o
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (1, .97, .97, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = world
    s.world = w
    light(3, 235, (-4, -4, 6.5))
    light(1.2, 70, (5, -2, 4), color=(1, .9, .9))
    light(4, 90, (1, 5, 5))
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, floor))
    bpy.context.object.is_shadow_catcher = True


# -------------------------------------------------------------- scenes
def design():
    white, ink, red, grey = mat("w", WHITE, .32, coat=.5), mat("i", INK, .22, coat=1), mat("r", RED, .2, coat=1), mat("g", GREY, .4)
    rig = empty((-16, 0, 24), (0, 0, 1.42))
    box((4.5, .14, 2.5), (0, 0, 0), white, rig, .22, flat=True)
    box((4.5, .06, .3), (0, -.075, 1.08), mat("bar", (.8, .74, .75), .35), rig, .1, flat=True)
    for i, c in enumerate((red, grey, ink)):
        ball(.055, (-2.02 + i * .19, -.11, 1.08), c, rig)
    box((1.35, .12, 1.7), (-1.35, -.12, -.12), ink, rig, .14, flat=True)
    sun = ball(.3, (-1.35, -.2, .1), red, rig)
    box((2.1, .1, .2), (.75, -.11, .6), ink, rig, .1, flat=True)
    box((2.3, .08, .12), (.85, -.1, .24), grey, rig, .06, flat=True)
    box((1.8, .08, .12), (.6, -.1, .0), grey, rig, .06, flat=True)
    btn = box((1.35, .2, .46), (.38, -.17, -.6), red, rig, .23, flat=True)
    cur = outline([(0, 0), (0, -.92), (.22, -.72), (.37, -1.05), (.53, -.98), (.38, -.66), (.68, -.64)], .1, ink, rig, .025)
    cur.rotation_euler = (math.radians(90), 0, 0)
    studio((0, -9.2, 3.0), (.1, 0, 1.3), 47)

    def step(t):
        go = ease(t, .08, .38) - ease(t, .68, .98)
        press = ease(t, .42, .48) - ease(t, .54, .62)
        btn.location.y = -.17 + .1 * press
        cur.location = (1.75 - 1.15 * go, -.62 + .1 * press + .12 * (1 - go), .55 - 1.12 * go)
        sun.location.z = .1 + .16 * math.sin(TAU * t)
        rig.rotation_euler[2] = math.radians(24 + 5 * math.sin(TAU * t))
    return step


def ml():
    rnd = random.Random(3)
    edge = mat("e", (.4, .33, .34), .4)
    rig = empty((0, 0, 0), (0, 0, 1.5))
    cols = [(-2.7, 3), (-.95, 4), (.95, 4), (2.7, 2)]
    nodes = [[Vector((x, .38 * math.sin(i * 2.1 + c), (i - (n - 1) / 2) * .74)) for i in range(n)] for c, (x, n) in enumerate(cols)]
    mats = [mat(f"n{c}", INK, .12, coat=1) for c in range(4)]
    for c, col in enumerate(nodes):
        for p in col:
            ball(.23, p, mats[c], rig)
    pairs = [[(a, b) for a in nodes[c] for b in nodes[c + 1]] for c in range(3)]
    for layer in pairs:
        for a, b in layer:
            rod(a, b, .016, edge, rig)
    spark = mat("s", (1, .01, .03), .3, emit=1.3)
    sparks = [(c, a, b, ball(.07, a, spark, rig)) for c in range(3) for a, b in rnd.sample(pairs[c], 6 if c < 2 else 5)]
    studio((0, -10.2, 3.3), (0, 0, 1.38), 50)

    def step(t):
        rig.rotation_euler[2] = math.radians(16 * math.sin(TAU * t))
        for c in range(4):  # each layer lights up as the signal arrives
            d = (t - (.04 + c * .25)) % 1
            on = max(0, 1 - d / .28) if d < .5 else max(0, 1 - (1 - d) / .05)
            setm(mats[c], tuple(w + (r - w) * on for w, r in zip(INK, RED)), .35 * on)
        for c, a, b, o in sparks:
            k = (t - (.04 + c * .25)) / .25
            o.hide_render = not 0 <= k <= 1
            o.location = a.lerp(b, ease(k, 0, 1))
    return step


def laptop():
    alu, dark, red = mat("a", (.66, .65, .66), .3, metal=.95), mat("d", (.02, .018, .02), .38), mat("r", RED, .15, coat=1)
    rig = empty((0, 0, -20), (-.45, .1, 0))
    box((3.5, 2.3, .13), (0, 0, .1), alu, rig, .06)
    box((3.2, 1.12, .02), (0, .32, .165), mat("well", (.3, .29, .3), .5, metal=.6), rig, .008)
    keys = []
    for row in range(5):
        for col in range(13):
            if row == 0 and 3 < col < 9:
                continue
            keys.append(box((.205, .18, .05), (-1.47 + col * .245, -.12 + row * .22, .19), dark, rig, .02, 2))
    box((1.16, .18, .05), (0, -.12, .19), dark, rig, .02, 2)
    box((1.15, .58, .012), (0, -.76, .17), mat("pad", (.55, .54, .55), .25, metal=.8), rig, .005)
    lid = empty((-17, 0, 0), (0, 1.13, .16))
    lid.parent = rig
    box((3.5, .09, 2.25), (0, 0, 1.13), alu, lid, .12, flat=True)
    box((3.34, .02, 2.07), (0, -.05, 1.13), mat("scr", (.012, .008, .01), .12, coat=1), lid, .07, flat=True)
    glow = {"r": mat("cr", (1, .01, .035), emit=1.2), "w": mat("cw", (1, .95, .95), emit=1.), "g": mat("cg", (.32, .2, .22), emit=.7)}
    plan = ["r.6 w.9", " w.5 g.7 r.3", " g1.1", "  r.4 w.8 g.4", "  w1.0 r.35", " g.6 w.5", "r.35", "r.5 w1.1"]
    tokens, z = [], 1.93
    for line in plan:
        x = -1.45 + .22 * (len(line) - len(line.lstrip()))
        for tok in line.split():
            L = float(tok[1:]) * .9
            tokens.append((x, L, box((1, .012, .085), (x, -.068, z), glow[tok[0]], lid, .004, 1)))
            x += L + .1
        z -= .23
    total = sum(L for _, L, _ in tokens)
    # mug
    prof = [(0, 0), (.36, 0), (.42, .05), (.43, .86), (.405, .9), (.37, .86), (.36, .12), (0, .1)]
    verts, faces, S = [], [], 64
    for r, h in prof:
        verts += [(r * math.cos(TAU * i / S), r * math.sin(TAU * i / S), h) for i in range(S)]
    for j in range(len(prof) - 1):
        faces += [(j * S + i, j * S + (i + 1) % S, (j + 1) * S + (i + 1) % S, (j + 1) * S + i) for i in range(S)]
    me = bpy.data.meshes.new("mug")
    me.from_pydata(verts, [], faces)
    mug = bpy.data.objects.new("mug", me)
    bpy.context.collection.objects.link(mug)
    finish(mug, red)
    sub = mug.modifiers.new("s", "SUBSURF")
    sub.levels = sub.render_levels = 2
    mug.location = (2.35, -.75, 0)
    bpy.ops.mesh.primitive_torus_add(major_radius=.25, minor_radius=.06, major_segments=48, minor_segments=20)
    h = bpy.context.object
    h.rotation_euler, h.location = (math.radians(90), 0, 0), (2.83, -.75, .47)
    finish(h, red)
    bpy.ops.mesh.primitive_cylinder_add(radius=.37, depth=.02, vertices=64, location=(2.35, -.75, .72))
    finish(bpy.context.object, mat("coffee", (.03, .009, .004), .08))
    studio((.25, -9.2, 4.6), (.3, .1, 1.08), 47)
    base = [k.location.z for k in keys]

    def step(t):
        shown = total * min(1, t / .8) * (1 if t < .94 else 0)
        for x, L, o in tokens:
            k = min(L, max(0, shown))
            shown -= L
            o.hide_render = k < .02
            o.scale.x, o.location.x = max(k, .02), x + k / 2
        r = random.Random(int(t * N) // 2)
        down = set(r.sample(range(len(keys)), 3)) if t < .8 else ()
        for i, k in enumerate(keys):
            k.location.z = base[i] - (.028 if i in down else 0)
    return step


def side(p, q, tab):
    """Points from p to q. tab=1 bulges to the left of travel, -1 to the right, 0 is straight."""
    p, q = Vector(p), Vector(q)
    if not tab:
        return [tuple(p)]
    d = (q - p).normalized()
    n = Vector((-d.y, d.x)) * tab
    mid, r, off = (p + q) / 2, .3, .24
    a0 = math.asin(-off / r * .82)
    pts = [tuple(p)]
    steps = 28
    for i in range(steps + 1):
        a = math.pi - a0 + (2 * a0 - math.pi) * i / steps
        pts.append(tuple(mid + d * r * math.cos(a) + n * (off + r * math.sin(a))))
    # soften the neck where the tab meets the edge
    a, b = Vector(pts[1]), Vector(pts[-1])
    return [pts[0], tuple(a - d * .1 - n * (off + r * math.sin(math.pi - a0)))] + pts[1:] + [tuple(b + d * .1 - n * (off + r * math.sin(a0)))]


def puzzle():
    white, ink = mat("w", (.9, .88, .88), .22, coat=1), mat("i", INK, .16, coat=1)
    s, gap = 1.05, .012
    # clockwise, so "left of travel" is outside the piece
    A = side((-s, -s), (-s, s), 0) + side((-s, s), (s, s), 1) + side((s, s), (s, -s), 1) + side((s, -s), (-s, -s), -1)
    B = side((-s, -s), (-s, s), -1) + side((-s, s), (s, s), -1) + side((s, s), (s, -s), 0) + side((s, -s), (-s, -s), 1)
    rig = empty((38, 0, 0), (0, 0, 1.25))
    a, b = outline(A, .26, white, rig, .05), outline(B, .26, ink, rig, .05)
    studio((0, -9.2, 3.6), (0, 0, 1.12), 45, world=.48)

    def step(t):
        k = ease(t, .1, .42) - ease(t, .78, 1)
        bump = math.sin(math.pi * min(1, max(0, (t - .42) / .12))) * .05
        o = 1 - k
        a.location = (-s - gap - .62 * o, 0, bump)
        b.location = (s + gap + .62 * o, .12 * o, .55 * o + bump)
        a.rotation_euler = (0, math.radians(10 * o), math.radians(9 * o))
        b.rotation_euler = (math.radians(-8 * o), math.radians(-14 * o), math.radians(-15 * o))
        rig.rotation_euler[2] = math.radians(6 * math.sin(TAU * t))
    return step


def keyboard(name, cols, count):
    """Red keyboard, one white key per tool. 1 unit is 62 card pixels."""
    folder = os.path.join(os.environ.get("CAPS", "caps"))
    cap, case, well = mat("cap", (.84, .83, .83), .42), mat("case", RED, .2, coat=1), mat("well", (.12, .002, .006), .5)
    kw, kd, rows = 6.0 / cols, 1.2, math.ceil(count / cols)
    box((6.42, rows * kd + .42, .5), (0, 0, .25), case, r=.16, seg=8)
    box((6.08, rows * kd + .08, .02), (0, 0, .5), well, r=.008)
    keys = []
    for i in range(count):
        row, col = divmod(i, cols)
        inrow = min(cols, count - row * cols)
        x, y = (col - (inrow - 1) / 2) * kw, ((rows - 1) / 2 - row) * kd
        rig = empty(loc=(x, y, 0))
        w, d = kw - .09, kd - .09
        o = box((w, d, .42), (0, 0, .74), cap, rig, .09, 6)
        for v in o.data.vertices:  # taper towards the top, like a real keycap
            if v.co.z > 0:
                v.co.x -= math.copysign(.055, v.co.x)
                v.co.y -= math.copysign(.055, v.co.y)
        bpy.ops.mesh.primitive_plane_add(size=1)
        face = bpy.context.object
        face.scale, face.location, face.parent = ((372 / cols - 14) / 62, 64 / 62, 1), (0, 0, .952), rig
        m = mat(f"face{i}", (1, 1, 1), .42)
        nt = m.node_tree
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(os.path.abspath(f"{folder}/{name}_{i}.png"))
        b = nt.nodes["Principled BSDF"]
        nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
        nt.links.new(tex.outputs["Alpha"], b.inputs["Alpha"])
        b.inputs["Specular IOR Level"].default_value = .12
        face.data.materials.append(m)
        face.visible_shadow = False
        keys.append(rig)
    studio((0, -6.6, 14.9), (0, -.06, .35), 76, world=.55)

    def step(t):
        for i, k in enumerate(keys):
            d = (t - i / count + .5) % 1 - .5
            k.location.z = -.2 * ease(d, -.05, .0) * (1 - ease(d, .05, .13))
    return step


def frontend():
    return keyboard("frontend", 3, 6)


def cloud():
    return keyboard("cloud", 3, 5)


def backend():
    return keyboard("backend", 5, 10)


def mlkeys():
    return keyboard("mlkeys", 4, 8)


# -------------------------------------------------------------- render
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scene", choices=["design", "ml", "laptop", "puzzle", "frontend", "cloud", "backend", "mlkeys"])
    ap.add_argument("out")
    ap.add_argument("--frames", default="")
    ap.add_argument("--samples", type=int, default=20)
    a = ap.parse_args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    step = globals()[a.scene]()
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.samples, s.cycles.use_denoising, s.cycles.denoiser = a.samples, True, "OPENIMAGEDENOISE"
    s.cycles.max_bounces, s.cycles.seed = 5, 1
    s.render.resolution_x, s.render.resolution_y, s.render.film_transparent = W, H, True
    s.render.use_persistent_data = True
    s.view_settings.view_transform = "Standard"
    s.render.image_settings.file_format, s.render.image_settings.color_mode = "PNG", "RGBA"
    os.makedirs(a.out, exist_ok=True)
    for f in ([int(x) for x in a.frames.split(",")] if a.frames else range(N)):
        step(f / N)
        s.render.filepath = os.path.join(os.path.abspath(a.out), f"{a.scene}_{f:02d}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
