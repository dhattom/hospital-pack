"""Pecas da area externa: letreiros, ambulancia, heliponto, telhado, postes e plantas. Frente para -y, origem no centro da base."""
import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector, noise

from kit import Piece


# ---------- formas extras ----------
def text(p, s, h, c, sw, d=.12, rot=0, mat=0, bold=.012, flat=False, gap=1.07):
    """Letras em relevo, com a fonte livre que vem no Blender. h: altura da maiuscula; c: centro; rot: giro em z."""
    cu = bpy.data.curves.new("txt", "FONT")
    cu.body, cu.align_x, cu.align_y, cu.space_character = s, "CENTER", "CENTER", gap
    cu.size, cu.extrude, cu.offset, cu.resolution_u = h / .7, d / 2, bold * h, 2
    o = bpy.data.objects.new("txt", cu)
    bpy.context.scene.collection.objects.link(o)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    bpy.data.curves.remove(cu)
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0005)
    xs, ys = [v.co.x for v in bm.verts], [v.co.y for v in bm.verts]
    bm.transform(Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, 0)))
    e = Euler((0 if flat else math.pi / 2, 0, math.radians(rot)))
    p.add(bm, sw, Matrix.Translation(c) @ e.to_matrix().to_4x4(), mat)
    return max(xs) - min(xs)


def prism(p, prof, w, sw, x=0, b=.06, seg=2):
    """Perfil (y, z) estendido em x."""
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x - w / 2, y, z)) for y, z in prof])
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(w, 0, 0), verts=[g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)])
    if b:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=seg, profile=.5, affect="EDGES")
    p.add(bm, sw, Matrix())


def leaves(p, centers, n, size, rnd, sw=("leaf", "leaf_d", "leaf_l")):
    """Folhas soltas na casca de varias bolas: centers = [(centro, raio)]."""
    for k, name in enumerate(sw):
        bm = bmesh.new()
        for i in range(n // len(sw)):
            c, r = rnd.choice(centers)
            d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1) + .25)).normalized()
            q = Vector(c) + d * r * rnd.uniform(.82, 1.12)
            m = Matrix.Translation(q) @ (d + Vector((rnd.uniform(-.8, .8), rnd.uniform(-.8, .8), rnd.uniform(-.2, .9)))).to_track_quat("Z", "Y").to_matrix().to_4x4()
            a, s = rnd.uniform(0, 6.28), size * rnd.uniform(.7, 1.25)
            bm.faces.new([bm.verts.new(m @ Vector((math.cos(a + t) * s * f, math.sin(a + t) * s * f, g))) for t, f, g in ((0, 1, -.12 * s), (1.57, .5, .05), (3.14, .9, -.1 * s), (4.71, .5, .05))])
        p.add(bm, name, Matrix())


def blob(p, c, r, sw, seed, sub=2):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    for v in bm.verts:
        v.co *= 1 + .28 * noise.noise(v.co * (1.6 / r) + Vector((seed, 0, 0)))
    p.add(bm, sw, Matrix.Translation(c))


# ---------- letreiros ----------
def letters(name, s, h, sw, d=.25):
    p = Piece(name)
    text(p, s, h, (0, -d / 2, 0), sw, d, gap=1.16)
    return p


def plate(name, s, w, h, th, back="teal", front="white", post=0):
    """Placa com letras em relevo. post: altura do poste; 0 = placa de parede."""
    p = Piece(name)
    z = post
    p.box((0, -.08, z), (w, .16, h), back, .03)
    ls = s.split("\n")
    for i, t in enumerate(ls):
        text(p, t, th, (0, -.17, z + ((len(ls) - 1) / 2 - i) * th * 1.75), front, .06)
    if post:
        p.cyl((0, .08, (post + h / 2) / 2), .11, post + h / 2, "steel", n=12)
        p.cyl((0, .08, .06), .35, .12, "steel", n=16)
    return p


def h_emblem(s=4.4):
    """H branco em fundo azul."""
    p = Piece("sign_h_emblem")
    p.box((0, -.15, 0), (s, .3, s), "blue", .12, seg=3)
    for x in (-.24, .24):
        p.box((x * s, -.34, 0), (s * .15, .12, s * .64), "white", .02)
    p.box((0, -.34, 0), (s * .34, .12, s * .15), "white", .02)
    return p


