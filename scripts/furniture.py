"""Moveis do hospital. Origem no centro da base; a frente olha para -y."""
import math

import bmesh
from mathutils import Matrix

from kit import Piece

MONITOR, TV, BOARD = (0, 0, 640, 480), (640, 0, 896, 512), (1536, 0, 512, 640)
ART, ROOM, PUMP = (0, 512, 640, 512), (640, 512, 384, 384), (1024, 512, 256, 192)


def caster(p, x, y, r=.26):
    p.cyl((x, y, r), r, .16, "rubber", "x", n=16)
    p.cyl((x, y, r), r * .5, .2, "grey_l", "x", n=12)
    p.box((x, y, r * 2 + .02), (.26, r * 1.5, .1), "grey")
    p.cyl((x, y, r * 2 + .14), .06, .2, "steel", n=10)


def bed_base():
    p = Piece("hospital_bed_base")
    for x in (-1.35, 1.35):
        for y in (-2.9, 2.9):
            caster(p, x, y, .3)
        p.box((x, 0, .8), (.22, 6.2, .2), "grey_l")
    for y in (-2.9, 2.9):
        p.box((0, y, .8), (2.9, .24, .2), "grey_l")
    p.box((0, 0, .95), (2.2, 4.4, .3), "white", .12)
    for x in (-.85, .85):
        for s in (-1, 1):
            p.box((x, s * 1.3, 1.36), (.16, 1.7, .16), "steel", rot=(s * 28, 0, 0))
    p.box((0, -3.1, .62), (1.5, .12, .1), "green", .03)
    return p


def rail(p, x, y0, y1, z0, z1):
    """Grade lateral em plastico com abertura e faixa azul-petroleo."""
    s = 1 if x > 0 else -1
    p.tube([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], .085, "white", bend=.35, closed=True)
    p.box((x, (y0 + y1) / 2, (z0 + z1) / 2 - .05), (.09, abs(y1 - y0) - .1, .16), "white", .04)
    for t in (.33, .67):
        y = y0 + (y1 - y0) * t
        p.box((x, y, (z0 + z1) / 2), (.08, .16, z1 - z0), "white", .03)
    p.box((x + s * .05, (y0 + y1) / 2, (z0 + z1) / 2 - .05), (.03, abs(y1 - y0) * .5, .1), "teal", .01)


def bed_deck():
    p = Piece("hospital_bed_deck")
    p.box((0, 0, 1.8), (3.3, 7.4, .22), "grey_l", .06)
    p.box((0, -1.45, 2.2), (3.25, 4.3, .6), "linen", .16, seg=3)
    p.cloth((0, -1.75, 2.56), (3.42, 3.75), "blanket", amp=.09, drop=.62, seed=3)
    p.cloth((0, .38, 2.6), (3.46, .85), "linen", ny=5, amp=.05, drop=.6, seed=8)
    for y, h in ((-3.86, 3.35), (3.86, 4.0)):  # peseira e cabeceira
        z = (1.75 + h) / 2
        p.box((0, y, z), (3.5, .2, h - 1.75), "white", .09, seg=3)
        for s in (-1, 1):
            p.box((0, y + s * .1, z), (2.7, .05, (h - 1.75) * .62), "wood", .02)
    for x in (-1.9, 1.9):
        rail(p, x, -2.7, .1, 2.15, 3.15)
        for y in (-2.2, -.4):
            p.box((x * .94, y, 2.0), (.14, .16, .5), "steel", .02)
    return p


def bed_back():
    """Encosto que levanta. Origem na dobradica."""
    p = Piece("hospital_bed_back")
    p.box((0, 1.45, 0), (3.1, 2.9, .12), "grey_l", .04)
    p.box((0, 1.47, .34), (3.25, 2.95, .56), "linen", .16, seg=3)
    p.box((0, 2.2, .78), (2.5, 1.25, .46), "linen", .22, seg=4, rot=(4, 0, 0))
    for x in (-1.9, 1.9):
        rail(p, x, .5, 2.5, .2, 1.3)
        p.box((x * .92, 1.4, .1), (.32, .5, .14), "steel", .02)
    return p


