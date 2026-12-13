"""Moveis do 2o andar: cirurgia, UTI e enfermagem. Origem no centro da base; a frente olha para -y."""
from furniture import MONITOR, ROOM, caster
from furniture_ground import CT
from kit import Piece

ICU, NURSES, STAFF, SUPPLIES = [(1280, 512 + 49 * i, 256, 48) for i in range(4)]
SURGERY, OR1, OR2 = (512, 1906, 252, 70), (512, 1978, 125, 70), (639, 1978, 125, 70)
PREP1, PREP2 = (1922, 1217, 126, 78), (1922, 1297, 126, 78)
ARROW_L, ARROW_R = (1176, 1777, 46, 60), (1990, 1841, 46, 60)
ELEVATOR = (1836, 1841, 152, 60)


def or_table():
    p = Piece("operating_table")  # 3 x 3.5 x 8
    p.box((0, .2, .16), (2.3, 4.2, .32), "steel", .08, seg=3)
    for x in (-.85, .85):
        for y in (-1.6, 2.0):
            p.cyl((x, y, .1), .16, .2, "rubber", n=12)
    p.box((0, .2, 1.3), (1.1, 1.5, 2.1), "steel", .1, seg=3)
    p.box((0, .2, 2.45), (1.5, 2.2, .3), "grey", .06)
    p.box((0, 0, 2.68), (2.0, 7.8, .16), "steel", .04)
    for y, l in ((-2.75, 2.4), (-.1, 2.7), (2.35, 2.0)):
        p.box((0, y, 2.95), (2.1, l, .4), "dark", .12, seg=3)
    p.box((0, 3.65, 2.98), (1.3, .7, .46), "dark", .16, seg=3)
    p.box((0, -1.5, 3.17), (2.2, 4.4, .06), "blanket", .02)
    for s in (-1, 1):  # trilhos e apoios de braco recolhidos
        p.box((s * 1.12, -.2, 2.68), (.07, 6.6, .14), "chrome", .02)
        p.box((s * 1.31, 1.2, 2.95), (.38, 2.6, .24), "dark", .1, seg=3)
        p.cyl((s * 1.2, 2.1, 3.2), .05, .6, "chrome", n=8)
    p.tube([(1.1, .9, 2.5), (1.4, .9, 2.4), (1.42, .9, 1.7)], .04, "dark", n=6)
    p.box((1.4, .9, 1.5), (.18, .28, .55), "dark", .04)
    return p


def breathing_tube(p, a, b, sag=.5):
    m = [(u + v) / 2 for u, v in zip(a, b)]
    p.tube([a, (a[0], a[1] - .3, a[2] - .1), (m[0], m[1] - .4, m[2] - sag), (b[0], b[1] - .2, b[2] - .1), b], .07, "grey_l", n=8, bend=.3)


def anesthesia_machine():
    p = Piece("anesthesia_machine")
    for x in (-1.05, 1.05):
        for y in (-.75, .75):
            caster(p, x, y, .2)
    p.box((0, 0, .6), (2.5, 1.9, .24), "grey", .06)
    p.box((0, .1, 1.7), (2.4, 1.7, 2.0), "white", .08, seg=3)
    for z in (1.1, 1.72, 2.34):
        p.box((0, -.77, z), (2.2, .06, .56), "offwhite", .03)
        p.box((0, -.82, z + .14), (.9, .06, .07), "steel", .02)
    p.box((0, -.1, 2.82), (2.6, 2.2, .14), "grey_l", .05)
    p.box((0, .55, 4.0), (2.4, .8, 2.3), "white", .08, seg=3)
    for x, c in ((-.75, "yellow"), (-.2, "blue")):  # vaporizadores
        p.cyl((x, .02, 3.6), .22, .75, c, n=18, b=.04)
        p.cyl((x, .02, 4.04), .17, .16, "dark", n=18)
    p.box((.7, .12, 3.6), (.7, .1, .9), "dark", .03)
    for i, c in enumerate(("green", "yellow", "blue")):
        p.cyl((.48 + i * .22, .05, 3.6), .05, .7, c, n=8)
    p.box((-.1, -.2, 5.5), (1.9, .18, 1.4), "dark", .06, rot=(-8, 0, 0))
    p.decal((-.1, -.303, 5.515), 1.7, 1.2, MONITOR, (82, 0, 0))
    p.box((-.1, .2, 5.0), (.2, .5, .2), "grey", .04)
    p.cyl((-1.1, -.5, 3.35), .32, .95, "white", n=20, b=.06)     # absorvedor
    p.cyl((-1.1, -.5, 3.1), .33, .3, "teal_l", n=20, b=0)
    p.lathe((.95, -.85, 2.2), [(.05, 0), (.2, .12), (.25, .35), (.12, .62), (.06, .7)], "green", 14)
    breathing_tube(p, (-1.1, -.8, 3.5), (.6, -.9, 3.0))
    for x in (-.5, .5):
        p.cyl((x, 1.0, 1.9), .25, 2.3, "green" if x < 0 else "blue", n=16, b=.08)
    p.tube([(-1.2, -.9, 2.9), (-1.2, -1.2, 2.9), (1.2, -1.2, 2.9), (1.2, -.9, 2.9)], .05, "steel", bend=.15)
    return p


