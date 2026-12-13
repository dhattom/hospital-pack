"""Moveis do terreo. Origem no centro da base; a frente olha para -y."""
import math
import random

import bmesh
from mathutils import Euler, Matrix

from furniture import caster
from kit import Piece

# recortes da folha de telas (x, y, largura, altura)
EMERGENCY, LOGO = (0, 1024, 1024, 192), (1024, 1024, 1024, 192)
PHARMACY, CAFE, RADIOLOGY = (0, 1216, 636, 160), (640, 1216, 636, 160), (1280, 1216, 640, 160)
DIRECTORY, MENU = (0, 1376, 508, 672), (512, 1376, 636, 400)
XRAY, CT, EXIT = (1152, 1376, 316, 400), (1472, 1376, 512, 400), (512, 1776, 252, 128)
CHART, GO_W, GO_E = (768, 1776, 396, 256), (1168, 1776, 876, 62), (1168, 1840, 876, 62)
D_TRAUMA, D_WC, D_XRAY = (1168, 1904, 288, 68), (1460, 1904, 288, 68), (1752, 1904, 288, 68)
D_CT, D_TREAT, D_STAIR = (1168, 1976, 288, 68), (1460, 1976, 288, 68), (1752, 1976, 288, 68)


def ring(p, c, prof, sw, n=32, rot=(0, 0, 0), shape=None):
    """Anel: perfil fechado (raio, z) girado em torno de z. shape(angulo, raio) ajusta o contorno."""
    bm = bmesh.new()
    rings = []
    for j in range(n):
        a = j * 2 * math.pi / n
        row = []
        for r, z in prof:
            k = shape(a, r) if shape else 1
            row.append(bm.verts.new((r * k * math.cos(a), r * k * math.sin(a), z)))
        rings.append(row)
    m = len(prof)
    for j in range(n):
        A, B = rings[j], rings[(j + 1) % n]
        for i in range(m):
            bm.faces.new((A[i], B[i], B[(i + 1) % m], A[(i + 1) % m]))
    p.add(bm, sw, Matrix.Translation(c) @ Euler([math.radians(x) for x in rot]).to_matrix().to_4x4())


def hoop(p, c, R, r, sw, rot=(0, 90, 0), n=28, k=8):
    ring(p, c, [(R + r * math.cos(i * 2 * math.pi / k), r * math.sin(i * 2 * math.pi / k)) for i in range(k)], sw, n, rot)


def computer(p, x, y, z, face=1):
    """Monitor, teclado e mouse sobre uma mesa. face=1: quem usa esta do lado +y."""
    f = -face
    p.box((x, y, z + .03), (.8, .5, .06), "dark", .02)
    p.box((x, y + f * .08, z + .4), (.12, .1, .75), "dark", .02)
    p.box((x, y, z + 1.05), (1.75, .12, 1.1), "black", .03)
    p.decal((x, y + face * .068, z + 1.07), 1.62, .96, CHART, (90, 0, 180 if face > 0 else 0))
    p.box((x, y + face * .72, z + .03), (1.2, .42, .05), "grey_l", .015)
    p.box((x + .85 * -face, y + face * .72, z + .04), (.17, .28, .08), "dark", .035)


def reception_desk():
    p = Piece("reception_desk")  # 16 x 4 x 4
    p.box((0, -1.72, 1.95), (15.8, .4, 3.3), "wood", .04)
    for i in range(1, 4):
        p.box((-8 + i * 4, -1.93, 1.95), (.04, .03, 3.2), "wood_d", 0)
    p.box((0, -1.74, .15), (15.6, .34, .3), "dark", .02)
    p.box((0, -1.935, 3.2), (15.8, .05, .22), "teal", .01)
    p.box((0, -1.5, 3.9), (16, 1.0, .2), "white", .07, seg=3)
    p.box((0, -.1, 2.8), (15.7, 3.3, .16), "offwhite", .05)
    for s in (-1, 1):
        p.box((s * 7.75, .1, 1.95), (.4, 3.7, 3.3), "wood", .04)
        p.box((s * 7.75, .25, 3.68), (.5, 3.5, .18), "white", .06)
        p.box((s * 5.9, .4, 1.4), (2.2, 2.2, 2.6), "offwhite", .05)
        for z in (.7, 1.5, 2.3):
            p.box((s * 5.9, 1.52, z), (2.1, .05, .74), "wood", .02)
            p.box((s * 5.9, 1.57, z + .1), (.7, .05, .06), "steel", .02)
        computer(p, s * 2.6, -.3, 2.88)
    p.box((.2, -.4, 2.96), (.6, .8, .14), "dark", .04)       # telefone
    p.box((-.02, -.4, 3.08), (.16, .78, .12), "dark", .05)
    p.lathe((5.5, -1.5, 4.0), [(.2, 0), (.26, .3), (.2, .45), (.16, .42)], "teal_l", 14)
    p.box((-5.4, -1.5, 4.12), (.7, .3, .24), "steel", .04)
    return p