def vitals_monitor():
    p = Piece("vitals_monitor")
    for i in range(5):
        a = math.radians(72 * i + 90)
        x, y = .59 * math.cos(a), .59 * math.sin(a)
        p.box((x / 2, y / 2, .3), (.62, .13, .1), "grey_l", rot=(0, 0, 72 * i + 90))
        p.cyl((x, y, .12), .12, .1, "rubber", "x", n=12)
        p.cyl((x, y, .24), .04, .1, "steel", n=8)
    p.cyl((0, 0, 2.5), .07, 4.4, "steel")
    p.box((0, 0, .38), (.34, .34, .16), "grey_l")
    p.box((0, -.08, 3.1), (.9, .62, .08), "grey_l")      # cesto
    p.tube([(-.45, -.39, 3.4), (.45, -.39, 3.4), (.45, .23, 3.4), (-.45, .23, 3.4)], .03, "steel", closed=True, bend=.08)
    p.box((.12, -.1, 3.24), (.5, .34, .2), "dark", .05)
    p.box((0, -.06, 4.75), (.3, .3, .3), "grey")
    p.box((0, -.1, 5.42), (1.5, .34, 1.16), "white", .09, seg=3)
    p.box((0, -.27, 5.46), (1.36, .03, .98), "black", .01)
    p.decal((0, -.29, 5.5), 1.2, .88, MONITOR)
    p.box((0, 0, 5.97), (.5, .1, .06), "grey_l", .02)
    for x, c in ((-.3, "green"), (-.1, "red"), (.1, "blue")):
        p.cyl((x, -.28, 4.9), .035, .05, c, "y", n=10)
        p.tube([(x, -.28, 4.88), (x * 1.2, -.45, 4.3), (x * 1.5, -.4, 3.5), (x, -.3, 3.3)], .018, "grey", n=5)
    return p


def iv_pole():
    p = Piece("iv_pole")
    for i in range(5):
        a = math.radians(72 * i + 18)
        x, y = .6 * math.cos(a), .6 * math.sin(a)
        p.box((x / 2, y / 2, .3), (.64, .1, .08), "steel", .02, rot=(0, 0, 72 * i + 18))
        p.cyl((x, y, .12), .12, .1, "rubber", "x", n=12)
        p.cyl((x, y, .24), .035, .1, "steel", n=8)
    p.cyl((0, 0, 1.9), .065, 3.2, "chrome")
    p.cyl((0, 0, 5.1), .042, 3.6, "chrome")
    p.cyl((0, 0, 3.5), .1, .22, "dark", n=12)
    for s in (-1, 1):
        p.tube([(0, 0, 6.88), (s * .55, 0, 6.88), (s * .6, 0, 6.78), (s * .67, 0, 6.98)], .028, "chrome", n=6, bend=.08)
    p.box((-.55, 0, 6.2), (.52, .14, .95), "white", .06, seg=3)      # bolsa de soro
    p.box((-.55, -.075, 6.22), (.36, .02, .5), "teal_l", .005)
    p.cyl((-.55, 0, 5.62), .05, .24, "grey_l", n=10)
    p.tube([(-.55, 0, 5.6), (-.5, -.1, 5.0), (-.3, -.3, 4.75)], .018, "grey_l", n=5)
    p.box((0, -.22, 4.4), (.72, .42, .78), "white", .07, seg=3)       # bomba
    p.decal((0, -.435, 4.52), .52, .39, PUMP)
    for i, c in enumerate(("grey_l", "grey_l", "green", "red")):
        p.box((-.2 + i * .135, -.44, 4.18), (.09, .03, .08), c, .01)
    p.tube([(0, -.25, 4.02), (.1, -.35, 3.0), (.5, -.2, 2.5), (.72, 0, 2.9)], .018, "grey_l", n=5)
    return p


def overbed_table():
    p = Piece("overbed_table")
    for y in (-.55, .55):
        p.box((0, y, .28), (2.6, .2, .12), "grey_l")
        for x in (-1.15, 1.15):
            p.cyl((x, y, .12), .12, .12, "rubber", "y", n=12)
    p.box((-1.15, 0, .3), (.3, 1.2, .16), "grey_l")
    p.box((-1.15, 0, 1.5), (.26, .36, 2.4), "steel", .05)
    p.box((-1.15, 0, 1.1), (.36, .46, 1.5), "white", .07)
    p.box((0, 0, 2.86), (3.0, 1.5, .14), "wood", .06, seg=3)
    p.box((0, 0, 2.77), (2.6, 1.1, .08), "grey_l", .02)
    p.lathe((.75, .2, 2.93), [(.12, 0), (.15, .42), (.13, .42), (.11, .06)], "white", 16)    # copo
    p.lathe((.25, .3, 2.93), [(.2, 0), (.21, .5), (.14, .68), (.14, .74), (.02, .75)], "teal_l", 18)
    p.box((-.5, -.1, 2.95), (.75, .95, .05), "dark", .02, rot=(0, 0, 12))                    # prancheta
    p.box((-.5, -.12, 2.985), (.65, .8, .015), "linen", .003, rot=(0, 0, 12))
    return p