def mayo_stand():
    p = Piece("mayo_stand")
    p.tube([(-.6, -.7, .1), (-.6, .7, .1), (.6, .7, .1), (.6, -.7, .1)], .07, "steel", bend=.12)
    for x in (-.6, .6):
        p.cyl((x, -.65, .1), .1, .16, "rubber", "x", n=10)
    p.cyl((0, .7, 1.7), .07, 3.2, "chrome", n=12)
    p.box((0, .4, 3.3), (.16, .7, .1), "steel", .03)
    p.box((0, -.1, 3.4), (2.2, 1.5, .1), "steel", .03)
    p.box((0, -.1, 3.46), (2.0, 1.3, .03), "blue", .01)
    for i in range(6):  # instrumentos
        p.box((-.75 + i * .25, -.1 + .05 * (i % 2), 3.5), (.05, .8 - .1 * (i % 3), .03), "chrome", .01, seg=1)
    p.lathe((.75, -.1, 3.47), [(.12, 0), (.2, .14), (.17, .14), (.09, .03)], "steel", 14)
    return p


def instrument_table():
    p = Piece("instrument_table")  # 5 x 3 x 2
    for x in (-2.2, 2.2):
        for y in (-.75, .75):
            caster(p, x, y, .18)
            p.cyl((x, y, 1.5), .06, 2.4, "steel", n=10)
    p.box((0, 0, .8), (4.5, 1.6, .08), "steel", .02)
    p.box((0, 0, 2.72), (5, 2, .1), "steel", .03)
    p.cloth((0, 0, 2.86), (5.1, 2.0), "blue", ny=8, amp=.03, drop=.9, seed=5)
    p.box((-1.1, .1, 2.95), (1.9, 1.3, .1), "steel", .04)
    for i in range(8):
        p.box((-1.85 + i * .21, .1, 3.02), (.05, .95 - .12 * (i % 3), .04), "chrome", .01, seg=1)
    for x, r in ((.5, .26), (1.15, .2)):
        p.lathe((x, .3, 2.88), [(r * .6, 0), (r, .26), (r * .88, .26), (r * .5, .05)], "steel", 18)
    p.box((1.3, -.4, 2.96), (1.0, .6, .16), "linen", .05)
    p.box((.4, -.5, 2.95), (.5, .4, .12), "green", .03)
    for x, c in ((-1.2, "linen"), (.1, "blue"), (1.3, "linen")):
        p.box((x, 0, 1.0), (1.1, 1.2, .34), c, .06)
    return p


def scrub_sink():
    """Lavatorio cirurgico de duas cubas, encosta na parede."""
    p = Piece("scrub_sink")
    p.box((0, -.08, 4.3), (6, .16, 3.4), "steel", .04)
    p.box((0, -.95, 2.2), (6, 1.9, .14), "steel", .04)
    p.box((0, -1.88, 2.62), (6, .12, .95), "steel", .04)
    for x in (-2.94, 0, 2.94):
        p.box((x, -1.0, 2.62), (.12, 1.85, .95), "steel", .04)
    p.box((0, -.6, 1.2), (5.4, 1.0, 1.9), "grey", .06)
    for x in (-1.5, 1.5):
        p.tube([(x, -.12, 3.9), (x, -1.0, 4.2), (x, -1.15, 3.6)], .07, "chrome", n=10, bend=.3)
        p.cyl((x, -1.0, 2.29), .14, .05, "chrome", n=14)
        p.box((x, -1.15, 1.6), (.7, .12, .5), "dark", .05)       # comando de joelho
        p.box((x + .9, -.35, 4.5), (.45, .4, .85), "white", .07, seg=3)
        p.box((x - .9, -.2, 4.6), (.8, .14, .5), "black", .02)
    return p