def waiting_chairs():
    p = Piece("waiting_chairs")  # 7 x 3.5 x 2.5
    p.box((0, .15, 1.2), (6.6, .22, .18), "steel", .05)
    for x in (-2.7, 2.7):
        p.box((x, .15, .65), (.16, .2, 1.1), "steel", .04)
        p.box((x, 0, .1), (.18, 2.2, .16), "steel", .05)
    for x in (-2.2, 0, 2.2):
        p.box((x, -.15, 1.5), (2.0, 2.0, .34), "vinyl", .13, seg=3)
        p.box((x, .93, 2.5), (2.0, .3, 1.95), "vinyl", .12, seg=3, rot=(-9, 0, 0))
    for x in (-3.35, -1.1, 1.1, 3.35):
        p.box((x, -.1, 2.3), (.22, 1.7, .12), "wood", .05)
        p.box((x, .1, 1.75), (.1, .16, 1.1), "steel", .03)
    return p


def wheelchair():
    p = Piece("wheelchair")  # 2.8 x 3.8 x 3.8
    for s in (-1, 1):
        x = s * 1.2
        hoop(p, (x, .45, 1.25), 1.17, .08, "rubber")
        hoop(p, (x + s * .12, .45, 1.25), 1.02, .03, "chrome", k=6)
        p.cyl((x, .45, 1.25), .14, .2, "steel", "x", n=12)
        for a in range(0, 180, 45):
            p.box((x, .45, 1.25), (.02, .02, 2.28), "steel", 0, rot=(a, 0, 0))
        p.cyl((s * 1.0, -1.15, .35), .35, .14, "rubber", "x", n=16)
        p.tube([(s * .95, 1.78, 3.62), (s * .95, 1.28, 3.62), (s * .95, 1.2, 1.5), (s * .95, -1.1, 1.5), (s * .95, -1.35, .6)], .06, "chrome", bend=.2)
        p.cyl((s * .95, 1.68, 3.62), .09, .4, "dark", "y", n=10)
        p.tube([(s * .95, 1.15, 2.5), (s * .95, -.6, 2.5), (s * .95, -.6, 1.5)], .05, "chrome", bend=.2)
        p.box((s * .95, .2, 2.58), (.24, 1.3, .14), "dark", .05)
        p.box((s * .5, -1.65, .42), (.8, .6, .06), "dark", .02, rot=(10, 0, 0))
    p.box((0, 0, 1.6), (1.8, 2.1, .18), "vinyl", .07, seg=3)
    p.box((0, 1.16, 2.6), (1.85, .14, 1.7), "vinyl", .05, rot=(-3, 0, 0))
    return p


def gurney():
    p = Piece("gurney")  # 3 x 3.5 x 7.5
    for x in (-1.1, 1.1):
        for y in (-2.9, 2.9):
            caster(p, x, y, .32)
            p.box((x, y, 1.05), (.14, .14, .7), "steel", .03)
        p.box((x, 0, .95), (.16, 6.0, .16), "steel", .04)
    p.box((0, 0, 1.05), (2.0, 5.2, .1), "grey_l", .03)        # prateleira
    p.cyl((.45, .8, 1.35), .22, 2.2, "green", "y", n=14)        # cilindro de oxigenio
    for y in (-1.6, 1.6):
        p.cyl((0, y, 1.75), .2, 1.2, "steel", n=14)
    p.box((0, 0, 2.3), (2.6, 7.2, .14), "grey_l", .05)
    p.box((0, 0, 2.6), (2.5, 7.1, .48), "dark", .14, seg=3)
    p.box((0, 0, 2.855), (2.2, 6.9, .05), "linen", .02)
    p.box((0, 2.75, 3.02), (1.9, 1.05, .34), "linen", .16, seg=4)
    for s in (-1, 1):
        p.tube([(s * 1.42, -1.8, 2.3), (s * 1.42, -1.8, 3.45), (s * 1.42, 1.8, 3.45), (s * 1.42, 1.8, 2.3)], .05, "chrome", bend=.2)
        p.tube([(s * 1.42, -1.75, 2.9), (s * 1.42, 1.75, 2.9)], .035, "chrome", n=6)
        for y in (-.9, 0, .9):
            p.cyl((s * 1.42, y, 2.9), .03, 1.1, "chrome", n=6)
        p.tube([(s * .9, s * 3.55, 2.3), (s * .9, s * 3.7, 2.3), (-s * .9, s * 3.7, 2.3), (-s * .9, s * 3.55, 2.3)], .05, "dark", bend=.08)
    return p


def stool():
    p = Piece("doctor_stool")
    for i in range(5):
        a = math.radians(72 * i)
        x, y = .75 * math.cos(a), .75 * math.sin(a)
        p.box((x / 2, y / 2, .32), (.8, .14, .1), "steel", .03, rot=(0, 0, 72 * i))
        p.cyl((x, y, .14), .14, .12, "rubber", "x", n=10)
    p.cyl((0, 0, 1.0), .09, 1.3, "chrome", n=12)
    p.cyl((0, 0, 1.75), .78, .34, "vinyl", n=24, b=.12)
    return p