def bedside_cabinet():
    p = Piece("bedside_cabinet")
    p.box((0, 0, .12), (1.8, 1.4, .24), "dark", .02)
    p.box((0, .02, 1.45), (2.0, 1.6, 2.5), "offwhite", .05)
    for z, h in ((2.25, .7), (1.5, .7), (.72, .76)):
        p.box((0, -.8, z), (1.86, .08, h), "wood", .025)
        p.tube([(-.35, -.84, z + .12), (-.35, -.95, z + .12), (.35, -.95, z + .12), (.35, -.84, z + .12)], .03, "steel", n=6, bend=.05)
    p.box((0, 0, 2.76), (2.1, 1.7, .12), "wood", .05, seg=3)
    p.lathe((-.55, .25, 2.82), [(.22, 0), (.3, .25), (.25, .55), (.2, .55), (.2, .45)], "ceramic", 18)  # vaso
    for i in range(16):
        a, r = i * 2.4, .12 + .035 * i
        x, y = r * math.cos(a), r * math.sin(a)
        z = 4.1 - r * .6
        p.tube([(-.55, .25, 3.2), (-.55 + x * .5, .25 + y * .5, z - .35), (-.55 + x, .25 + y, z)], .018, "leaf", n=4)
        c = ("white", "yellow", "white", "teal_l")[i % 4] if i % 3 else "leaf"
        p.lathe((-.55 + x, .25 + y, z - .03), [(.03, 0), (.11, .06), (.09, .12), (.02, .13)], c, 8)
    p.box((.5, -.2, 2.88), (.75, .42, .12), "blue", .02, rot=(0, 0, -14))      # livros
    p.box((.48, -.2, 2.99), (.68, .4, .1), "offwhite", .02, rot=(0, 0, 6))
    return p


def recliner():
    p = Piece("recliner_chair")
    p.box((0, .05, .35), (2.3, 2.3, .16), "dark", .04)
    for x in (-1, 1):
        for y in (-.95, 1.0):
            p.cyl((x, y, .15), .1, .3, "dark", n=12)
    p.box((0, -.1, .8), (2.1, 2.5, .8), "vinyl", .12, seg=3)
    p.box((0, -.22, 1.4), (2.0, 2.4, .5), "vinyl", .2, seg=4)
    p.box((0, 1.15, 2.5), (2.05, .6, 2.6), "vinyl", .24, seg=4, rot=(-12, 0, 0))
    p.box((0, .98, 3.2), (1.7, .5, .8), "vinyl", .22, seg=4, rot=(-12, 0, 0))
    for s in (-1, 1):
        p.box((s * 1.22, 0, 1.25), (.38, 2.5, 1.6), "vinyl", .12, seg=3)
        p.box((s * 1.22, -.05, 2.1), (.44, 2.3, .14), "wood", .06, seg=3)
    return p


def wardrobe():
    p = Piece("wardrobe")
    p.box((0, 0, .15), (3.8, 1.7, .3), "dark", .02)
    p.box((0, .03, 4.1), (4, 1.84, 7.8), "offwhite", .05)
    for s in (-1, 1):
        p.box((s * .98, -.93, 4.1), (1.9, .1, 7.5), "wood", .03)
        p.tube([(s * .2, -.97, 3.5), (s * .2, -1.12, 3.5), (s * .2, -1.12, 4.7), (s * .2, -.97, 4.7)], .04, "steel", n=8, bend=.08)
    return p


def headwall():
    """Painel da cabeceira: madeira, regua de gases, tomadas e luz. Encosta na parede em y = 0."""
    p = Piece("headwall_panel")
    for i in range(4):
        p.box((-4.5 + i * 3, -.1, 5.2), (2.96, .2, 7.6), "wood", .025)
    p.box((0, -.28, 5.2), (11.6, .22, .9), "white", .06, seg=3)
    p.box((0, -.4, 5.55), (11.4, .03, .08), "teal", .01)
    for x, c in ((-5, "green"), (-4.3, "yellow"), (-3.6, "white"), (3.6, "green"), (4.3, "yellow"), (5, "white")):
        p.cyl((x, -.42, 5.12), .19, .09, "steel", "y", n=16)
        p.cyl((x, -.47, 5.12), .11, .07, c, "y", n=14)
    for x in (-2.6, -1.9, 1.9, 2.6):
        p.box((x, -.4, 5.12), (.5, .05, .5), "offwhite", .02)
        for d in (-.1, .1):
            p.box((x, -.43, 5.12 + d), (.16, .02, .05), "dark", .004)
    p.box((0, -.4, 5.12), (.7, .06, .5), "dark", .03)
    p.cyl((-.15, -.44, 5.12), .1, .05, "red", "y", n=14)
    p.cyl((.15, -.44, 5.12), .1, .05, "green", "y", n=14)
    p.box((0, -.32, 7.7), (5, .42, .34), "white", .08, seg=3)
    p.box((0, -.36, 7.9), (4.7, .26, .05), "white", .01, mat=2)
    p.box((0, -.36, 7.52), (4.7, .26, .05), "white", .01, mat=2)
    return p