def monument_sign():
    """Totem baixo da entrada, dos dois lados."""
    p = Piece("monument_sign")
    p.box((0, 0, .5), (17, 2.6, 1), "offwhite", .08)
    p.box((0, 0, 4.1), (16, 1.5, 6.2), "white", .06)
    p.box((0, 0, 7.35), (16.4, 1.8, .35), "dark", .05)
    p.box((0, 0, 1.9), (16.04, 1.56, 1.4), "red", .03)
    for s, r in ((-1, 0), (1, 180)):
        y = s * .78
        p.box((s * 5.6, y, 5), (3, .16, 3), "blue", .06)
        for x in (-.72, .72):
            p.box((s * 5.6 + x, y + s * .1, 5), (.45, .1, 1.95), "white", .01)
        p.box((s * 5.6, y + s * .1, 5), (1.1, .1, .45), "white", .01)
        text(p, "RIDGEVIEW", 1.35, (s * -1.9, y, 5.55), "teal", .16, r)
        text(p, "Medical Center", .85, (s * -1.9, y, 3.9), "teal", .16, r)
        text(p, "EMERGENCY", .75, (0, y + s * .03, 1.9), "white", .16, r)
    return p


# ---------- ambulancia ----------
def ambulance():
    """8 de largura (9,3 com espelhos), 21 de comprimento. Frente para -y."""
    p = Piece("ambulance")
    p.box((0, 3.6, 1.55), (6.8, 13.4, .7), "dark", .05)
    p.box((0, -6.5, 1.5), (6.4, 7.4, .6), "dark", .05)
    p.box((0, 3.5, 5.35), (8, 14, 7.1), "white", .16, seg=3)
    prism(p, [(-3.4, 1.7), (-9.9, 1.7), (-10.25, 2.1), (-10.25, 3.7), (-9.95, 4.25), (-7.7, 4.85), (-5.45, 7.75), (-4.9, 8.0), (-3.4, 8.0)], 7, "white", b=.14, seg=3)
    prism(p, [(-7.62, 5.0), (-7.76, 4.94), (-5.56, 7.76), (-5.42, 7.66)], 6.1, "black", b=.02)       # para-brisa
    for s in (-1, 1):
        prism(p, [(-7.1, 5.0), (-4.1, 5.0), (-4.1, 7.35), (-5.4, 7.35)], .06, "black", s * 3.5, .02)  # janela
        p.box((s * 3.51, -3.95, 4.6), (.04, .05, 5.4), "grey", 0)
        p.box((s * 3.51, -7.35, 3.6), (.04, .05, 3), "grey", 0)
        p.box((s * 3.55, -4.5, 4.45), (.12, .6, .16), "chrome", .03)
        p.tube([(s * 3.45, -7.0, 5.2), (s * 4.0, -7.2, 5.5), (s * 4.25, -7.2, 5.5)], .07, "dark", bend=.1)
        p.box((s * 4.3, -7.2, 5.9), (.62, .3, 1.35), "dark", .1)
        p.box((s * 4.3, -7.04, 5.9), (.46, .03, 1.1), "mirror", 0)
        # faixa e letreiro
        p.box((s * 4.0, 3.5, 3.75), (.05, 13.8, 1.15), "teal", .01)
        p.box((s * 4.0, 3.5, 2.95), (.05, 13.8, .22), "red", .01)
        p.box((s * 3.5, -6.9, 3.75), (.05, 5.9, .75), "teal", .01)
        p.box((s * 3.5, -6.9, 3.15), (.05, 5.9, .18), "red", .01)
        r = 90 * s
        text(p, "AMBULANCE", 1.25, (s * 4.0, 4.6, 6.15), "red", .08, r)
        text(p, "RIDGEVIEW MEDICAL CENTER", .42, (s * 4.03, 5.0, 3.78), "white", .06, r)
        # compartimentos
        for y0, y1, z0, z1 in ((-2.9, -.6, 2.2, 8.2), (8.5, 10.1, 2.2, 5.1)):
            for a, b, c, d in ((y0, y0 + .05, z0, z1), (y1 - .05, y1, z0, z1), (y0, y1, z0, z0 + .05), (y0, y1, z1 - .05, z1)):
                p.box((s * 4.015, (a + b) / 2, (c + d) / 2), (.05, b - a, d - c), "grey", 0)
            p.box((s * 4.07, y1 - .35, 4.75), (.1, .22, .6), "chrome", .03)
        for y in (-2.7, 9.7):
            p.box((s * 4.03, y, 8.45), (.14, .9, .5), "red", .05)
        p.box((s * 4.03, 3.5, 8.45), (.14, 1.6, .42), "white", .05, mat=2)
        # rodas
        for y, hub in ((-7.3, 1), (6.9, 1)):
            x = 3.5 if y < 0 else 4
            p.cyl((s * (x - .33), y, 1.65), 1.62, .72, "dark", "x", n=32, b=.02)
            p.cyl((s * (x - .28), y, 1.3), 1.3, .85, "rubber", "x", n=32, b=.12)
            p.cyl((s * (x + .13), y, 1.3), .78, .08, "steel", "x", n=24, b=.03)
            p.cyl((s * (x + .19), y, 1.3), .28, .1, "chrome", "x", n=16, b=.03)
            for k in range(6):
                a = k * math.pi / 3
                p.cyl((s * (x + .16), y + .53 * math.cos(a), 1.3 + .53 * math.sin(a)), .1, .08, "dark", "x", n=8, b=0)
        # farois e lanternas
        p.box((s * 2.75, -10.2, 3.35), (1.15, .3, .7), "chrome", .1)
        p.box((s * 2.75, -10.33, 3.35), (.95, .1, .52), "white", .04, mat=2)
        p.box((s * 3.35, -10.05, 2.75), (.3, .4, .3), "yellow", .05)
        for z, sw in ((3.0, "red"), (3.65, "yellow"), (4.3, "red")):
            p.box((s * 3.55, 10.52, z), (.55, .12, .5), sw, .05)
        p.box((s * 3.3, 10.5, 8.4), (.9, .14, .5), "red", .05)
        p.box((s * 1.1, 10.5, 8.45), (.5, .12, .35), "yellow", .05)
        # portas traseiras
        p.box((s * 1.42, 10.52, 4.95), (2.76, .08, 5.7), "offwhite", .03)
        p.box((s * 1.42, 10.58, 6.3), (1.7, .06, 1.6), "black", .03)
        p.box((s * .3, 10.62, 4.3), (.2, .12, .9), "chrome", .04)
        p.box((s * 1.42, 10.57, 3.5), (2.7, .06, .9), "teal", .01)
    p.box((0, -10.26, 3.0), (3.9, .1, 1.5), "dark", .03)
    for k in range(5):
        p.box((0, -10.33, 2.45 + k * .28), (3.7, .06, .09), "chrome", .01)
    p.box((0, -10.35, 1.75), (7, .5, .75), "steel", .12)
    p.box((0, -10.62, 1.75), (1.6, .05, .42), "white", .02)
    p.box((0, 10.85, 1.6), (7.4, .8, .3), "steel", .05)
    for k in range(6):
        p.box((-3 + k * 1.2, 10.85, 1.77), (.5, .6, .05), "dark", .01)
    text(p, "AMBULANCE", .5, (0, 10.53, 8.38), "red", .06, 180)
    # barra de luz
    p.box((0, -2.7, 9.1), (7, 1.1, .2), "dark", .05)
    for k, sw in enumerate(("red", "red", "white", "blue", "blue")):
        p.box((-2.72 + k * 1.36, -2.7, 9.42), (1.3, .95, .5), sw, .12)
    p.box((0, 5.6, 9.15), (3.4, 3.2, .5), "offwhite", .12)
    return p


