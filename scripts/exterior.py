"""Area externa do hospital: blender -b --factory-startup -P scripts/exterior.py -- [escala %] [cameras] [amostras]
Junta ground_floor.blend (z = 0) e second_floor.blend (z = 14) so para as imagens; o layout traz apenas o que e novo aqui:
faixas, telhado, casa da escada (z = 28), cobertura da ambulancia, heliponto e terreno. Rua ao sul (y negativo)."""
import math
import os
import random
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
import arch as A
import common as C
import furniture_exterior as E
import furniture_ground as G
import furniture_second as S
import kit
from arch import frame, panel, put, slab, wall, window
from common import base, double

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SCALE = int(args[0]) if args else 100
ONLY = args[1].split(",") if len(args) > 1 and args[1] != "todas" else None
SAMPLES = int(args[2]) if len(args) > 2 else 192
OUT = os.path.join(kit.BASE, "previews", "externa")
os.makedirs(OUT, exist_ok=True)
R = 28                                                       # piso do telhado
A.M.update(
    asphalt=A.grid_mat("Asfalto", (84, 86, 88), (80, 82, 84), 24, 24, .95, .01, .05),
    grass=A.grid_mat("Grama", (106, 134, 78), (106, 134, 78), 9, 7, 1, 0, 0),
    walk=A.grid_mat("Calcada", (186, 183, 175), (150, 148, 142), 6, 6, .9, .05, .06, bump=.3),
    roof=A.grid_mat("Telhado", (196, 197, 194), (172, 174, 172), 8, 40, .9, .05, .04),
    pad=A.grid_mat("Heliponto", (92, 97, 100), (76, 80, 83), 12, 12, .9, .04, .04),
    line=kit.material("Tinta", (236, 236, 230), .8), yline=kit.material("TintaAmarela", (226, 180, 60), .8),
    red=kit.material("Vermelho", (178, 40, 34), .45), metal=kit.material("ChapaEscura", (70, 76, 80), .4, .5),
)