def equipment_boom():
    """Coluna de teto com prateleiras: z = 0 e o forro."""
    p = Piece("equipment_boom")
    p.cyl((0, 0, -.12), .6, .24, "white", n=24)
    p.cyl((0, 0, -.7), .16, 1.2, "white", n=16)
    p.box((1.1, 0, -1.4), (2.8, .4, .34), "white", .12, seg=3)
    p.box((2.2, 0, -4.4), (.9, .8, 5.8), "white", .1, seg=3)
    for z in (-4.6, -6.0):
        p.box((2.2, -.95, z), (2.2, 1.5, .12), "grey_l", .05)
        for s in (-1, 1):
            p.tube([(2.2 + s * 1.05, -1.6, z + .06), (2.2 + s * 1.05, -1.6, z + .4), (2.2 + s * 1.05, -.3, z + .4)], .03, "steel", n=6, bend=.06)
    p.box((2.0, -.95, -4.1), (1.4, 1.0, .85), "grey", .06)
    p.box((2.0, -1.47, -4.1), (1.2, .03, .6), "black", .01)
    p.box((2.2, -.95, -5.6), (1.7, 1.1, .62), "offwhite", .06)
    for i, c in enumerate(("green", "yellow", "blue")):
        p.cyl((1.75 + i * .22, -1.52, -5.6), .07, .04, c, "y", n=10)
    for i, c in enumerate(("green", "yellow", "white")):
        p.cyl((1.95 + i * .26, -.42, -6.75), .09, .08, c, "y", n=12)
    p.box((2.2, -.7, -2.6), (2.0, .16, 1.4), "black", .04)
    p.decal((2.2, -.786, -2.6), 1.84, 1.24, CT)
    return p


def ventilator():
    p = Piece("icu_ventilator")
    for x in (-.55, .55):
        for y in (-.5, .5):
            caster(p, x, y, .17)
    p.box((0, 0, .48), (1.4, 1.3, .16), "grey", .05)
    p.cyl((0, .1, 1.5), .2, 2.0, "white", n=16)
    p.box((0, 0, 2.95), (1.5, 1.3, 1.4), "white", .12, seg=3)
    p.box((0, -.66, 2.7), (1.2, .05, .5), "teal", .02)
    for x in (-.35, .05):
        p.cyl((x, -.72, 2.68), .11, .12, "grey_l", "y", n=12)
    p.box((0, .1, 3.9), (.2, .2, .7), "grey", .04)
    p.box((0, -.1, 4.75), (1.6, .18, 1.25), "dark", .06, rot=(-10, 0, 0))
    p.decal((0, -.205, 4.77), 1.42, 1.06, MONITOR, (80, 0, 0))
    breathing_tube(p, (-.35, -.8, 2.68), (.9, -1.0, 3.3), .8)
    breathing_tube(p, (.05, -.8, 2.68), (.98, -1.0, 3.4), .6)
    p.tube([(.75, 0, 3.4), (1.0, -.4, 4.0), (.95, -1.0, 3.5)], .04, "steel", n=6, bend=.2)
    return p


