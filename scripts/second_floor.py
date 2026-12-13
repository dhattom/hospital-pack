"""2o andar do hospital (128 x 96 x 12): blender -b --factory-startup -P scripts/second_floor.py -- [escala %] [cameras] [amostras]
Piso em z = 0 neste arquivo; no predio ele fica 14 acima do terreo. Quartos y 0-28, corredor 28-40, fundos 40-96.
Nomes com "prov" sao cenario provisorio, fora do layout."""
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
import arch as A
import common as C
import furniture as F
import furniture_ground as G
import furniture_second as S
import kit
from arch import H, frame, panel, put, slab, wall, window
from common import base, bay_track, double, stair_rail, swing
from kit import Piece

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SCALE = int(args[0]) if args else 100
ONLY = args[1].split(",") if len(args) > 1 and args[1] != "todas" else None
SAMPLES = int(args[2]) if len(args) > 2 else 192
OUT = os.path.join(kit.BASE, "previews", "segundo")
os.makedirs(OUT, exist_ok=True)
ART2, ART3 = (1552, 640, 480, 384), (1056, 712, 400, 304)
ARTS = (("wall_art", F.ART, 5, 4), ("wall_art_2", ART2, 5, 4), ("wall_art_3", ART3, 5, 3.8))
A.M["blind"] = kit.material("Persiana", (226, 222, 210), .9)

# ---------- pisos e forro ----------
for x0, y0, x1, y1, m in ((0, 0, 128, 40, "vinyl"), (0, 40, 94, 96, "vinyl"), (94, 40, 108, 66, "vinyl"), (94, 66, 108, 96, "plank"),
                          (108, 40, 128, 52.25, "vinyl"), (117.25, 52.25, 128, 65.25, "vinyl"), (108, 65.25, 115.25, 96, "vinyl"),
                          (115.25, 65.25, 128, 79, "vinyl"), (127, 79, 128, 96, "vinyl"), (115.25, 95, 127, 96, "vinyl")):
    slab("piso", (x0, y0, -1), (x1, y1, 0), m)
for x0, y0, x1, y1 in ((0, 0, 128, 52.25), (0, 52.25, 108.25, 96), (117.25, 52.25, 128, 65.25), (108.25, 65.25, 128, 79), (108.25, 79, 115.25, 96), (115.25, 95, 128, 96), (127, 79, 128, 95)):
    slab("forro", (x0, y0, H), (x1, y1, H + .5), "ceil")  # vaos do elevador e da escada, que sobem ao telhado

# ---------- paredes externas ----------
ROOMS = [16 * i for i in range(8)]
wall(0, .5, 1, 127, [(x + 3, x + 13, 3, 9.5) for x in ROOMS], 1, 1)
wall(0, 95.5, 1, 127, [(11, 21, 3, 9.5), (97, 105, 3, 9.5)], 1, -1)
wall(1, .5, 1, 95, [(31, 37, 3, 9.5)], 1, 1)
wall(1, 127.5, 1, 95, [(31, 37, 3, 9.5), (43, 49, 3, 9.5), (69.5, 77.5, 3, 9.5)], 1, -1)
for x, y in ((0, 0), (127, 0), (0, 95), (127, 95)):
    slab("canto", (x, y, 0), (x + 1, y + 1, H), "brick")
for x in ROOMS:
    window(0, .5, x + 3, x + 13, 3, 9.5, 3, 1)
    slab("persiana", (x + 3, .86, 8.5), (x + 13, .92, 9.45), "blind", False)
    slab("persiana_barra", (x + 3, .83, 8.42), (x + 13, .95, 8.52), "frame", False)
window(0, 95.5, 11, 21, 3, 9.5, 3, -1)
window(0, 95.5, 97, 105, 3, 9.5, 3, -1)
window(1, .5, 31, 37, 3, 9.5, 2, 1)
for a, b in ((31, 37), (43, 49), (69.5, 77.5)):
    window(1, 127.5, a, b, 3, 9.5, 2, -1)

