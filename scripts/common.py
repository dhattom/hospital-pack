"""Partes comuns aos andares: portas, corrimao, trilho de cortina, cenario provisorio e conferencias."""
import math
import random

import bpy
import numpy as np
from mathutils import Vector, noise

import arch as A
import furniture as F
import kit
from arch import put, slab
from kit import Piece


def swing(hx, hy, rot, w, ang, window=True):
    """Folha girada na dobradica. rot: direcao da folha fechada; ang: abertura."""
    r = math.radians(rot + ang)
    put((F.door_leaf, w, 7.85, "door_%g%s" % (round(w, 2), "" if window else "_solid"), window), (hx + w / 2 * math.cos(r), hy + w / 2 * math.sin(r), .03), rot + ang)


def double(ax, pos, a, b, ang=0, s=1):
    """Porta dupla num vao de 8. s: lado para onde abre."""
    w = 3.86
    if ax == 0:
        swing(a + .13, pos, 0, w, s * ang)
        swing(b - .13, pos, 180, w, -s * ang)
    else:
        swing(pos, a + .13, 90, w, -s * ang)
        swing(pos, b - .13, -90, w, s * ang)


def stair_rail():
    """Corrimao de um lance: sobe 7 em 10.5. Origem no pe do lance."""
    p = Piece("stair_rail")
    p.tube([(0, -.6, 3.1), (0, .3, 3.6), (0, 9.2, 9.55), (0, 9.8, 9.55)], .09, "steel", n=10, bend=.3)
    for i in range(6):
        y, z = .75 + i * 1.5, i + 1
        p.cyl((0, y, z + 1.45), .045, 2.95, "steel", n=8)
    return p


def stairs(thin=0):
    """Dois lances de 7 com patamar, com os corrimaos. thin: espessura dos degraus (0 = macicos ate o piso)."""
    def step(x0, x1, y0, y1, k, a=0, b=0):
        slab("degrau", (x0, y0, k - thin if thin else 0), (x1, y1, k - .12), "paint")
        slab("piso_degrau", (x0, y0 - a, k - .12), (x1, y1 + b, k), "stone")
    for k in range(1, 8):  # lance 1, patamar, lance 2
        y0, y1 = (79 + (k - 1) * 1.5, 79 + k * 1.5) if k < 7 else (88, 95)
        step(121 if k < 7 else 115.25, 127, y0, y1, k, a=.06)
    for k in range(8, 14):
        y1 = 88 - (k - 8) * 1.5
        step(115.25, 121, y1 - 1.5, y1, k, b=.06)
    put(stair_rail, (121.25, 79, 0))
    put(stair_rail, (120.75, 88, 7), 180)


def bay_track():
    """Trilho em L de um box: z = 0 no trilho; corre 12 para fora da parede e 8 ao longo dela."""
    p = Piece("bay_curtain_track")
    p.tube([(0, 0, 0), (12, 0, 0), (12, -9, 0)], .06, "steel", n=8, bend=1.4)
    for x, y in ((3, 0), (8, 0), (12, -4), (12, -8.8)):
        p.cyl((x, y, .25), .03, .5, "steel", n=6)
    return p


def outdoors(z=0):
    """Grama, rua e arvores distantes. Nada disso vai no pacote."""
    A.M["grass"], A.M["asphalt"] = kit.material("Grama", (112, 138, 84), 1), kit.material("Asfalto", (84, 86, 88), .95)
    slab("prov_calcada", (-40, -14, z - .6), (170, 0, z - .06), "concrete")
    slab("prov_rua", (-200, -46, z - .8), (330, -14, z - .4), "asphalt")
    slab("prov_grama", (-300, -420, z - .9), (430, 230, z - .62), "grass")
    folha = [kit.material("Arvore", c, 1) for c in ((74, 102, 60), (88, 116, 66), (64, 92, 58), (98, 120, 74))]
    rnd = random.Random(7)
    for t in range(30):
        tx, ty, th = -60 + t * 8.5 + rnd.uniform(-3, 3), -78 - rnd.uniform(0, 50), rnd.uniform(20, 32)
        for k in range(7):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=th * rnd.uniform(.17, .29),
                location=(tx + rnd.uniform(-.26, .26) * th, ty + rnd.uniform(-.26, .26) * th, z + th * rnd.uniform(.35, .85)))
            o = bpy.context.object
            o.name = "prov_arvore"
            for v in o.data.vertices:
                v.co *= 1 + .3 * noise.noise(v.co * .5 + Vector((t, k, 0))) + .22 * noise.noise(v.co * 1.4)
            o.data.materials.append(rnd.choice(folha))