def wall_tv():
    p = Piece("wall_tv")
    p.box((0, -.12, 0), (.9, .24, .7), "dark")
    p.box((0, -.32, 0), (4.7, .2, 2.76), "black", .05)
    p.decal((0, -.425, .02), 4.5, 2.57, TV)
    return p


def framed(name, px, w, h, frame="wood", d=.12):
    p = Piece(name)
    p.box((0, -d / 2, 0), (w + .24, d, h + .24), frame, .03)
    p.decal((0, -d - .006, 0), w, h, px)
    return p


def curtain(length, name="bed_curtain"):
    """Cortina ondulada ao longo de x, do trilho (z = 0) para baixo."""
    p = Piece(name)
    bm = bmesh.new()
    n, rows = int(length * 10), 6
    vs = [[None] * rows for _ in range(n + 1)]
    for i in range(n + 1):
        t = i / n * length
        for j in range(rows):
            a = .2 + .07 * j / (rows - 1)
            vs[i][j] = bm.verts.new((t - length / 2 + .04 * math.sin(t * 3 + j), a * math.sin(t * 7.2) + .04 * math.sin(t * 2.3 + j * .5), -.15 - j * 1.9))
    for i in range(n):
        for j in range(rows - 1):
            bm.faces.new((vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j]))
    ext = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    bmesh.ops.translate(bm, vec=(0, .04, 0), verts=[g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)])
    p.add(bm, "curtain", Matrix())
    return p


def handwash():
    p = Piece("handwash_station")
    p.box((0, -.75, 1.3), (2.4, 1.5, 2.6), "wood", .04)
    p.box((0, -.7, .12), (2.2, 1.3, .24), "dark", .02)
    p.box((0, -1.51, 1.45), (.03, .03, 2.2), "dark", 0)
    for s in (-1, 1):
        p.box((s * .18, -1.56, 2.1), (.06, .1, .6), "steel", .02)
    p.box((0, -.78, 2.72), (2.5, 1.6, .2), "ceramic", .07, seg=3)
    p.lathe((0, -.85, 2.82), [(.74, -.04), (.8, .13), (.72, .13), (.56, .05), (.2, .02)], "ceramic", 28, 1, .68)
    p.cyl((0, -.85, 2.85), .07, .04, "chrome", n=12)
    p.tube([(0, -.22, 2.8), (0, -.22, 3.7), (0, -.75, 3.7), (0, -.8, 3.45)], .05, "chrome", n=10, bend=.22)
    for s in (-1, 1):
        p.box((s * .32, -.25, 2.92), (.3, .1, .06), "chrome", .025)
        p.cyl((s * .24, -.22, 2.86), .05, .12, "chrome", n=12)
    p.box((-.75, -.22, 5.2), (.5, .42, .9), "white", .08, seg=3)     # sabonete
    p.box((-.75, -.4, 4.82), (.3, .12, .14), "teal", .03)
    p.box((.55, -.26, 5.25), (1.1, .5, 1.1), "steel", .06)           # papel-toalha
    p.box((.55, -.28, 4.66), (.7, .03, .24), "linen", .005)
    return p


def toilet():
    p = Piece("toilet")
    p.lathe((0, -1.35, 0), [(.5, 0), (.5, .12), (.42, .5), (.5, .95), (.72, 1.35), (.76, 1.5), (.72, 1.55)], "ceramic", 28, .95, 1.2)
    p.box((0, -.5, .75), (.8, 1.0, 1.5), "ceramic", .14, seg=3)
    p.lathe((0, -1.35, 1.54), [(.74, 0), (.79, .04), (.79, .1), (.73, .15), (.3, .17)], "white", 28, .95, 1.2)
    p.box((0, -.4, 2.15), (1.55, .78, 1.35), "ceramic", .12, seg=3)
    p.box((0, -.43, 2.87), (1.65, .86, .16), "ceramic", .06, seg=3)
    p.cyl((0, -.4, 2.97), .13, .06, "chrome", n=16)
    return p