# ---------- paredes internas ----------
FRONT = [(x + 2, x + 6.5, 0, 8) for x in ROOMS]
BACK = [(12, 20, 0, 8), (40, 48, 0, 8), (64, 72, 0, 8), (84, 104, 0, 10), (112, 124, 0, 10)]
wall(0, 28, 1, 127, FRONT)
wall(0, 40, 1, 127, BACK)
for a, b, z0, z1 in FRONT:
    frame(0, 28, a, b, z1)
for a, b, z0, z1 in BACK:
    frame(0, 40, a, b, z1)
for x in ROOMS[1:]:
    wall(1, x, 1, 27.75)
wall(1, 32, 40.25, 95)
wall(1, 56, 40.25, 63.75)
wall(1, 56, 64.25, 95, tile=(-1, 1))
wall(1, 80, 40.25, 95)
wall(0, 64, 32.25, 79.75, [(40, 48, 0, 8), (64, 72, 0, 8)])
for a in (40, 64):
    frame(0, 64, a, a + 8, 8)
wall(0, 66, 80.25, 107.75, [(86, 90.5, 0, 8), (99, 103.5, 0, 8)])
for a in (86, 99):
    frame(0, 66, a, a + 4.5, 8)
wall(1, 94, 66.25, 95)
wall(1, 108, 40.25, 95)
wall(0, 52, 108.25, 117.75, [(110.45, 115.05, 0, 8)])
frame(0, 52, 110.45, 115.05, 8)
wall(1, 117.5, 52.25, 65.75)
wall(0, 65.5, 108.25, 117.25)
wall(1, 115, 65.75, 95, [(67.5, 72, 0, 8)])
frame(1, 115, 67.5, 72, 8)
for x0, x1, a in ((32.25, 55.67, 40), (56.33, 79.75, 64)):  # azulejo das salas de cirurgia
    slab("azulejo", (x0, 94.92, 0), (x1, 95, H), "tile_w", False)
    slab("azulejo", (x0, 64.25, 0), (a, 64.33, H), "tile_w", False)
    slab("azulejo", (a + 8, 64.25, 0), (x1, 64.33, H), "tile_w", False)
    slab("azulejo", (a, 64.25, 8), (a + 8, 64.33, H), "tile_w", False)
slab("azulejo", (32.25, 64.33, 0), (32.33, 94.92, H), "tile_w", False)
slab("azulejo", (79.67, 64.33, 0), (79.75, 94.92, H), "tile_w", False)

double(0, 40, 12, 20, 86, 1)
double(0, 40, 40, 48, 86, 1)
double(0, 40, 64, 72, 0)
double(0, 64, 40, 48, 86, 1)
double(0, 64, 64, 72, 0)
swing(86.13, 66, 0, 4.24, 84)
swing(103.37, 66, 180, 4.24, -86, False)
swing(115, 71.87, -90, 4.24, 0, False)


# ---------- quartos 201 a 208 ----------
def curtain_track():
    """Trilho em U do leito: sai 9.45 da parede, 14 de largura; z = 0 no trilho."""
    p = Piece("bed_curtain_track")
    p.tube([(0, -7, 0), (9.45, -7, 0), (9.45, 7, 0), (0, 7, 0)], .06, "steel", n=8, bend=1.4)
    for x, y in ((4.75, -7), (9.45, -4), (9.45, 0), (9.45, 4), (4.75, 7)):
        p.cyl((x, y, .25), .03, .5, "steel", n=6)
    return p


def bed(x, y, rot):
    """Leito completo; a cabeceira fica do lado local +y."""
    put(F.bed_base, (x, y, 0), rot)
    put(F.bed_deck, (x, y, 0), rot)
    put(F.bed_back, (x - (.72 if rot == 90 else -.72), y, 1.96), rot, 30)