def aabb(o):
    c = [o.matrix_world @ Vector(v) for v in o.bound_box]
    return [min(v[i] for v in c) for i in range(3)], [max(v[i] for v in c) for i in range(3)]


def base(o):
    return o.name.split(".")[0]


def hit(a, b, e=.06):
    return all(a[1][i] < b[2][i] - e and b[1][i] < a[2][i] - e for i in range(3))


def check(start, areas, holes=(), org=(0, 0), size=(128, 96), z=0):
    """Pecas que se cruzam e areas alcancaveis a pe a partir de start. holes: vaos no piso. org, size e z: area e altura do piso."""
    pieces = [(base(o), *aabb(o)) for o in bpy.context.scene.objects if o.type == "MESH" and o.modifiers and not o.get("interno")]
    walls = [(base(o), *aabb(o)) for o in bpy.context.scene.objects if base(o) in ("parede", "degrau", "coluna")]
    ox, oy = org
    SOFT = ("prov", "sign", "bay_curtain", "door", "restroom_stall", "surgical", "xray_tube", "stair_rail", "elevator")
    for i, a in enumerate(pieces):
        if a[0].startswith(SOFT):
            continue
        for b in pieces[i + 1:]:
            if not b[0].startswith(SOFT) and hit(a, b):
                print("CONF pecas se cruzam:", a[0], b[0], [round(v, 1) for v in a[1]], [round(v, 1) for v in b[1]])
        for b in walls:
            if hit(a, b, .1):
                print("CONF peca na parede:", a[0], [round(v, 1) for v in a[1]])
                break
    # circulacao: personagem com 2.6 de largura e 5.5 de altura, portas abertas, a partir da entrada do saguao
    Q = 5                                    # celulas por stud
    free = np.ones((size[0] * Q, size[1] * Q), bool)
    for n, lo, hi in pieces + walls:
        if n.startswith(("door", "sign", "restroom_stall_door", "elevator_door", "elevator_car", "restroom_stall", "stair_rail", "bay_curtain")) or lo[2] - z > 5.5 or hi[2] - z < .3:
            continue
        if n.startswith("tree"):              # so o tronco atrapalha a passagem
            lo, hi = [(u + v) / 2 - .8 for u, v in zip(lo, hi)], [(u + v) / 2 + .8 for u, v in zip(lo, hi)]
        r = 1.3
        free[max(0, int((lo[0] - ox - r) * Q)):max(0, int((hi[0] - ox + r) * Q)), max(0, int((lo[1] - oy - r) * Q)):max(0, int((hi[1] - oy + r) * Q))] = False
    for x0, x1, y0, y1 in holes:
        free[int((x0 - ox - .4) * Q):int((x1 - ox + .4) * Q), int((y0 - oy - .4) * Q):int((y1 - oy + .4) * Q)] = False
    seen = np.zeros_like(free)
    a, b = int((start[0] - ox) * Q), int((start[1] - oy) * Q)
    seen[a, b] = free[a, b]
    while True:
        g = seen.copy()
        g[1:] |= seen[:-1]
        g[:-1] |= seen[1:]
        g[:, 1:] |= seen[:, :-1]
        g[:, :-1] |= seen[:, 1:]
        g &= free
        if (g == seen).all():
            break
        seen = g
    for n, x0, x1, y0, y1 in areas:
        s = (slice(int((x0 - ox) * Q), int((x1 - ox) * Q)), slice(int((y0 - oy) * Q), int((y1 - oy) * Q)))
        print("CONF", n, "alcancavel: %.0f studs2 de %.0f livres" % (seen[s].sum() / Q / Q, free[s].sum() / Q / Q))