def office_chair():
    p = Piece("office_chair")
    for i in range(5):
        a = math.radians(72 * i + 18)
        x, y = .95 * math.cos(a), .95 * math.sin(a)
        p.box((x / 2, y / 2, .32), (1.0, .16, .12), "dark", .04, rot=(0, 0, 72 * i + 18))
        p.cyl((x, y, .14), .14, .14, "rubber", "x", n=10)
    p.cyl((0, 0, .95), .1, 1.2, "steel", n=12)
    p.box((0, 0, 1.65), (1.9, 1.85, .32), "dark", .14, seg=3)
    p.box((0, .95, 2.8), (1.75, .24, 1.8), "dark", .11, seg=3, rot=(-8, 0, 0))
    p.box((0, .95, 1.8), (.3, .1, .9), "steel", .03)
    for s in (-1, 1):
        p.box((s * 1.02, .1, 2.35), (.2, 1.1, .12), "dark", .05)
        p.box((s * 1.02, .2, 1.95), (.1, .14, .75), "dark", .03)
    return p


def medicine_cabinet():
    p = Piece("medicine_cabinet")  # 4 x 7 x 1.5
    p.box((0, 0, .12), (3.8, 1.3, .24), "dark", .02)
    p.box((0, .04, 1.45), (4, 1.42, 2.5), "white", .04)
    for s in (-1, 1):
        p.box((s * .99, -.7, 1.45), (1.92, .06, 2.4), "offwhite", .02)
        p.box((s * .18, -.74, 1.9), (.06, .02, .6), "steel", .01)
    p.box((0, .7, 4.85), (4, .08, 4.3), "white", .01)
    for s in (-1, 1):
        p.box((s * 1.95, .04, 4.85), (.1, 1.42, 4.3), "white", .02)
    cols = ("white", "teal_l", "blue", "offwhite", "yellow", "green", "red")
    k = 0
    for z in (2.7, 3.75, 4.8, 5.85):
        p.box((0, .04, z), (3.85, 1.35, .07), "grey_l", .01)
        x = -1.75
        while x < 1.6:
            w, h = (.28, .36, .46, .32)[k % 4], (.55, .7, .45, .62)[(k * 3 + 1) % 4]
            if k % 3:
                p.box((x + w / 2, .1, z + .04 + h / 2), (w, .7, h), cols[(k * 5) % 7], .01, seg=1)
            else:
                p.cyl((x + w / 2, .05, z + .04 + h / 2), w / 2, h, cols[(k * 5) % 7], n=10, b=0)
            x += w + .12
            k += 1
    p.box((0, .04, 6.95), (4, 1.42, .1), "white", .02)
    for s in (-1, 1):
        p.box((s * .99, -.68, 4.82), (1.9, .03, 4.16), "white", 0, mat=3)
        p.box((s * .12, -.71, 4.5), (.06, .06, .7), "steel", .02)
    return p


def crash_cart():
    p = Piece("crash_cart")
    for x in (-.95, .95):
        for y in (-.65, .65):
            caster(p, x, y, .2)
    p.box((0, 0, 1.75), (2.3, 1.7, 2.4), "red", .06)
    for z, h in ((2.65, .42), (2.18, .42), (1.65, .55), (1.02, .62)):
        p.box((0, -.87, z), (2.14, .06, h), "red", .025)
        p.box((0, -.92, z + h * .2), (1.3, .08, .07), "steel", .025)
    p.box((0, 0, 3.0), (2.4, 1.8, .12), "grey_l", .04)
    p.box((-.35, .1, 3.45), (1.2, .8, .8), "grey", .08, seg=3)     # desfibrilador
    p.box((-.5, -.31, 3.55), (.62, .03, .44), "black", .01)
    p.box((.05, -.31, 3.5), (.2, .05, .3), "yellow", .02)
    p.box((.8, .1, 3.2), (.5, .9, .28), "blue", .04)
    p.tube([(1.15, -.6, 2.6), (1.42, -.6, 2.6), (1.42, .6, 2.6), (1.15, .6, 2.6)], .05, "steel", bend=.12)
    p.cyl((-1.1, .75, 4.1), .03, 2.1, "chrome", n=8)
    return p


def surgical_light():
    """Foco de teto: z = 0 e o forro."""
    p = Piece("surgical_light")
    p.cyl((0, 0, -.12), .5, .24, "white", n=24)
    p.cyl((0, 0, -.9), .12, 1.5, "white", n=14)
    p.box((.9, 0, -1.6), (2.1, .22, .2), "white", .08)
    p.cyl((1.85, 0, -2.1), .09, 1.0, "white", n=12)
    p.lathe((1.85, 0, -3.15), [(1.25, 0), (1.35, .12), (1.2, .3), (.5, .5), (.2, .6)], "white", 32)
    p.cyl((1.85, 0, -3.17), 1.15, .06, "grey_l", n=32, b=0)
    for i in range(7):
        a = i * math.pi / 3
        r = .72 if i < 6 else 0
        p.cyl((1.85 + r * math.cos(a), r * math.sin(a), -3.21), .27, .05, "white", n=14, b=0, mat=2)
    p.cyl((1.85, 0, -3.45), .07, .6, "grey", n=10)
    return p