# ---------- heliponto e telhado ----------
def flat(p, pts, sw, z=0):
    bm = bmesh.new()
    bm.faces.new([bm.verts.new((x, y, 0)) for x, y in pts])
    ext = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    bmesh.ops.translate(bm, vec=(0, 0, .04), verts=[g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)])
    p.add(bm, sw, Matrix.Translation((0, 0, z)))


def helipad_marks():
    """Pintura do heliponto de 48 x 48."""
    p = Piece("helipad_marks")
    for s in (-1, 1):
        flat(p, [(-22.8, s * 22.4 - .4), (22.8, s * 22.4 - .4), (22.8, s * 22.4 + .4), (-22.8, s * 22.4 + .4)], "white")
        flat(p, [(s * 22.4 - .4, -22), (s * 22.4 + .4, -22), (s * 22.4 + .4, 22), (s * 22.4 - .4, 22)], "white")
        flat(p, [(s * 4.2 - 1.1, -7.5), (s * 4.2 + 1.1, -7.5), (s * 4.2 + 1.1, 7.5), (s * 4.2 - 1.1, 7.5)], "white")
    flat(p, [(-3.1, -1.1), (3.1, -1.1), (3.1, 1.1), (-3.1, 1.1)], "white")
    for k in range(48):
        a, b = k * math.pi / 24, (k + 1) * math.pi / 24
        flat(p, [(r * math.cos(t), r * math.sin(t)) for r, t in ((14.2, a), (15.4, a), (15.4, b), (14.2, b))], "yellow")
    text(p, "RIDGEVIEW", 1.7, (0, -18.8, .02), "white", .04, flat=True)
    return p