def room(i):
    X = 16 * i
    w = .75 if i == 0 else 0                  # a parede externa e mais grossa
    e = .75 if i == 7 else 0
    L, R = X + .25 + w, X + 15.75 - e
    put(F.headwall, (L, 9.5, 0), 90)
    bed(L + 4.45, 9.5, 90)
    put(F.vitals_monitor, (X + 1.7 + w, 6.1, 0), 108)
    put(F.iv_pole, (X + 1.8 + w, 12.6, 0), 70)
    put(F.bedside_cabinet, (L + 1.5, 14.9, 0), 90)
    put(F.overbed_table, (X + 7.1 + w, 12.9, 0), (188, 174, 196)[i % 3])
    put(F.recliner, (X + 13.6 + w * .3 - e, 2.95, 0), (195, 190, 199)[i % 3])
    put(F.wardrobe, (R - 1.05, 15.9, 0), -90)
    put(F.wall_tv, (R, 9.5, 7.2), -90)
    put((F.framed, "whiteboard", F.BOARD, 2.4, 3, "steel"), (R, 5.3, 6.6), -90)
    n, px = ARTS[i % 3][:2]
    put((F.framed, n + "_small", px, 3.4, 2.72 if i % 3 < 2 else 2.58), (X + 11.1, 18.5, 6.4))
    put(F.handwash, (L, 21.4, 0), 90)
    swing(X + 2.13, 28, 0, 4.24, -84 if w else -87)
    put((S.room_sign, i), (X + 7.45, 28.25, 5.6), 180)
    put(curtain_track, (L, 9.4, H - .5))
    put((F.curtain, 3.2), (X + 2.1 + w, 16.4, H - .5))
    # banheiro
    slab("piso_banheiro", (X + 9, 19, 0), (R, 27.75, .02), "tile_f", False)
    wall(0, 18.75, X + 8.5, R, tile=(1,))
    wall(1, X + 8.75, 19, 27.75, [(22.9, 27.4, 0, 8)], tile=(1,))
    frame(1, X + 8.75, 22.9, 27.4, 8)
    slab("azulejo", (X + 9.08, 27.67, 0), (R, 27.75, H), "tile_w", False)
    slab("azulejo", (R - .08, 19.08, 0), (R, 27.67, H), "tile_w", False)
    put(F.toilet, (X + 14 - e * .4, 19.08, 0), 180)
    put(F.grab_bar, (R - .08, 20.8, 3.2), -90)
    put((F.grab_bar, 1.5), (X + 12.8 - e * .4, 19.08, 4.1), 180)
    put(F.bathroom_sink, (X + 10.5, 19.08, 0), 180)
    put(F.shower, (X + 12.7 - e * .6, 27.67, 0))
    put((F.door_leaf, 4.4, 7.95, "door_sliding", False, True), (X + 8.26, 20.72, .03), 90)
    slab("trilho_porta", (X + 8.08, 18.5, 8), (X + 8.5, 27.7, 8.35), "frame", False)
    for x, y in ((10, 5), (10, 13), (4, 23)):
        panel(X + x, y, 420)
    panel(X + 13, 23, 260)


for i in range(8):
    room(i)