def supply_counter():
    """Bancada com armario alto, 8 de largura."""
    p = Piece("supply_counter")
    p.box((0, -.85, .14), (7.8, 1.5, .28), "dark", .02)
    p.box((0, -.9, 1.5), (8, 1.7, 2.5), "offwhite", .03)
    for i in range(4):
        x = -3 + i * 2
        p.box((x, -1.77, 1.5), (1.94, .06, 2.4), "wood", .02)
        p.box((x + (.75 if i % 2 == 0 else -.75), -1.83, 2.2), (.06, .08, .6), "steel", .02)
        p.box((x, -1.22, 6.6), (1.94, .06, 2.5), "wood", .02)
        p.box((x + (.75 if i % 2 == 0 else -.75), -1.28, 5.7), (.06, .08, .5), "steel", .02)
    p.box((0, -.95, 2.83), (8.05, 1.9, .16), "white", .05)
    p.box((0, -.6, 6.6), (8, 1.18, 2.6), "offwhite", .03)
    for x, c in ((-3.2, "teal_l"), (-2.6, "white"), (-2.05, "blue")):  # caixas de luva
        p.box((x, -.45, 3.1), (.5, .6, .36), c, .02)
    p.lathe((1.2, -.6, 2.91), [(.2, 0), (.2, .7), (.17, .7), (.17, .1)], "steel", 16)
    p.box((2.7, -.7, 3.12), (1.1, .8, .42), "steel", .06)
    return p


def ct_scanner():
    p = Piece("ct_scanner")  # 8 x 8 x 12

    def sq(a, r):  # contorno externo mais quadrado
        if r < 3:
            return 1
        c, s = abs(math.cos(a)), abs(math.sin(a))
        return 1 / (c ** 4.5 + s ** 4.5) ** (1 / 4.5)
    prof = [(2.1, -1.0), (2.35, -1.38), (3.3, -1.5), (3.82, -1.35), (4.0, -1.0), (4.0, 1.0), (3.82, 1.35), (3.3, 1.5), (2.35, 1.38), (2.1, 1.0)]
    ring(p, (0, 4.5, 4.0), prof, "white", 48, (90, 0, 0), sq)
    for y in (2.99, 6.0):
        ring(p, (0, y, 4.0), [(2.42, -.03), (2.58, -.03), (2.58, .03), (2.42, .03)], "teal", 48, (90, 0, 0))
    for s in (-1, 1):
        p.box((s * 3.1, 3.0, 5.0), (.5, .06, 1.0), "dark", .02)
        for z, c in ((5.2, "green"), (4.95, "grey_l"), (4.7, "yellow")):
            p.cyl((s * 3.1, 2.96, z), .09, .04, c, "y", n=10)
    p.box((0, -3.2, 1.2), (2.2, 5.4, 2.4), "white", .16, seg=3)      # base da mesa
    p.box((0, -3.2, .14), (2.5, 5.6, .28), "grey", .05)
    p.box((0, -1.0, 2.62), (1.9, 10.0, .26), "grey_l", .1)
    p.box((0, -1.1, 2.86), (1.8, 9.4, .26), "dark", .12, seg=3)
    p.box((0, 2.9, 3.12), (1.2, 1.1, .34), "linen", .14, seg=3)
    return p


def xray_table():
    p = Piece("xray_table")
    p.box((0, 0, .15), (2.2, 4.6, .3), "grey", .05)
    p.box((0, 0, 1.25), (1.6, 3.8, 2.2), "white", .12, seg=3)
    p.box((0, 0, 2.5), (3.4, 8, .3), "grey_l", .08)
    p.box((0, 0, 2.72), (3.0, 7.8, .18), "dark", .07)
    p.box((0, 3.1, 2.95), (1.7, 1.0, .34), "linen", .15, seg=3)
    return p


def xray_tube():
    """Emissor suspenso: z = 0 e o forro."""
    p = Piece("xray_tube")
    for x in (-1.4, 1.4):
        p.box((x, 0, -.1), (.24, 12, .2), "grey_l", .03)
    p.box((0, 0, -.35), (3.2, 1.6, .36), "white", .08)
    for i, (w, z, h) in enumerate(((.9, -1.2, 1.5), (.7, -2.4, 1.5), (.5, -3.5, 1.4))):
        p.box((0, 0, z), (w, w, h), "white" if i % 2 == 0 else "grey_l", .05)
    p.box((0, 0, -4.35), (.8, .8, .5), "grey", .08)
    p.cyl((0, 0, -4.85), .42, 2.0, "white", "x", n=20, b=.08)
    p.box((0, 0, -5.4), (1.0, 1.0, .5), "dark", .05)
    p.box((0, -.72, -4.8), (1.3, .14, .8), "dark", .04)
    p.decal((0, -.8, -4.8), 1.0, .62, CHART)
    p.tube([(-.75, -.7, -4.5), (-.95, -1.0, -4.5), (-.95, -1.0, -5.1), (-.75, -.7, -5.1)], .05, "steel", bend=.1)
    p.tube([(.75, -.7, -4.5), (.95, -1.0, -4.5), (.95, -1.0, -5.1), (.75, -.7, -5.1)], .05, "steel", bend=.1)
    return p