def pad_light():
    p = Piece("helipad_light")
    p.cyl((0, 0, .1), .42, .2, "dark", n=16)
    p.cyl((0, 0, .32), .28, .3, "green", n=16, b=.08)
    return p


def safety_net(w=8):
    """Rede de seguranca do heliponto: sai 3 da borda. Origem na borda, rede para -y."""
    p = Piece("helipad_net")
    def q(x, t):
        return (x, -3 * t, -.35 + .35 * t)
    for t in (.02, 1):
        p.tube([q(-w / 2 + .04, t), q(w / 2 - .04, t)], .08, "steel", n=6)
    for i in range(3):
        x = -w / 2 + .1 + (w - .2) * i / 2
        p.tube([q(x, .02), q(x, 1)], .08, "steel", n=6)
        p.tube([(x, -.1, -1.4), q(x, .7)], .06, "steel", n=6)
    for k in range(1, 6):
        p.tube([q(-w / 2, k / 6), q(w / 2, k / 6)], .025, "grey_l", n=4)
    for k in range(1, 16):
        x = -w / 2 + w * k / 16
        p.tube([q(x, 0), q(x, 1)], .025, "grey_l", n=4)
    return p


def ramp_rail(run=14, rise=2):
    """Corrimao da rampa, ao longo de x: alto em -x, baixo em +x."""
    p = Piece("ramp_rail")
    def z(x):
        return rise * (.5 - x / run)
    a, b = -run / 2 + .1, run / 2 - .1
    for h in (3.2, 1.8):
        p.tube([(a, 0, z(a) + h), (b, 0, z(b) + h)], .09, "steel", n=10)
    for i in range(6):
        x = a + (b - a) * i / 5
        p.cyl((x, 0, z(x) + 1.6), .07, 3.2, "steel", n=8)
    return p


def ground_text():
    """AMBULANCE ONLY pintado no chao, 9 x 4."""
    p = Piece("ground_ambulance_only")
    text(p, "AMBULANCE", 1.5, (0, 1.1, 0), "white", .03, flat=True, gap=1.16)
    text(p, "ONLY", 1.5, (0, -1.1, 0), "white", .03, flat=True, gap=1.16)
    return p


def windsock():
    """Biruta de 12 de altura."""
    p = Piece("windsock")
    p.cyl((0, 0, .15), .7, .3, "grey_l", n=20)
    p.cyl((0, 0, 6), .14, 11.6, "white", n=12)
    p.cyl((0, 0, 11.9), .2, .2, "red", n=12)
    r = [(0, .85), (1.1, .78), (2.2, .7), (3.3, .62), (4.4, .52), (5.4, .44)]
    for k in range(5):
        (a, ra), (b, rb) = r[k], r[k + 1]
        za, zb = 11 - .07 * a * a * .6, 11 - .07 * b * b * .6
        p.cyl(((a + b) / 2 + 1.0, 0, (za + zb) / 2), ra, (b - a) + .04, "red" if k % 2 == 0 else "white", r2=rb, n=20, b=0,
              rot=(0, 90 + math.degrees(math.atan2(za - zb, b - a)), 0))
    p.tube([(0, 0, 11.7), (1.0, 0, 11.85)], .05, "steel")
    p.tube([(0, 0, 10.3), (1.0, 0, 10.15)], .05, "steel")
    return p