def grab_bar(w=2.6):
    p = Piece("grab_bar")
    p.tube([(-w / 2, 0, 0), (-w / 2, -.28, 0), (w / 2, -.28, 0), (w / 2, 0, 0)], .07, "steel", n=10, bend=.16)
    for s in (-1, 1):
        p.cyl((s * w / 2, -.03, 0), .16, .06, "steel", "y", n=18)
    return p


def bathroom_sink():
    p = Piece("bathroom_sink")
    p.box((0, -.8, 2.65), (2.2, 1.6, .42), "ceramic", .16, seg=4)
    p.lathe((0, -.88, 2.86), [(.72, -.04), (.77, .13), (.69, .13), (.52, .05), (.2, .02)], "ceramic", 28, 1, .7)
    p.cyl((0, -.88, 2.89), .07, .04, "chrome", n=12)
    p.tube([(0, -.2, 2.85), (0, -.2, 3.35), (0, -.7, 3.35), (0, -.74, 3.2)], .055, "chrome", n=10, bend=.16)
    p.box((0, -.2, 3.46), (.08, .3, .05), "chrome", .02)
    p.tube([(0, -.75, 2.5), (0, -.75, 1.9), (0, -.35, 1.9), (0, 0, 1.9)], .08, "chrome", n=10, bend=.18)
    p.box((0, -.04, 5.5), (2.1, .08, 3), "steel", .02)
    p.box((0, -.09, 5.5), (1.96, .02, 2.86), "mirror", 0)
    p.box((0, -.14, 7.35), (2, .28, .3), "white", .06)
    p.box((0, -.2, 7.18), (1.8, .16, .04), "white", .01, mat=2)
    return p


def shower():
    p = Piece("shower_set")
    p.cyl((0, -.06, 3.6), .22, .08, "chrome", "y", n=20)
    p.box((0, -.16, 3.6), (.08, .12, .3), "chrome", .03)
    p.cyl((.55, -.2, 5.4), .045, 3.2, "chrome", n=12)
    for z in (3.95, 6.85):
        p.cyl((.55, -.1, z), .05, .2, "chrome", "y", n=10)
    p.cyl((.55, -.34, 6.6), .1, .14, "dark", "y", n=12)
    p.cyl((.55, -.6, 6.75), .24, .12, "chrome", rot=(35, 0, 0), n=20)
    p.tube([(.55, -.3, 6.5), (.5, -.35, 5.0), (.2, -.4, 2.8), (0, -.3, 2.7), (0, -.12, 3.4)], .03, "steel", n=6, bend=.5)
    p.box((1.9, -.75, 1.65), (1.6, 1.4, .12), "white", .05, seg=3)   # banco dobravel
    for s in (-1, 1):
        p.box((1.9 + s * .6, -.4, 1.4), (.08, .8, .4), "steel", .02)
    return p


def door_leaf(w, h, name="door_single", window=True, sliding=False):
    """Folha de porta. Origem no meio da base."""
    p = Piece(name)
    if window:  # visor estreito ao lado da macaneta
        x0, x1, z0, z1 = w / 2 - 1.35, w / 2 - .75, 4.1, 6.9
        for a, b, c, d in ((-w / 2, x0, 0, h), (x1, w / 2, 0, h), (x0, x1, 0, z0), (x0, x1, z1, h)):
            p.box(((a + b) / 2, 0, (c + d) / 2), (b - a, .22, d - c), "wood", 0)
        p.box(((x0 + x1) / 2, 0, (z0 + z1) / 2), (x1 - x0, .04, z1 - z0), "white", 0, mat=3)
        for s in (-1, 1):
            p.tube([(x0, s * .12, z0), (x1, s * .12, z0), (x1, s * .12, z1), (x0, s * .12, z1)], .04, "steel", n=6, bend=.04, closed=True)
    else:
        p.box((0, 0, h / 2), (w, .22, h), "wood", .02)
    for s in (-1, 1):
        p.box((0, s * .12, .55), (w - .2, .03, .95), "steel", .008)
        x = w / 2 - .38
        if sliding:
            p.tube([(x, s * .1, 2.9), (x, s * .24, 2.9), (x, s * .24, 4.5), (x, s * .1, 4.5)], .045, "steel", n=8, bend=.08)
        else:
            p.box((x, s * .13, 3.4), (.24, .05, .8), "steel", .02)
            p.tube([(x, s * .12, 3.5), (x, s * .32, 3.5), (x - .55, s * .32, 3.5)], .045, "steel", n=8, bend=.08)
    return p