def linen_cart():
    p = Piece("linen_cart")
    for x in (-1.8, 1.8):
        for y in (-.75, .75):
            caster(p, x, y, .22)
            p.cyl((x, y, 2.75), .05, 4.6, "chrome", n=8)
    for z in (.62, 2.0, 3.4, 4.95):
        p.box((0, 0, z), (3.9, 1.8, .08), "chrome", .02)
    for z, h in ((.66, 1.0), (2.04, 1.05), (3.44, 1.2)):
        for i in range(4):
            for k in range(3 + (i + int(z)) % 2):
                p.box((-1.42 + i * .95, 0, z + (k + .5) * h / 4.4), (.86, 1.4, h / 4.6), ("linen", "blanket", "linen", "teal_l")[(i + k // 2 + int(z)) % 4], .06, seg=2)
    return p


def wall_screen(name="wall_screen", px=CT, w=3.6, h=2.6):
    p = Piece(name)
    p.box((0, -.1, 0), (w * .4, .2, h * .4), "dark", .03)
    p.box((0, -.28, 0), (w + .2, .18, h + .2), "black", .04)
    p.decal((0, -.376, 0), w, h, px)
    return p


def guard_rail(length):
    p = Piece("stair_guard_%g" % length)
    for z, r in ((3.6, .09), (.35, .05)):
        p.tube([(-length / 2, 0, z), (length / 2, 0, z)], r, "steel", n=10)
    n = round(length / 2)
    for i in range(n + 1):
        p.box((-length / 2 + .1 + i * (length - .2) / n, 0, 1.8), (.14, .14, 3.6), "steel", .03)
    for i in range(int(length / .45)):
        p.cyl((-length / 2 + .3 + i * .45, 0, 1.97), .03, 3.2, "steel", n=6, b=0)
    return p


def fridge():
    p = Piece("staff_fridge")
    p.box((0, .05, 3.5), (3, 2.4, 6.9), "steel", .08, seg=3)
    for z, h in ((5.65, 2.4), (2.25, 4.2)):
        p.box((0, -1.2, z), (2.94, .14, h), "steel", .05)
    for z, h in ((5.1, 1.0), (3.6, 1.2)):
        p.tube([(-1.2, -1.26, z - h / 2), (-1.2, -1.45, z - h / 2), (-1.2, -1.45, z + h / 2), (-1.2, -1.26, z + h / 2)], .05, "chrome", bend=.08)
    for x, z, r, c in ((.4, 5.8, 5, "yellow"), (.85, 5.4, -7, "offwhite"), (.3, 5.2, -3, "teal_l")):
        p.box((x, -1.28, z), (.4, .02, .4), c, 0, rot=(0, r, 0))
    return p


def lockers():
    p = Piece("staff_lockers")  # 4.5 x 7 x 1.6
    p.box((0, 0, .14), (4.4, 1.4, .28), "dark", .02)
    p.box((0, .04, 3.65), (4.5, 1.5, 6.75), "grey", .03)
    for i in range(3):
        for z in (2.0, 5.3):
            x = -1.5 + i * 1.5
            p.box((x, -.73, z), (1.42, .06, 3.2), "teal_l", .03)
            p.box((x + .5, -.79, z), (.1, .08, .4), "steel", .02)
            for k in range(3):
                p.box((x, -.765, z + 1.1 + k * .14), (.7, .02, .05), "dark", 0)
    return p


def microwave():
    p = Piece("microwave")
    p.box((0, 0, .6), (2.0, 1.3, 1.2), "white", .06)
    p.box((-.25, -.67, .6), (1.35, .05, .95), "black", .03)
    p.box((.72, -.67, .6), (.4, .04, .95), "grey", .02)
    p.box((.36, -.74, .6), (.07, .1, .8), "steel", .02)
    return p


def room_sign(i):
    """Numero do quarto (i de 0 a 7) sobre 'Patient Room'."""
    p = Piece("room_sign_%d" % (201 + i))
    p.box((0, -.03, 0), (1.34, .06, 1.34), "steel", .02)
    p.decal((0, -.066, .185), 1.1, .73, (641 + 96 * (i % 4), 897 + 64 * (i // 4), 94, 62))
    p.decal((0, -.066, -.365), 1.1, .37, (640, ROOM[1] + 214, 384, 129))
    return p


def way_sign(name, left, right):
    """Placa de direcao do corredor. left e right: recortes em linha, em cada face."""
    p = Piece(name)
    W, h = 7.4, .62
    for s in (-1, 1):
        p.cyl((s * W * .4, 0, -.5), .03, 1.0, "steel", n=6)
    p.box((0, 0, -1.0 - h / 2), (W + .1, .2, h + .1), "teal", .02)
    for s, cells in ((-1, left), (1, right)):
        ws = [c[2] * h * .84 / c[3] for c in cells]
        gap = (W - .3 - sum(ws)) / max(1, len(cells) - 1)
        x = -W / 2 + .15
        for c, w in zip(cells, ws):
            p.decal(((x + w / 2) * -s, s * .107, -1.0 - h / 2), w, h * .84, c, (90, 0, 0 if s < 0 else 180))
            x += w + gap
    return p