def hvac():
    """Ar-condicionado de telhado, 11 x 6.4 x 7."""
    p = Piece("rooftop_hvac")
    p.box((0, 0, .3), (10.6, 6.6, .6), "dark", .05)
    p.box((0, 0, 3.3), (11, 7, 5.4), "grey_l", .1)
    for s in (-1, 1):
        for x0 in (-3.4, 3.4):
            p.box((x0, s * 3.5, 3.4), (3.5, .06, 4.2), "dark", .02)
            for k in range(9):
                p.box((x0, s * 3.56, 1.6 + k * .45), (3.4, .14, .2), "grey_l", .02, rot=(s * 35, 0, 0))
        p.box((0, s * 3.52, 3.4), (2.6, .05, 4.4), "offwhite", .02)
        p.box((.95, s * 3.58, 3.4), (.12, .1, .7), "steel", .03)
    for x in (-2.9, 2.9):
        p.cyl((x, 0, 6.12), 2.2, .5, "grey", n=32, b=.05)
        p.cyl((x, 0, 6.35), 2.0, .08, "black", n=32, b=0)
        for r in (.6, 1.1, 1.6, 2.05):
            p.tube([(x + r * math.cos(a), r * math.sin(a), 6.42) for a in [k * math.pi / 10 for k in range(20)]], .035, "steel", n=4, bend=.01, closed=True)
        for a in (0, 45, 90, 135):
            p.box((x, 0, 6.42), (4.2, .07, .05), "steel", 0, rot=(0, 0, a))
        for a in (20, 92, 164, 236, 308):
            p.box((x + .95 * math.cos(math.radians(a)), .95 * math.sin(math.radians(a)), 6.3), (1.6, .6, .04), "grey", 0, rot=(16, 0, a))
    return p


def roof_vent():
    p = Piece("roof_vent")
    p.cyl((0, 0, .12), .95, .24, "grey", n=20)
    p.cyl((0, 0, 1.2), .55, 2.2, "steel", n=20)
    p.cyl((0, 0, 2.5), .95, .5, "steel", r2=.25, n=20, b=.03)
    return p


# ---------- rua, calcada e jardim ----------
def street_lamp(arms=1):
    """Poste de estacionamento, 18 de altura."""
    p = Piece("street_lamp" if arms == 1 else "street_lamp_double")
    p.cyl((0, 0, .9), .8, 1.8, "offwhite", n=24, b=.08)
    p.cyl((0, 0, 1.9), .42, .2, "dark", n=20)
    p.cyl((0, 0, 9.7), .24, 15.6, "dark", r2=.16, n=16, b=0)
    for s in ((1,) if arms == 1 else (-1, 1)):
        p.tube([(0, 0, 17), (0, -s * .9, 17.6), (0, -s * 3, 17.7)], .1, "dark", bend=.5)
        p.box((0, -s * 3.9, 17.68), (1.1, 2.4, .26), "dark", .08)
        p.box((0, -s * 4.0, 17.54), (.8, 1.8, .05), "white", .01, mat=2)
    return p


def bollard():
    p = Piece("bollard")
    p.cyl((0, 0, 1.6), .32, 3.2, "yellow", n=20, b=.14)
    for z in (2.3, 2.75):
        p.cyl((0, 0, z), .335, .2, "dark", n=20, b=0)
    p.cyl((0, 0, .05), .5, .1, "steel", n=20)
    return p


def bench():
    p = Piece("outdoor_bench")
    for s in (-1, 1):
        p.tube([(s * 2.6, -.95, 0), (s * 2.6, -.95, 1.62), (s * 2.6, .75, 1.62), (s * 2.6, .75, 0)], .1, "dark", bend=.2)
        p.tube([(s * 2.6, .7, 1.6), (s * 2.6, 1.1, 3.4)], .1, "dark")
        p.tube([(s * 2.6, -.95, 1.6), (s * 2.6, -.95, 2.4), (s * 2.6, .9, 2.4)], .08, "dark", bend=.2)
    for k in range(5):
        p.box((0, -.86 + k * .38, 1.78), (6, .32, .13), "wood", .03)
    for k in range(3):
        p.box((0, .82 + k * .13, 2.3 + k * .48), (6, .13, .36), "wood", .03, rot=(-12, 0, 0))
    return p