def wall_bucky():
    """Suporte vertical de radiografia."""
    p = Piece("xray_wall_stand")
    p.box((0, -.15, 4), (.7, .3, 8), "grey_l", .04)
    p.box((0, -.6, 5), (2.4, .6, 2.6), "white", .08, seg=3)
    p.box((0, -.91, 5), (1.9, .03, 2.1), "dark", .01)
    for s in (-1, 1):
        p.tube([(s * 1.2, -.6, 5.8), (s * 1.5, -.6, 5.8), (s * 1.5, -.6, 4.4), (s * 1.2, -.6, 4.4)], .05, "steel", bend=.1)
    return p


def control_desk():
    p = Piece("control_desk")
    p.box((0, 0, 2.75), (8, 2.4, .16), "wood", .05)
    for x in (-3.8, 3.8):
        p.box((x, 0, 1.35), (.16, 2.2, 2.7), "offwhite", .03)
    p.box((0, -1.0, 1.7), (7.5, .08, 1.9), "offwhite", .01)
    for x, d in ((-2.5, CHART), (-.5, CT), (1.5, CT)):
        p.box((x, -.3, 2.86), (.8, .5, .06), "dark", .02)
        p.box((x, -.4, 3.2), (.12, .1, .7), "dark", .02)
        p.box((x, -.3, 3.9), (1.8, .12, 1.25), "black", .03)
        p.decal((x, -.232, 3.92), 1.64, 1.1, d, (90, 0, 180))
        p.box((x, .5, 2.86), (1.2, .42, .05), "grey_l", .015)
    p.box((3.2, .1, 2.95), (.9, 1.2, .25), "grey_l", .05)
    p.cyl((3.2, .3, 3.1), .16, .1, "red", n=14)
    return p


def lightbox():
    p = Piece("xray_lightbox")
    p.box((0, -.12, 0), (4.6, .24, 3), "white", .04)
    for x in (-1.1, 1.1):
        p.decal((x, -.245, 0), 2.1, 2.66, XRAY)
    return p