def lawn():
    """Manchas suaves na grama, no lugar dos ladrilhos."""
    m = A.M["grass"]
    N, K = m.node_tree.nodes, m.node_tree.links
    geo, no, ramp = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeTexNoise"), N.new("ShaderNodeValToRGB")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = .35, 12
    K.new(geo.outputs["Position"], no.inputs["Vector"])
    K.new(no.outputs[0], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = .3, A.lin((86, 114, 62))
    e[1].position, e[1].color = .7, A.lin((122, 146, 90))
    K.new(ramp.outputs[0], N["Principled BSDF"].inputs["Base Color"])


lawn()


# ---------- os dois andares, so como cenario ----------
def bring(name, dz):
    with bpy.data.libraries.load(os.path.join(kit.BASE, name)) as (src, dst):
        dst.objects = [n for n in src.objects if not n.startswith(("prov", "sol", "cam", "piso_grama"))]
    for o in dst.objects:
        o.location.z += dz
        if o.type == "LIGHT" and (o.location.y > 40 and not (o.location.x > 108) or o.location.z > dz + 12.5):
            bpy.data.objects.remove(o)
            continue
        A.scene.collection.objects.link(o)
        o["interno"] = 1


bring("ground_floor.blend", 0)
bring("second_floor.blend", 14)


# ---------- faixas, platibanda e pilastras ----------
def ring(name, z0, z1, m, out=0, t=1.0, sides="snwe", skip=()):
    """Anel em volta do predio. skip: trechos (lado, inicio, fim) que ficam de fora."""
    for s in sides:
        n = 128 if s in "sn" else 96
        cuts, cur = [], -out if s in "sn" else t
        for a, b in sorted((a, b) for q, a, b in skip if q == s):
            cuts.append((cur, a))
            cur = b
        cuts.append((cur, n + out if s in "sn" else n - t))
        for a, b in cuts:
            if b - a < .01:
                continue
            lo, hi = {"s": ((a, -out), (b, t)), "n": ((a, 96 - t), (b, 96 + out)), "w": ((-out, a), (t, b)), "e": ((128 - t, a), (128 + out, b))}[s]
            slab(name, (*lo, z0), (*hi, z1), m)


HOUSE = (("e", 40, 96), ("n", 114.25, 129))                   # trechos em que a casa da escada sobe no lugar da platibanda
ring("faixa_entrepiso", 12, 14, "stone", .15)
ring("parede_alta", 26, 28, "brick")
ring("filete", 25.85, 26.15, "metal", .12, .5)
ring("platibanda", 28, 30.7, "brick", skip=HOUSE)
ring("rufo", 30.7, 31, "metal", .12, 1.12, skip=HOUSE)
ring("soco", 0, 1, "stone", .12, .06, skip=(("s", 18, 30), ("s", 50, 60), ("s", 62, 74), ("s", 76, 86), ("w", 42, 50)))
for z in (12, 26):                                            # acabamento por dentro do vao da escada
    for lo, hi in (((126.9, 79), (127, 95)), ((115.25, 94.9), (127, 95)), ((115.25, 79), (115.3, 95))):
        slab("acabamento", (*lo, z), (*hi, z + (1.95 if hi[0] < 116 else 2)), "paint")
slab("borda", (115.25, 79, 26), (127, 79.05, 27.95), "paint")
for z in (12, 26):                                            # caixa do elevador entre os andares
    for lo, hi in (((108, 52), (117.5, 52.25)), ((108, 65.25), (117.5, 65.5)), ((108, 52.25), (108.25, 65.25)), ((117.25, 52.25), (117.5, 65.25))):
        slab("poco", (*lo, z + .5), (*hi, z + (1 if z == 12 else 1.4)), "concrete")
for k in range(1, 8):
    slab("pilastra", (16 * k - .7, -.35, 14), (16 * k + .7, 0, 25.85), "brick")
for x0 in range(0, 128, 16):
    slab("peitoril_ext", (x0 + 2.7, -.3, 16.75), (x0 + 13.3, .1, 17), "stone")
    slab("verga_ext", (x0 + 2.7, -.2, 23.5), (x0 + 13.3, .05, 23.9), "metal")
for a, b, z in ((4, 16, 3), (32, 44, 3), (91, 109, 2), (115, 125, 5)):
    slab("peitoril_ext", (a - .3, -.3, z - .25), (b + .3, .1, z), "stone")
for x, y, a in ((-.12, 12, -90), (-.12, 82, -90), (32, 96.12, 180), (80, 96.12, 180), (128.12, 20, 90), (128.12, 66, 90)):
    put((E.downspout, 28), (x, y, 0), a)                      # do telhado ao chao
for x in (17.2, 30.9, 48, 60.95, 75.05, 89.9, 111):
    put(E.wall_lamp, (x, 0, 9.3))

# ---------- telhado ----------
for x0, y0, x1, y1 in ((1, 1, 127, 52.25), (1, 52.25, 108.25, 95), (117.25, 52.25, 127, 65.25), (108.25, 65.25, 127, 79), (108.25, 79, 115.25, 95)):
    slab("laje", (x0, y0, 26.5), (x1, y1, 27.9), "concrete")
for x0, y0, x1, y1, m in ((1, 1, 127, 40, "roof"), (1, 40, 108, 95, "roof"), (108, 66.25, 114.25, 95, "roof"), (108, 40, 127, 52.25, "vinyl"),
                          (117.25, 52.25, 127, 65.25, "vinyl"), (108, 65.25, 127, 66.25, "vinyl"), (114.25, 66.25, 127, 79, "vinyl"), (114.25, 79, 115.25, 95, "vinyl")):
    slab("cobertura", (x0, y0, 27.9), (x1, y1, 28), m)

# casa da escada e do elevador: 10 livres, mesma planta do hall do 2o andar
A.Z = R
T = 10
wall(0, 40.5, 109, 127, [(113, 123, 3, 8)], 1, 1, top=T)
wall(1, 108.5, 41, 65.25, [(42, 50, 0, 8)], 1, 1, top=T)
wall(0, 65.75, 109, 114.25, (), 1, -1, top=T)
wall(1, 114.75, 66.25, 95, (), 1, 1, top=T)
wall(1, 127.5, 41, 95, [(69.5, 77.5, 3, 8)], 1, -1, top=T)
wall(0, 95.5, 115.25, 127, (), 1, -1, top=T)
for x0, y0, x1, y1 in ((108, 40, 109, 41), (127, 40, 128, 41), (127, 95, 128, 96), (114.25, 95, 115.25, 96), (108, 65.25, 109, 66.25)):
    slab("canto", (x0, y0, 0), (x1, y1, T), "brick")
slab("parede", (114.25, 65.25, 0), (115.25, 66.25, T), "paint")
window(0, 40.5, 113, 123, 3, 8, 3, 1)
window(1, 127.5, 69.5, 77.5, 3, 8, 2, -1)
frame(1, 108.5, 42, 50, 8, 1)
double(1, 108.5, 42, 50, 88, -1)
wall(0, 52, 109, 117.75, [(110.45, 115.05, 0, 8)], top=T)
frame(0, 52, 110.45, 115.05, 8)
wall(1, 117.5, 52.25, 65.75, top=T)
wall(0, 65.5, 115.25, 117.25, sides=(1,), top=T)
for s in (-1, 1):
    put(G.elevator_door, (112.75 + s * 1.17, 52.42, .02))
slab("soleira", (110.45, 51.75, 0), (115.05, 52.6, .03), "steel", False)
put(G.call_button, (116.3, 51.75, 4.2))
put((S.guard_rail, 5.9), (124.05, 78.85, 0))
put((E.plate, "sign_helipad_inside", "Helipad", 3.4, .8, .42), (109, 46, 9), 90)
put((G.hanging_sign, "sign_exit", G.EXIT, G.EXIT, 1.7, .86), (121, 66, T))
put(G.extinguisher, (117.75, 60, 0), 90)
put(G.gurney, (120, 42.9, 0), 90)
for x0, y0, x1, y1 in ((108, 40, 128, 66.25), (114.25, 66.25, 128, 96)):
    slab("laje_casa", (x0, y0, T), (x1, y1, T + .9), "concrete")
slab("forro", (109, 41, T - .06), (127, 65.25, T), "ceil", False)
slab("forro", (115.25, 66.25, T - .06), (127, 95, T), "ceil", False)
for lo, hi in (((107.85, 39.85), (128.15, 40.5)), ((107.85, 40.5), (108.5, 66.4)), ((108.5, 65.75), (114.1, 66.4)), ((114.1, 65.75), (114.75, 96.15)), ((114.75, 95.5), (128.15, 96.15)), ((127.5, 40.5), (128.15, 95.5))):
    slab("rufo", (*lo, T + .7), (*hi, T + 1.15), "metal")
for x, y in ((113, 46), (122, 46), (122.4, 58), (121.5, 71), (121.2, 86)):
    panel(x, y, 420, z=T - .06)
put((E.plate, "sign_helipad", "HELIPAD", 6.4, 1.3, .75), (108, 46, 9.1), -90)
put(E.wall_lamp, (108, 40.9, 7.5), -90)
put(E.wall_lamp, (108, 51.6, 7.5), -90)

# heliponto: 48 x 48, 2 acima do telhado, com rampa ate a porta
PX, PY = 64, 46
slab("heliponto", (PX - 24, PY - 24, 1), (PX + 24, PY + 24, 2), "pad")
for x in (-19, 0, 19):
    for y in (-19, 0, 19):
        slab("coluna", (PX + x - .6, PY + y - .6, 0), (PX + x + .6, PY + y + .6, 1), "concrete")
put(E.helipad_marks, (PX, PY, 2.0))
for k in range(7):
    t = -21 + k * 7
    for x, y in ((t, -23.5), (t, 23.5), (-23.5, t), (23.5, t)):
        if not (x == 23.5 and abs(y) < 5):
            put(E.pad_light, (PX + x, PY + y, 2))
for k in range(6):
    t = -20 + k * 8
    put(E.safety_net, (PX + t, PY - 24, 1.9), 0)
    put(E.safety_net, (PX + t, PY + 24, 1.9), 180)
    put(E.safety_net, (PX - 24, PY + t, 1.9), -90)
    if abs(t) > 4.5:
        put(E.safety_net, (PX + 24, PY + t, 1.9), 90)
RX0, RX1 = PX + 24, 102                                       # rampa de 14 para subir 2
o = slab("rampa", (RX0, 42, 0), (RX1, 50, .3), "pad")
L = math.hypot(RX1 - RX0, 2)
o.rotation_euler = (0, math.atan2(2, RX1 - RX0), 0)
o.scale = (L, 8, .3)
o.location = ((RX0 + RX1) / 2 - .15 * 2 / L, 46, R + 1 - .15)
A.REC["blocos"].pop()
A.REC["rampas"] = [["rampa", [round(v, 3) for v in o.location], [round(L, 3), 8, .3], round(math.degrees(o.rotation_euler[1]), 3), "pad"]]
for y in (42.15, 49.85):
    put((E.ramp_rail, RX1 - RX0, 2), ((RX0 + RX1) / 2, y, 0))
for y in (43.4, 48.6):                                        # faixas do caminho ate a porta
    slab("pintura", (RX1, y - .15, 0), (107.4, y + .15, .02), "yline", False)
put(E.windsock, (96, 79, 0))
for x, y, r in ((16, 24, 0), (16, 44, 0), (16, 66, 90), (98, 18, 0), (72, 84, 0)):
    put(E.hvac, (x, y, 0), r)
for x, y in ((28, 14), (30, 80), (46, 86), (88, 86), (112, 20), (84, 11), (52, 10)):
    put(E.roof_vent, (x, y, 0))
A.Z = 0

# ---------- letreiros da fachada ----------
put(E.h_emblem, (38.6, 0, 28.3))
put((E.letters, "sign_hospital_name", "RIDGEVIEW MEDICAL CENTER", 2.5, "teal", .3), (70.5, 0, 28.35))


# ---------- marquises ----------
def canopy(x0, x1, y0, y1, z0, z1, m, cols, light):
    slab("marquise", (x0, y0, z0), (x1, y1, z1), "metal")
    slab("marquise_forro", (x0 + .4, y0 + .4, z0 - .06), (x1 - .4, y1 - .1, z0), "wood", False)
    for a, b, c, d in ((x0 - .1, y0 - .1, x1 + .1, y0), (x0 - .1, y0, x0, y1), (x1, y0, x1 + .1, y1)):
        slab("marquise_testa", (a, b, z0 - .1), (c, d, z1 + .1), m)
    for x, y in cols:
        slab("coluna", (x - .45, y - .45, 0), (x + .45, y + .45, z0), "metal")
        slab("coluna_base", (x - .7, y - .7, -.6), (x + .7, y + .7, .6), "stone")
    for x, y in light:
        panel(x, y, 420, z=z0 - .06)


canopy(57, 79, -11, 0, 11, 13, "metal", ((58.2, -9.9), (77.8, -9.9)), ((63, -5.5), (73, -5.5)))
put((E.letters, "sign_main_entrance", "MAIN ENTRANCE", 1.1, "white", .16), (68, -11.1, 12))
canopy(14, 34, -10, 0, 11, 13, "red", ((15.2, -8.9), (32.8, -8.9)), ((19.5, -5), (28.5, -5)))
put((E.letters, "sign_emergency_letters", "EMERGENCY", 1.35, "white", .16), (24, -10.1, 12))

# cobertura da ambulancia: 48 x 24, 14 livres
canopy(-24, 0, 22, 70, 14, 16.2, "red", ((-22.6, 23.4), (-22.6, 46), (-22.6, 68.6), (-1.4, 23.4), (-1.4, 68.6)), [(x, y) for x in (-17.5, -7) for y in (30, 46, 62)])
slab("marquise_testa", (-24.1, 70, 13.9), (0, 70.1, 16.3), "red")
put((E.letters, "sign_ambulance_entrance", "AMBULANCE ENTRANCE", 1.35, "white", .16), (-24.1, 46, 15.1), -90)
put((E.letters, "sign_ambulance_side", "AMBULANCE", 1.35, "white", .16), (-12, 21.9, 15.1))
put((E.plate, "sign_trauma_door", "Trauma Center", 5.4, 1, .55), (0, 46, 9.6), -90)
for y in (41, 51):
    put(E.wall_lamp, (0, y, 8.2), -90)
for y in (41.2, 50.8):
    put(E.bollard, (-1.4, y, 0))
put(E.ambulance, (-15, 33, -.4), -90)
put(E.ambulance, (-15, 59, -.4), -90)
put(G.gurney, (-6.5, 45, 0), 90)
put(G.trash_bin, (-1.2, 53.6, 0))

# ---------- terreno ----------
G0, AS = -1.0, -.4                                            # base do terreno e asfalto
for name, x0, y0, x1, y1, z, m in (
        ("calcada", -4, -12, 132, 0, 0, "walk"), ("calcada", 128, 0, 132, 100, 0, "walk"), ("calcada", -4, 96, 128, 100, 0, "walk"),
        ("calcada", -4, 0, 0, 22, 0, "walk"), ("calcada", -4, 70, 0, 96, 0, "walk"), ("calcada", -4, 22, 0, 70, 0, "walk"),
        ("calcada", -22, 42.5, -4, 49.5, 0, "walk"),
        ("calcada", -72, -80, -56, -72, 0, "walk"), ("calcada", -32, -80, 112, -72, 0, "walk"), ("calcada", 136, -80, 152, -72, 0, "walk"),
        ("asfalto", -56, -12, -28, 84, AS, "asphalt"), ("asfalto", -28, 22, -22, 70, AS, "asphalt"),
        ("asfalto", -22, 22, -4, 42.5, AS, "asphalt"), ("asfalto", -22, 49.5, -4, 70, AS, "asphalt"),
        ("asfalto", -56, -36, 136, -12, AS, "asphalt"), ("asfalto", 0, -56, 110, -36, AS, "asphalt"),
        ("asfalto", -56, -80, -32, -36, AS, "asphalt"), ("asfalto", 112, -80, 136, -36, AS, "asphalt"),
        ("grama", -28, -12, -4, 22, -.08, "grass"), ("grama", -28, 70, -4, 100, -.08, "grass"), ("grama", -56, 84, -28, 100, -.08, "grass"),
        ("grama", -72, -72, -56, 120, -.08, "grass"), ("grama", -56, 100, 152, 120, -.08, "grass"), ("grama", 132, -12, 152, 100, -.08, "grass"),
        ("grama", 136, -72, 152, -12, -.08, "grass"), ("grama", -32, -72, 0, -36, -.08, "grass"), ("grama", 110, -72, 112, -36, -.08, "grass"),
        ("grama", 0, -72, 110, -56, -.08, "grass")):
    slab(name, (x0, y0, G0), (x1, y1, z), m)


def paint(x0, y0, x1, y1, m="line", z=AS):
    slab("pintura", (min(x0, x1), min(y0, y1), z), (max(x0, x1), max(y0, y1), z + .02), m, False)


for x in range(0, 111, 10):                                   # 11 vagas de 10 x 20
    paint(x - .15, -55.6, x + .15, -36)
for x in range(0, 110, 10):
    put(E.wheel_stop, (x + 5, -54, AS))
for x in (60, 70):                                            # vagas acessiveis, com faixa zebrada entre elas e o meio-fio
    put((E.plate, "sign_accessible", "ACCESSIBLE\nPARKING", 2.6, 1.5, .34, "blue", "white", 5.4), (x + 5, -57.2, 0), 180)
    for k in range(5):
        paint(x + 2.4 + k * 1.1, -38.4, x + 3 + k * 1.1, -36.6, "line")
for x in range(-28, 110, 8):                                  # eixo da via interna
    if not (60 <= x <= 72):
        paint(x, -24.2, x + 5, -23.9, "yline")
for k in range(8):                                            # faixa de pedestres ate a entrada
    paint(63.2 + k * 1.4, -35.4, 63.9 + k * 1.4, -12.6)
for x in (-44, 124):
    for y in range(-70, -38, 8):
        paint(x - .15, y, x + .15, y + 5, "yline")
paint(-55, -71.4, -44.6, -70.6)
paint(124.6, -71.4, 135, -70.6)
for y0, y1 in ((24.6, 41.6), (50.4, 67.4)):                   # baias da ambulancia
    paint(-27, y0, -4.6, y0 + .35, "yline")
    paint(-27, y1 - .35, -4.6, y1, "yline")
put(E.ground_text, (-34, 33, AS + .01), -90)
put(E.ground_text, (-34, 59, AS + .01), -90)
for x in (59.5, 62.5, 73.5, 76.5):
    put(E.bollard, (x, -11.5, 0))
for x in (16.6, 31.4):
    put(E.bollard, (x, -10.9, 0))

# mobiliario e plantas
put(E.monument_sign, (-16, -64, -.08))
put((E.plate, "sign_way_emergency", "EMERGENCY\nAMBULANCE", 6.4, 2.6, .72, "red", "white", 7), (-29.4, -8, -.08))
put((E.plate, "sign_way_parking", "PATIENT\nPARKING", 5, 2.6, .72, "blue", "white", 7), (-3, -38.5, -.08), -90)
put(E.hydrant, (92, -70.4, -.08))
for x in (40.5, 93.2, 101):
    put(E.bench, (x, -1.9, 0))
for x in (44.6, 88.6):
    put(G.trash_bin, (x, -1.4, 0))
for x in (25, 85):
    put((E.street_lamp, 2), (x, -58.2, -.08))
for x, y, r in ((-30, -2, -90), (-30, 86, -90), (134, 20, -90), (134, 60, -90), (138, -40, -90)):
    put(E.street_lamp, (x, y, -.08), r)
rnd = random.Random(5)
TREES = [(-64, y) for y in (-56, -30, -4, 22, 48, 74, 98)] + [(x, -64.5) for x in (7, 46, 66, 105)] + [(142, y) for y in (-60, -22, 6, 34, 62, 90)]
TREES += [(-17, 5), (-16, 88), (-42, 102), (14, 111), (46, 111), (78, 111), (110, 111), (-25, -44)]
for i, (x, y) in enumerate(TREES):
    put((E.tree, i % 3), (x + rnd.uniform(-1, 1), y + rnd.uniform(-.6, .6), -.08), i * 67 % 360)
for x in (2.4, 6.2, 10, 35.4, 49.6, 53.4, 82, 85.4, 110, 113.6, 117.2, 120.8, 124.4):
    put((E.shrub, 3.2), (x, -1.5, 0), 180 * (int(x) % 2))
for x0, x1 in ((.4, 12), (108, 126.4)):
    for a, b, c, d in ((x0, -3.2, x1, -2.9), (x0, -2.9, x0 + .3, 0), (x1 - .3, -2.9, x1, 0)):
        slab("canteiro", (a, b, 0), (c, d, .45), "stone")
    slab("terra", (x0 + .3, -2.9, 0), (x1 - .3, -.1, .3), "wood", False)
for x in (-22, -19, -13, -10):
    put((E.shrub, 3.2), (x, -60.6, -.08))
for y in range(-8, 20, 4):
    put((E.shrub, 4.4), (-5.6, y + .5, -.08), 90)

# ---------- cenario provisorio: rua publica e arvores ao fundo ----------
slab("prov_rua", (-400, -112, -1.2), (500, -80, AS), "asphalt")
for x in range(-390, 490, 16):
    slab("prov_pintura", (x, -96.2, AS), (x + 8, -95.8, AS + .02), "yline")
for x0, y0, x1, y1 in ((-400, -500, 500, -112), (-400, 120, 500, 500), (-400, -80, -72, 120), (152, -80, 500, 120)):
    slab("prov_grama", (x0, y0, -1.2), (x1, y1, -.1), "grass")
n = len(A.REC["pecas"])
for i in range(170):
    a = i / 170 * 2 * math.pi
    r = rnd.uniform(150, 280)
    x, y = 40 + 1.25 * r * math.cos(a), 10 + r * math.sin(a)
    if -118 < y < 128 and -76 < x < 156 or -118 < y < -74:
        continue
    o = put((E.tree, i % 3), (x, y, -.2), rnd.uniform(0, 360))
    o.name, o.scale = "prov_arvore", [rnd.uniform(1.2, 1.9)] * 3
del A.REC["pecas"][n:]


# ---------- ceu ----------
def sky():
    A.sky((.5, .62, -.6), 4.6)
    w = A.scene.world
    N, K = w.node_tree.nodes, w.node_tree.links
    bg = N["Background"]
    geo, sep, ramp, noise, mix, cr = (N.new("ShaderNode" + t) for t in ("TexCoord", "SeparateXYZ", "ValToRGB", "TexNoise", "MixRGB", "ValToRGB"))
    K.new(geo.outputs["Generated"], sep.inputs[0])
    K.new(sep.outputs["Z"], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0, (.62, .78, .95, 1)
    e[1].position, e[1].color = .6, (.13, .32, .72, 1)
    m = N.new("ShaderNodeMapping")
    m.inputs["Scale"].default_value = (1.6, 1.6, 6)
    K.new(geo.outputs["Generated"], m.inputs[0])
    K.new(m.outputs[0], noise.inputs["Vector"])
    noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 1.7, 9
    K.new(noise.outputs[0], cr.inputs[0])
    c = cr.color_ramp.elements
    c[0].position, c[0].color = .56, (0, 0, 0, 1)
    c[1].position, c[1].color = .82, (.8, .8, .8, 1)
    K.new(cr.outputs[0], mix.inputs[0])
    K.new(ramp.outputs[0], mix.inputs[1])
    mix.inputs[2].default_value = (1, 1, 1, 1)
    K.new(mix.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = 1.05


sky()

# ---------- conferencia ----------
bpy.context.view_layer.update()
A.REC["blocos"] = [b for b in A.REC["blocos"] if not b[0].startswith("prov")]
print("CONF --- terreo e terreno")
C.check((68, -20), [("entrada principal", 56, 80, -12, 0), ("entrada da emergencia", 14, 34, -12, 0), ("saguao", 49, 87, 1, 39), ("vagas", 0, 110, -56, -36),
                    ("baias da ambulancia", -28, 0, 22, 70), ("caminho da maca", -22, 0, 42.5, 49.5), ("calcada dos fundos", -4, 132, 96, 100), ("totem", -32, -2, -70, -38)],
        org=(-72, -80), size=(224, 200))
print("CONF --- telhado")
C.check((105, 46), [("telhado", 2, 107, 2, 94), ("hall do telhado", 109.2, 126.8, 41.2, 51.6), ("topo da escada", 115.4, 121, 66.5, 78.8)],
        [(115.25, 127, 79, 95), (108.25, 117.25, 52.3, 65.2)], z=R)
print("CONF --- heliponto")
C.check((64, 46), [("heliponto", 40, 88, 22, 70)], z=R + 2)
A.report()
A.save_layout(os.path.join(kit.BASE, "export", "exterior_layout.json"))

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(kit.BASE, "exterior.blend"))


# ---------- imagens ----------
SHOTS = {  # posicao, alvo, lente, exposicao, o que some
    "fachada": ((-44, -112, 24), (46, -4, 6), 25, 0, None),
    "frente": ((98, -56, 10), (57, 0, 13), 19, 0, None),
    "entrada": ((46, -30, 6.2), (70, -2, 7.6), 22, 0, None),
    "emergencia": ((4, -32, 6.2), (26, -2, 7.4), 22, 0, None),
    "ambulancia": ((-52, 12, 9), (-9, 46, 6), 21, 0, None),
    "ambulancia_perto": ((-38, 48, 5.6), (-14, 33, 4.2), 25, 0, None),
    "doca": ((-21, 47.6, 6), (0, 44.6, 5.2), 17, .3, None),
    "heliponto": ((27, 8, 46), (72, 50, 29), 21, 0, None),
    "heliponto_porta": ((82, 33, 36.4), (110, 49, 32.5), 20, 0, None),
    "casa_escada": ((125.4, 42.4, 35.2), (113, 62, 31.4), 17, 0, None),
    "fundos": ((168, 150, 40), (84, 60, 14), 24, .7, None),
    "aerea": ((-84, -128, 118), (48, 14, 4), 27, 0, None),
    "topo": ((40, 19.9, 390), (40, 20, 0), 38, 0, None),
}
A.setup_render(SCALE, SAMPLES)
A.scene.cycles.transparent_max_bounces = 16
for name, shot in SHOTS.items():
    if not ONLY or name in ONLY:
        A.shoot(os.path.join(OUT, name + ".jpg"), *shot)