def wheel_stop():
    p = Piece("wheel_stop")
    prism(p, [(-.4, 0), (.4, 0), (.25, .55), (-.25, .55)], 6.4, "offwhite", b=.05)
    for x in (-2.4, 2.4):
        p.cyl((x, 0, .55), .12, .05, "steel", n=10, b=0)
    return p


def hydrant():
    p = Piece("fire_hydrant")
    p.lathe((0, 0, 0), [(.62, 0), (.62, .14), (.42, .18), (.4, 1.7), (.52, 1.75), (.52, 1.9), (.42, 1.95), (.36, 2.2), (.2, 2.4), (.1, 2.45)], "red", 20)
    p.cyl((0, 0, 2.52), .12, .2, "red", n=6)
    for s in (-1, 1):
        p.cyl((s * .48, 0, 1.35), .2, .35, "red", "x", n=14)
        p.cyl((s * .68, 0, 1.35), .24, .12, "steel", "x", n=8)
    p.cyl((0, -.5, 1.3), .27, .35, "red", "y", n=16)
    p.cyl((0, -.7, 1.3), .31, .12, "steel", "y", n=8)
    return p


def tree(kind=0):
    """Arvore de 17 a 22 de altura."""
    rnd = random.Random(31 + kind)
    p = Piece("tree_%d" % (kind + 1))
    h = (19, 22, 17)[kind]
    p.tube([(0, 0, -.3), (.1, .05, h * .22), (-.1, .1, h * .42), (.1, 0, h * .66)], .42, "bark", n=10, bend=.8)
    p.cyl((0, 0, .25), .75, 1.1, "bark", r2=.42, n=12, b=.1)
    cs = [((0, 0, h * .78), h * .2)]
    for k in range(7):
        a = k * 2.4 + rnd.uniform(-.4, .4)
        r, z = h * rnd.uniform(.15, .24), h * rnd.uniform(.5, .8)
        c = (r * math.cos(a), r * math.sin(a), z)
        cs.append((c, h * rnd.uniform(.12, .17)))
        p.tube([(0, 0, h * .36), (c[0] * .5, c[1] * .5, z - h * .1), c], .15, "bark", n=6, bend=.5)
    for i, (c, r) in enumerate(cs):
        blob(p, c, r * .86, "leaf_d", i + kind * 9)
    leaves(p, cs, 3600, .42, rnd)
    return p


def shrub(w=3.2):
    rnd = random.Random(int(w * 10))
    p = Piece("shrub_%g" % w)
    n = max(1, round(w / 1.5))
    cs = [(((i - (n - 1) / 2) * 1.45, rnd.uniform(-.2, .2), 1.05), rnd.uniform(1.0, 1.25)) for i in range(n)]
    for i, (c, r) in enumerate(cs):
        blob(p, c, r * .9, "leaf_d", i)
    leaves(p, cs, 300 * n, .23, rnd)
    return p


def wall_lamp():
    """Arandela externa."""
    p = Piece("exterior_wall_lamp")
    p.box((0, -.1, 0), (.7, .2, 1.5), "dark", .04)
    p.box((0, -.42, .3), (.9, .7, .35), "dark", .06)
    p.box((0, -.42, .1), (.7, .52, .06), "white", .01, mat=2)
    return p


def downspout(h):
    p = Piece("downspout_%g" % h)
    p.box((0, -.25, h / 2 + .6), (.5, .4, h - 1.2), "dark", .06)
    p.tube([(0, -.25, .9), (0, -.3, .5), (0, -1.0, .3)], .24, "dark", n=8, bend=.2)
    p.box((0, -.35, h - .3), (1.1, .7, .9), "dark", .06)
    for z in (h * .2, h * .5, h * .8):
        p.box((0, -.2, z), (.75, .42, .18), "steel", .02)
    return p