def vending():
    p = Piece("vending_machine")
    p.box((0, 0, .12), (3.1, 2.4, .24), "dark", .02)
    p.box((0, .15, 3.6), (3.3, 2.3, 6.8), "teal", .08, seg=3)
    p.box((-.4, -1.02, 4.1), (2.3, .06, 4.9), "black", .02)
    cols = ("red", "yellow", "green", "blue", "white", "teal_l")
    for r in range(5):
        z = 2.0 + r * .92
        p.box((-.4, -1.14, z - .04), (2.2, .2, .05), "steel", .01, seg=1)
        for c in range(5):
            p.box((-1.22 + c * .41, -1.12, z + .27), (.28, .14, .5), cols[(r * 2 + c) % 6], .03, seg=1)
    p.box((-.4, -1.24, 4.1), (2.3, .03, 4.9), "white", 0, mat=3)
    p.box((-.4, -1.16, 6.72), (2.3, .12, .14), "white", .01, mat=2)
    p.box((1.18, -1.02, 4.2), (.6, .08, 1.9), "grey", .03)
    p.box((1.18, -1.07, 4.85), (.44, .03, .3), "black", .01)
    for i in range(6):
        p.box((1.06 + .24 * (i % 2), -1.07, 4.4 - .2 * (i // 2)), (.17, .03, .13), "grey_l", .01, seg=1)
    p.box((-.4, -1.04, 1.05), (2.0, .08, .6), "dark", .03)
    return p


def plant():
    p = Piece("potted_plant")
    p.lathe((0, 0, 0), [(.6, 0), (.85, 1.5), (.75, 1.5), (.72, 1.25)], "white", 24)
    p.cyl((0, 0, 1.27), .7, .06, "wood_d", n=20, b=0)
    for i in range(22):  # folhas largas em arco
        a, up = i * 2.4, 2.2 + (i % 5) * .52
        r = 1.0 + (i * 7 % 5) * .16
        bm = bmesh.new()
        L, W = [], [.03, .14, .2, .17, .02]
        for j in range(5):
            t = j / 4
            d, z = r * t, 1.3 + up * (1 - (1 - t) ** 2) - .55 * t ** 3
            L.append([bm.verts.new((d, s * W[j] * 1.25, z - abs(s) * -.05)) for s in (-1, 0, 1)])
        for A, B in zip(L, L[1:]):
            for k in range(2):
                bm.faces.new((A[k], B[k], B[k + 1], A[k + 1]))
        ext = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
        bmesh.ops.translate(bm, vec=(0, 0, -.025), verts=[g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)])
        p.add(bm, "leaf", Matrix.Rotation(a, 4, "Z"))
    return p


def sofa():
    p = Piece("lobby_sofa")
    p.box((0, .1, .3), (6.4, 2.2, .14), "dark", .03)
    for x in (-3, 3):
        for y in (-.8, 1):
            p.cyl((x, y, .14), .09, .28, "dark", n=10)
    p.box((0, .1, .85), (6.8, 2.7, 1.0), "vinyl", .12, seg=3)
    for x in (-1.5, 1.5):
        p.box((x, -.1, 1.55), (2.95, 2.3, .5), "vinyl", .18, seg=4)
        p.box((x, 1.0, 2.5), (2.95, .6, 1.6), "vinyl", .2, seg=4, rot=(-8, 0, 0))
    for s in (-1, 1):
        p.box((s * 3.2, .1, 1.4), (.5, 2.7, 1.9), "vinyl", .14, seg=3)
    return p


def coffee_table():
    p = Piece("coffee_table")
    p.box((0, 0, 1.25), (4, 2, .16), "wood", .06, seg=3)
    for x in (-1.75, 1.75):
        p.tube([(x, -.8, 1.2), (x, -.8, .08), (x, .8, .08), (x, .8, 1.2)], .06, "dark", bend=.06)
    for x, y, r, c in ((-.8, .1, 12, "blue"), (-.75, .12, -8, "offwhite"), (.9, -.2, 25, "red")):
        p.box((x, y, 1.36 + (.04 if c == "offwhite" else 0)), (.75, 1.0, .05), c, .01, rot=(0, 0, r))
    return p


def cafe_table():
    p = Piece("cafe_table")
    p.cyl((0, 0, .07), .95, .14, "dark", n=28, b=.05)
    p.cyl((0, 0, 1.4), .13, 2.7, "steel", n=14)
    p.cyl((0, 0, 2.85), 1.6, .16, "wood", n=36, b=.05)
    p.lathe((.3, .2, 2.93), [(.14, 0), (.16, .3), (.13, .3), (.12, .05)], "white", 14)
    return p


def cafe_chair():
    p = Piece("cafe_chair")
    for x in (-.7, .7):
        p.tube([(x, -.75, 0), (x, -.7, 1.65)], .06, "dark", n=8)
        p.tube([(x, .85, 0), (x, .72, 1.65), (x, .9, 3.3)], .06, "dark", n=8, bend=.3)
    p.box((0, 0, 1.72), (1.7, 1.7, .16), "wood", .07, seg=3)
    p.box((0, .84, 2.95), (1.6, .12, .8), "wood", .05, rot=(-6, 0, 0))
    return p


def cafe_counter():
    """Balcao do cafe, 14 de largura, com vitrine e maquina."""
    p = Piece("cafe_counter")
    p.box((0, 0, 1.75), (14, 2.6, 3.0), "wood", .04)
    for i in range(1, 7):
        p.box((-7 + i * 2, -1.31, 1.75), (.04, .03, 2.9), "wood_d", 0)
    p.box((0, 0, .14), (13.7, 2.3, .28), "dark", .02)
    p.box((0, 0, 3.35), (14.2, 2.9, .2), "offwhite", .06, seg=3)
    p.box((-4, 0, 3.5), (4.6, 2.0, .1), "dark", .02)                 # vitrine
    for z in (4.3, 5.1):
        p.box((-4, .1, z), (4.4, 1.5, .05), "grey_l", .01)
    for r, z in enumerate((3.58, 4.35)):
        for i in range(6):
            p.lathe((-5.8 + i * .72, -.1, z), [(.16, 0), (.2, .16), (.28, .24), (.2, .4), (.03, .45)], ("wood_d", "wood", "yellow")[(i + r) % 3], 10)
    p.box((-4, 0, 4.4), (4.6, 2.0, 1.7), "white", 0, mat=3)
    p.box((-4, 0, 5.3), (4.7, 2.1, .1), "steel", .03)
    p.box((1.6, .2, 3.55), (1.0, .9, .2), "dark", .05)               # caixa
    p.box((1.6, .2, 4.1), (1.2, .12, .85), "black", .03, rot=(-12, 0, 0))
    p.box((5, .1, 4.3), (2.6, 1.7, 1.7), "steel", .12, seg=3)        # cafeteira
    p.box((5, -.5, 3.95), (2.0, .7, .9), "black", .03)
    for x in (4.5, 5.5):
        p.cyl((x, -.55, 4.35), .12, .3, "chrome", n=12)
        p.lathe((x, -.55, 3.55), [(.12, 0), (.16, .26), (.13, .26), (.12, .05)], "white", 12)
    return p


def pharmacy_shelf():
    """Estante dupla, 8 de largura, cheia dos dois lados."""
    p = Piece("pharmacy_shelf")
    p.box((0, 0, .14), (8, 2.2, .28), "grey", .02)
    p.box((0, 0, 3.7), (7.9, .08, 7), "white", .01)
    for x in (-3.97, 0, 3.97):
        p.box((x, 0, 3.75), (.1, 2.3, 7.2), "white", .02)
    cols = ("white", "white", "offwhite", "offwhite", "teal_l", "grey_l", "blue", "green", "yellow", "red", "teal")
    rnd = random.Random(3)
    for z in (.3, 1.7, 3.1, 4.5, 5.9):
        p.box((0, 0, z), (7.9, 2.3, .08), "grey_l", .01, seg=1)
        for s in (-1, 1):
            for x0 in (-3.85, .12):
                x = x0
                while x < x0 + 3.1:  # grupos de caixas iguais, como numa farmacia
                    w, h, c = rnd.uniform(.28, .6), rnd.uniform(.5, 1.0), rnd.choice(cols)
                    for _ in range(rnd.randint(1, 3)):
                        if x + w > x0 + 3.72:
                            break
                        p.box((x + w / 2, s * .62, z + .04 + h / 2), (w, .8, h), c, 0)
                        x += w + .05
                    x += .08
    return p


def stall():
    """Divisorias de uma cabine sanitaria (5.5 de largura, 6 de fundo), sem a porta."""
    p = Piece("restroom_stall")
    for s in (-1, 1):
        p.box((s * 2.7, 0, 3.9), (.14, 5.9, 6.4), "teal_l", .02)
        p.box((s * 2.08, -2.95, 3.9), (1.3, .14, 6.4), "teal_l", .02)
        for y in (-2.8, 2.6):
            p.cyl((s * 2.7, y, .35), .06, .7, "steel", n=10)
    p.box((0, -2.95, 7.2), (5.5, .18, .2), "steel", .03)
    return p


def stall_door():
    """Porta da cabine. Origem na dobradica."""
    p = Piece("restroom_stall_door")
    p.box((1.4, 0, 3.8), (2.76, .12, 6.0), "teal_l", .02)
    for s in (-1, 1):
        p.box((2.5, s * .1, 3.6), (.26, .1, .26), "steel", .04)
    return p


def vanity():
    """Bancada com duas cubas e espelho, 8 de largura."""
    p = Piece("restroom_vanity")
    p.box((0, -.9, 2.7), (8, 1.8, .24), "white", .06, seg=3)
    p.box((0, -1.72, 2.45), (8, .14, .5), "wood", .03)
    for x in (-2, 2):
        p.lathe((x, -.95, 2.82), [(.74, -.04), (.8, .13), (.72, .13), (.56, .05), (.2, .02)], "ceramic", 28, 1, .7)
        p.tube([(x, -.2, 2.8), (x, -.2, 3.5), (x, -.75, 3.5), (x, -.78, 3.32)], .055, "chrome", n=10, bend=.18)
        p.tube([(x, -.75, 2.6), (x, -.75, 1.9), (x, 0, 1.9)], .08, "chrome", n=8, bend=.18)
        p.box((x, -.06, 5.8), (3.2, .1, 3.6), "steel", .02)
        p.box((x, -.12, 5.8), (3.06, .02, 3.46), "mirror", 0)
    p.box((0, -.25, 4.4), (.5, .42, .9), "white", .08, seg=3)
    return p


def trash_bin():
    p = Piece("trash_bin")
    p.lathe((0, 0, 0), [(.55, 0), (.65, 2.2), (.65, 2.3)], "steel", 24)
    p.lathe((0, 0, 2.3), [(.68, 0), (.68, .12), (.5, .4), (.1, .5)], "dark", 24)
    return p


def extinguisher():
    p = Piece("fire_extinguisher")
    p.box((0, -.05, 4), (.6, .1, 1.8), "white", .02)
    p.lathe((0, -.4, 3.1), [(.28, 0), (.3, .08), (.3, 1.2), (.2, 1.42), (.09, 1.5)], "red", 20)
    p.box((0, -.4, 4.72), (.16, .4, .16), "dark", .03)
    p.tube([(.05, -.5, 4.7), (.34, -.5, 4.6), (.36, -.45, 3.6)], .04, "dark", n=6, bend=.15)
    return p


def water_fountain():
    p = Piece("water_fountain")
    p.box((0, -.75, 2.6), (1.7, 1.5, .9), "steel", .12, seg=3)
    p.lathe((0, -.82, 3.06), [(.6, -.04), (.64, .06), (.57, .06), (.4, .02), (.1, .01)], "steel", 24)
    p.tube([(.5, -.4, 3.05), (.5, -.4, 3.3), (.3, -.55, 3.35)], .05, "chrome", bend=.1)
    p.box((0, -1.51, 2.7), (.7, .05, .3), "dark", .02)
    p.box((0, -.15, 4.5), (1.5, .3, 2.6), "steel", .06)
    p.box((0, -.32, 4.6), (.9, .06, 1.3), "dark", .02)
    return p


def hanging_sign(name, front, back, w, h):
    """Placa presa ao forro (z = 0), com os dois lados."""
    p = Piece(name)
    for s in (-1, 1):
        p.cyl((s * w * .4, 0, -.5), .03, 1.0, "steel", n=6)
    p.box((0, 0, -1.0 - h / 2), (w + .1, .2, h + .1), "dark", .02)
    p.decal((0, -.107, -1.0 - h / 2), w, h, front)
    p.decal((0, .107, -1.0 - h / 2), w, h, back, (90, 0, 180))
    return p


def wall_sign(name, px, w, h, d=.1, frame="dark"):
    p = Piece(name)
    p.box((0, -d / 2, 0), (w + .08, d, h + .08), frame, .02)
    p.decal((0, -d - .006, 0), w, h, px)
    return p


def glass_leaf(w=3, h=8.9):
    """Folha da porta automatica de vidro."""
    p = Piece("door_glass_leaf")
    for s in (-1, 1):
        p.box((s * (w / 2 - .11), 0, h / 2), (.22, .2, h), "grey", .02)
    for z, t in ((.25, .5), (h - .12, .24)):
        p.box((0, 0, z), (w - .4, .18, t), "grey", .02)
    p.box((0, 0, h / 2 + .13), (w - .42, .05, h - .72), "white", 0, mat=3)
    p.box((0, 0, 4.4), (w - .44, .07, .1), "white", 0)
    return p


def elevator_door():
    p = Piece("elevator_door")  # uma folha, 2.35 x 8
    p.box((0, 0, 4), (2.35, .16, 7.98), "steel", .02)
    return p


def elevator_car():
    """Cabine 8 x 12 por dentro. Origem no centro do piso; porta em -y."""
    p = Piece("elevator_car")
    p.box((0, 0, .06), (8, 12, .12), "grey", 0)
    p.box((0, 0, 9.9), (8, 12, .2), "white", 0)
    for s in (-1, 1):
        p.box((s * 4.1, 0, 5), (.2, 12.2, 10), "steel", 0)
        p.box((s * 3.97, 0, 1.6), (.06, 11.8, 2.6), "wood", .02)
        p.tube([(s * 4, -5, 3.4), (s * 3.75, -5, 3.4), (s * 3.75, 5, 3.4), (s * 4, 5, 3.4)], .07, "steel", bend=.12)
        p.box((s * 3.15, -6.05, 5), (1.7, .12, 10), "steel", 0)
    p.box((0, 6.1, 5), (8.4, .2, 10), "steel", 0)
    p.box((0, 5.97, 1.6), (7.8, .06, 2.6), "wood", .02)
    p.box((0, -6.05, 9), (4.6, .12, 2), "steel", 0)
    p.box((0, 5.98, 6), (6, .03, 4), "mirror", 0)
    for y in (-3, 3):
        p.box((0, y, 9.78), (5, 1.6, .06), "white", .01, mat=2)
    p.box((3.2, -5.94, 4.4), (.6, .06, 1.8), "dark", .02)
    for i in range(4):
        p.cyl((3.2, -5.9, 5 - i * .36), .11, .05, "yellow" if i == 1 else "grey_l", "y", n=12)
    return p


def call_button():
    p = Piece("elevator_call_button")
    p.box((0, -.04, 0), (.5, .08, .9), "steel", .02)
    for z, c in ((.18, "yellow"), (-.18, "grey_l")):
        p.cyl((0, -.1, z), .12, .05, c, "y", n=14)
    return p


def handrail_wall(length):
    p = Piece("corridor_handrail_%g" % length)
    p.box((0, -.3, 2.8), (length, .14, .42), "wood", .06, seg=2)
    n = max(2, round(length / 4))
    for i in range(n):
        x = -length / 2 + .5 + i * (length - 1) / (n - 1)
        p.box((x, -.13, 2.8), (.14, .26, .2), "steel", .02)
    return p


def small_headwall():
    """Painel de leito para box de atendimento, 7 de largura."""
    p = Piece("bay_headwall")
    p.box((0, -.08, 4.6), (7, .16, 5), "wood", .03)
    p.box((0, -.24, 5), (6.6, .2, .8), "white", .06, seg=3)
    p.box((0, -.35, 5.32), (6.4, .03, .07), "teal", .01)
    for x, c in ((-2.6, "green"), (-2.0, "yellow"), (-1.4, "white")):
        p.cyl((x, -.37, 4.94), .17, .08, "steel", "y", n=14)
        p.cyl((x, -.41, 4.94), .1, .07, c, "y", n=12)
    for x in (1.2, 1.8, 2.5):
        p.box((x, -.35, 4.94), (.46, .04, .46), "offwhite", .02)
        for d in (-.1, .1):
            p.box((x, -.375, 4.94 + d), (.15, .02, .05), "dark", 0)
    p.box((0, -.28, 6.7), (3.4, .36, .28), "white", .07, seg=3)
    p.box((0, -.3, 6.54), (3.2, .22, .05), "white", .01, mat=2)
    return p