# ---------- corredor ----------
for i, X in enumerate(ROOMS):
    b = X + 17.4 if i < 7 else 126.4
    put((G.handrail_wall, round(b - X - 8.4, 2)), ((X + 8.4 + b) / 2, 28.25, 0), 180)
    if i % 2 == 0:
        put((F.framed, *ARTS[(i // 2) % 3]), (X + 12.6, 28.25, 6.6), 180)
for a, b in ((2, 11.4), (20.6, 39.4), (48.6, 58.4), (72.6, 83.4), (104.6, 111.4)):
    put((G.handrail_wall, round(b - a, 2)), ((a + b) / 2, 39.75, 0))
put((G.wall_sign, "sign_icu", S.ICU, 5.2, .975), (16, 39.75, 9.2))
put((G.wall_sign, "sign_surgery", S.SURGERY, 3.6, 1), (56, 39.75, 9.2))
put((G.wall_sign, "sign_prep_1", S.PREP1, 1.45, .9), (49.4, 39.75, 6))
put((G.wall_sign, "sign_prep_2", S.PREP2, 1.45, .9), (73.4, 39.75, 6))
put((G.wall_sign, "sign_nurses", S.NURSES, 6, 1.125), (94, 39.75, 11))
for x in (28, 78):
    put((F.framed, *ARTS[x % 3]), (x, 39.75, 6.6))
put(G.extinguisher, (52.4, 39.75, 0))
put(G.water_fountain, (60, 39.75, 0))
put(G.gurney, (30.5, 37.6, 0), 90)
put(G.wheelchair, (76, 37.4, 0), 6)
put((S.way_sign, "sign_way_west", (S.ARROW_L, S.NURSES, S.ELEVATOR), (S.SURGERY, S.ICU, S.ARROW_R)), (80, 34, H), -90)
put((G.hanging_sign, "sign_exit", G.EXIT, G.EXIT, 1.7, .86), (118, 39, H))

# ---------- UTI ----------
for s, wx, rot in ((1, 1, 90), (-1, 31.75, -90)):
    for k, y in enumerate((50, 68, 86)):
        put(F.headwall, (wx, y, 0), rot)
        bed(wx + s * 4.45, y, rot)
        put(F.vitals_monitor, (wx + s * 1.6, y - 3.6, 0), rot + 18 * s)
        put(S.ventilator, (wx + s * 2.0, y + 4.0, 0), rot - 14 * s)
        put(F.iv_pole, (wx + s * 4.2, y - 4.2 + .2 * k, 0), rot)
        put(F.bedside_cabinet, (wx + s * 1.5, y + 7, 0), rot)
        put(G.stool, (wx + s * 8, y + 4.4, 0), 25 * k)
        t = wx + s * 8.8
        put((F.curtain, 3.2), (t, y - 7.0, H - .5), 90)
        slab("trilho_uti", (t - .06, y - 8.6, H - .56), (t + .06, y + 8.6, H - .44), "steel", False)
    for y in (59, 77):  # divisoria baixa com vidro
        a, b = sorted((wx, wx + s * 9))
        wall(0, y, a, b, top=3)
        window(0, y, a, b, 3, 8, 3)
        t = wx + s * 9
        slab("pilarete", (t - .15, y - .3, 0), (t + .15, y + .3, 8), "frame")
put(G.reception_desk, (16, 68, 0), -90)
for y, r in ((65.4, -82), (70.6, -97)):
    put(G.office_chair, (18.5, y, 0), r)
put(G.crash_cart, (14, 93.8, 0))
put(F.handwash, (7.9, 40.25, 0), 180)
put(G.trash_bin, (5.4, 41.2, 0))
put(G.medicine_cabinet, (26, 41.1, 0), 180)
put(G.plant, (19.6, 93.2, 0))


# ---------- preparo e cirurgia ----------
def prep(x0, m):
    """Preparo de 24 x 24. x0: canto oeste; m = 1 macas a oeste, -1 a leste."""
    def X(v):
        return x0 + (v if m > 0 else 24 - v)
    for y in (46.2, 56.8):
        put(G.small_headwall, (X(.25), y, 0), 90 * m)
        put(G.gurney, (X(4.8), y, 0), 90 * m)
        put(F.vitals_monitor, (X(1.9), y + 3.2, 0), 110 * m)
        put(F.iv_pole, (X(2.0), y - 2.9, 0), 90 * m)
    put(bay_track, (X(.25), 51.5, H - .5), 0 if m > 0 else 180)
    put((F.curtain, 4, "bay_curtain_4"), (X(3.2), 51.5, H - .5))
    put(S.scrub_sink, (X(20), 63.75, 0))
    put(G.supply_counter, (X(23.75), 48, 0), -90 * m)
    put(G.medicine_cabinet, (X(22.95), 55.4, 0), -90 * m)
    put(G.trash_bin, (X(22.8), 58.8, 0))
    put(G.stool, (X(9), 60.8, 0), 20)
    put(G.lightbox, (X(4), 63.75, 6))


def surgery(cx, m):
    """Sala de cirurgia de 24 x 31, centrada em cx. m espelha a sala."""
    def X(v):
        return cx + v * m
    put(S.or_table, (cx, 80, 0))
    put(G.surgical_light, (X(-2.6), 79.2, H), 0 if m > 0 else 180)
    put(G.surgical_light, (X(2.9), 81.6, H), 180 if m > 0 else 0)
    put(S.anesthesia_machine, (X(3.6), 86.6, 0), -62 * m)
    put(G.stool, (X(.2), 87.2, 0), 15)
    put(S.instrument_table, (X(-4.6), 79.6, 0), 90 * m)
    put(S.mayo_stand, (X(2.9), 77.2, 0), -90 * m)
    put(S.equipment_boom, (X(8.6), 80.8, H), 180 if m > 0 else 0)
    put(F.iv_pole, (X(-2.6), 85.2, 0), 30)
    for y in (71.6, 80.4, 89.2):
        put(G.supply_counter, (X(-11.67), y, 0), 90 * m)
    for y, n, px in ((73, "wall_screen_ct", G.CT), (77.4, "wall_screen_vitals", F.MONITOR)):
        put((S.wall_screen, n, px), (X(11.67), y, 6.4), -90 * m)
    put(G.lightbox, (X(6), 94.92, 6.2))
    put(G.crash_cart, (X(9.6), 93.4, 0))
    put(G.trash_bin, (X(10.6), 66.6, 0))
    put(G.trash_bin, (X(8.9), 66.6, 0))
    put(G.stool, (X(6.6), 74, 0), 50)


prep(32, 1)
prep(56, -1)
surgery(44, 1)
surgery(68, -1)
put((G.wall_sign, "sign_or_1", S.OR1, 1.45, .81), (39, 63.75, 6))
put((G.wall_sign, "sign_or_2", S.OR2, 1.45, .81), (73, 63.75, 6))

# ---------- enfermagem ----------
put(G.reception_desk, (92.2, 42.6, 0))
for x, r in ((89.4, 8), (94.9, -10)):
    put(G.office_chair, (x, 45.2, 0), r)
put(G.control_desk, (93, 54.4, 0))
for x in (91.2, 94.4):
    put(G.office_chair, (x, 56.8, 0), 5)
for y in (48, 56.6):
    put(G.supply_counter, (80.25, y, 0), 90)
put(G.crash_cart, (81.5, 62, 0), 90)
put(G.medicine_cabinet, (106.95, 50, 0), -90)
put(G.medicine_cabinet, (106.95, 54.4, 0), -90)
put(F.handwash, (107.75, 59.4, 0), -90)
put(G.trash_bin, (106.8, 62.2, 0))
put((S.wall_screen, "wall_screen_vitals", F.MONITOR), (93.4, 65.75, 7.2))
put((S.wall_screen, "wall_screen_chart", G.CHART), (97.4, 65.75, 7.2))
put(G.plant, (82.1, 42, 0))
put(G.wheelchair, (95, 63, 0), -8)
put((G.wall_sign, "sign_supplies", S.SUPPLIES, 3.4, .64), (88.25, 65.75, 8.8))
put((G.wall_sign, "sign_staff", S.STAFF, 3.4, .64), (101.25, 65.75, 8.8))
# medicamentos e materiais
for y in (77, 86):
    put(G.pharmacy_shelf, (89.6, y, 0))
for y in (73, 81.4):
    put(G.supply_counter, (80.25, y, 0), 90)
for x in (83, 87.4):
    put(G.medicine_cabinet, (x, 94.2, 0))
put(S.linen_cart, (91.6, 93.6, 0))
# copa da equipe
put(G.supply_counter, (107.75, 88, 0), -90)
put(S.microwave, (106.7, 85.6, 2.91), -90)
put(S.fridge, (106.5, 81.9, 0), -90)
for y in (77.4, 72.8):
    put(S.lockers, (106.85, y, 0), -90)
put(G.sofa, (95.75, 74.6, 0), 90)
put(G.coffee_table, (99, 74.6, 0), 90)
put(F.wall_tv, (94.25, 85.4, 7.2), 90)
put(G.cafe_table, (99.6, 88.6, 0))
for dx, dy, r in ((0, -2.3, 180), (0, 2.3, 0), (-2.3, 0, 90), (2.3, 0, -90)):
    put(G.cafe_chair, (99.6 + dx, 88.6 + dy, 0), r)
put((F.framed, *ARTS[1]), (94.25, 74.6, 6.6), 90)
put(G.plant, (96.1, 93.2, 0))
put(G.trash_bin, (104.2, 94, 0))

# ---------- elevador, escada e rouparia ----------
for s in (-1, 1):
    put(G.elevator_door, (112.75 + s * 1.17, 52.42, .02))
slab("soleira", (110.45, 51.75, 0), (115.05, 52.6, .03), "steel", False)
put(G.call_button, (116.3, 51.75, 4.2))
put((G.wall_sign, "sign_directory", G.DIRECTORY, 4.4, 5.82), (108.25, 46, 6), 90)
put(G.plant, (110, 42, 0))
put((G.wall_sign, "sign_door_%d_%d" % G.D_STAIR[:2], G.D_STAIR, 3.4, .8), (127, 60, 8.75), -90)
put(G.sofa, (125.5, 46, 0), -90)
put(G.extinguisher, (117.75, 61, 0), 90)
put((F.framed, *ARTS[2]), (117.75, 56, 6.6), 90)
put((G.hanging_sign, "sign_exit", G.EXIT, G.EXIT, 1.7, .86), (122.4, 53.5, H))
for y in (78, 84):
    put(S.linen_cart, (110, y, 0), 90)
put(G.pharmacy_shelf, (109.6, 90.4, 0), 90)
put((G.wall_sign, "sign_supplies", S.SUPPLIES, 3.4, .64), (115.25, 69.75, 8.8), 90)

# ---------- luzes ----------
LIGHTS = [(8 + 14 * i, 34) for i in range(9)] + [(x, y) for x in (6, 16, 26) for y in (46, 57, 68, 79, 90)]
LIGHTS += [(x, y) for x in (38, 50, 62, 74) for y in (46, 57)] + [(x + d, y) for x in (44, 68) for d in (-6, 6) for y in (69, 90)]
LIGHTS += [(x, y) for x in (87, 101) for y in (45, 54, 62)] + [(87, 71.5), (87, 81.5), (87, 91), (101, 71), (101, 80), (101, 90)]
LIGHTS += [(113, 46), (122, 46), (122.4, 58), (121.5, 72), (111.5, 72), (111.5, 86)]
for x, y in LIGHTS:
    panel(x, y, 260 if x == 111.5 else 420)

# ---------- cenario provisorio: a escada do terreo e o lado de fora ----------
for k in range(1, 14):
    if k < 7:
        lo, hi = (121, 77.5 + k * 1.5), (127, 79 + k * 1.5)
    elif k == 7:
        lo, hi = (115.25, 88), (127, 95)
    else:
        lo, hi = (115.25, 98.5 - k * 1.5), (121, 100 - k * 1.5)
    slab("prov_degrau", (*lo, -14), (*hi, k - 14.12), "paint", False)
    slab("prov_degrau", (*lo, k - 14.12), (*hi, k - 14), "stone", False)
for loc, rot in (((121.25, 79, -14), 0), ((120.75, 88, -7), 180)):
    put(stair_rail, loc, rot)
    A.REC["pecas"].pop()
for lo, hi in (((114.75, 66, -14), (115.25, 95, -1)), ((127, 66, -14), (127.5, 95, -1)), ((115, 95, -14), (127, 95.5, -1)), ((115, 60, -14.5), (127, 79, -14)),
               ((115, 78.8, -2), (127, 79, -1)), ((115.15, 79, -1), (115.25, 95, 0))):
    slab("prov_parede", lo, hi, "paint")
n = len(A.REC["pecas"])          # lances que sobem ao telhado: ficam no layout da area externa
C.stairs(1.3)
del A.REC["pecas"][n:]
A.REC["blocos"] = [b for b in A.REC["blocos"] if not b[0].endswith("degrau")]
for lo, hi in (((114.75, 79, 12), (115.25, 95, 24)), ((127, 79, 12), (127.5, 95, 24)), ((115, 95, 12), (127, 95.5, 24)), ((115, 78.5, 12), (127, 79, 24)), ((114, 78, 24), (128, 96, 24.5))):
    slab("prov_parede", lo, hi, "paint")
panel(121, 84, 620, z=24)
C.outdoors(-14)
A.sky()

# ---------- conferencia ----------
bpy.context.view_layer.update()
A.REC["blocos"] = [b for b in A.REC["blocos"] if not b[0].startswith("prov") and b[1][2] < 15]
A.REC["luzes"] = [x for x in A.REC["luzes"] if x[2] == H]
AREAS = [("quarto %d" % (201 + i), 16 * i + .5, 16 * i + 15.5, 1, 18.4) for i in range(8)]
AREAS += [("banheiro %d" % (201 + i), 16 * i + 9, 16 * i + 15.5, 19, 27.7) for i in range(8)]
AREAS += [("corredor", 1, 127, 28.5, 39.5), ("UTI", 1, 31.7, 41, 95), ("preparo 1", 33, 55, 41, 63), ("preparo 2", 57, 79, 41, 63),
          ("cirurgia 1", 33, 55, 65, 94.5), ("cirurgia 2", 57, 79, 65, 94.5), ("enfermagem", 81, 107, 41, 65), ("materiais", 81, 93.5, 67, 95),
          ("copa", 94.5, 107, 67, 95), ("hall do elevador", 109, 127, 41, 51.5), ("escada", 116, 127, 66, 78.5), ("rouparia", 109, 114.5, 66, 95)]
C.check((118, 77), AREAS, [(115.25, 127, 79, 95), (108.25, 117.25, 52.3, 65.2)])
A.report()
A.save_layout(os.path.join(kit.BASE, "export", "second_layout.json"))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(kit.BASE, "second_floor.blend"))


# ---------- imagens ----------
def top(o):
    return base(o).startswith(("forro", "moldura", "luz", "prov_p", "prov_a", "sign_way", "sign_exit", "bay_curtain_track", "bed_curtain_track", "trilho_uti"))


SHOTS = {  # posicao, alvo, lente, exposicao, o que some
    "quarto": ((77.2, 17.6, 6.8), (67.2, 6.4, 3.6), 18, 0, None),
    "banheiro": ((74.6, 26.9, 6.8), (77.5, 19.4, 2.8), 17, .2, None),
    "corredor": ((124.6, 34.6, 6.6), (80, 33.6, 4.6), 22, 0, None),
    "uti": ((16, 44.6, 8.4), (15.2, 70, 2.8), 17, 0, None),
    "uti_leito": ((13.6, 62.4, 6.8), (3, 70.4, 3.8), 19, 0, None),
    "preparo": ((46.6, 45, 7.4), (38.6, 60, 3), 17, 0, None),
    "lavatorio": ((42, 52, 6.8), (52, 63, 4), 19, 0, None),
    "cirurgia": ((38.6, 67.6, 7.8), (46.6, 83.6, 3.6), 17, 0, None),
    "cirurgia_2": ((76.6, 93, 7.8), (66.4, 77, 3.4), 18, 0, None),
    "enfermagem": ((103, 33.4, 7), (91, 48, 4), 19, 0, None),
    "enfermagem_dentro": ((104.8, 64.6, 7.4), (88, 47, 3), 18, 0, None),
    "copa": ((95.6, 68.4, 7.4), (104, 86, 3), 17, 0, None),
    "materiais": ((91.8, 67.4, 7.4), (85, 82, 3.4), 17, 0, None),
    "hall": ((122.6, 33.6, 6.6), (114, 51, 4.6), 18, 0, None),
    "escada": ((121.4, 55.4, 7), (121, 84, 1.6), 19, 0, None),
    "planta": ((64, -62, 118), (64, 44, 0), 33, .2, top),
}
A.setup_render(SCALE, SAMPLES)
for name, shot in SHOTS.items():
    if not ONLY or name in ONLY:
        A.shoot(os.path.join(OUT, name + ".jpg"), *shot)
