"""Terreo do hospital (128 x 96 x 12): blender -b --factory-startup -P scripts/ground_floor.py -- [escala %] [cameras] [amostras]
Rua em y = 0. Frente y 0-40, corredor 40-52, fundos 52-96. Nomes com "prov" sao cenario provisorio, fora do layout."""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
import arch as A
import common as C
import furniture as F
import furniture_ground as G
import kit
from common import base, bay_track, double, swing
from arch import H, frame, panel, put, slab, wall, window

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SCALE = int(args[0]) if args else 100
ONLY = args[1].split(",") if len(args) > 1 and args[1] != "todas" else None
SAMPLES = int(args[2]) if len(args) > 2 else 192
OUT = os.path.join(kit.BASE, "previews", "terreo")
os.makedirs(OUT, exist_ok=True)
BLANK = (1700, 1782, 14, 1)
ART2, ART3 = (1552, 640, 480, 384), (1056, 712, 400, 304)


# ---------- pisos e forros ----------
for x0, x1, y0, y1, m in ((0, 48, 0, 40, "vinyl"), (48, 88, 0, 40, "lobby"), (88, 112, 0, 40, "plank"), (112, 128, 0, 40, "vinyl"),
                          (0, 128, 40, 52, "vinyl"), (0, 96, 52, 96, "vinyl"), (96, 108, 52, 96, "tile_f"), (108, 128, 52, 96, "vinyl")):
    slab("piso", (x0, y0, -1), (x1, y1, 0), m)
for x0, y0, x1, y1 in ((0, 0, 128, 52.25), (0, 52.25, 108, 96), (108, 65.25, 115, 96), (117.4, 52.25, 128, 79), (115, 65.25, 117.4, 79)):
    slab("forro", (x0, y0, H), (x1, y1, H + .5), "ceil")

# ---------- paredes externas ----------
wall(0, .5, 1, 127, [(4, 16, 3, 9.5), (18, 30, 0, 9), (32, 44, 3, 9.5), (50, 60, .5, 10), (62, 74, 0, 9), (76, 86, .5, 10),
                     (91, 109, 2, 10), (115, 125, 5, 9.5)], 1, 1)
wall(0, 95.5, 1, 127, [], 1, -1)
wall(1, .5, 1, 95, [(42, 50, 0, 8)], 1, 1)
wall(1, 127.5, 1, 95, [(43, 49, 3, 9.5)], 1, -1)
for x, y in ((0, 0), (127, 0), (0, 95), (127, 95)):
    slab("canto", (x, y, 0), (x + 1, y + 1, H), "brick")
for a, b, z0, z1, n in ((4, 16, 3, 9.5, 3), (32, 44, 3, 9.5, 3), (50, 60, .5, 10, 3), (76, 86, .5, 10, 3), (91, 109, 2, 10, 5), (115, 125, 5, 9.5, 3)):
    window(0, .5, a, b, z0, z1, n, 1)
window(1, 127.5, 43, 49, 3, 9.5, 2, -1)
for a in (18, 62):  # entradas automaticas: duas folhas fixas e duas de correr
    frame(0, .5, a, a + 12, 9, 1)
    for i, d in enumerate((0, .24, .24, 0)):
        put((G.glass_leaf, 2.96, 8.8), (a + 1.6 + i * 2.933, .4 + d, .03))
    slab("capacho", (a + 1, 1.1, 0), (a + 11, 6, .04), "skirt", False)

# ---------- paredes internas ----------
FRONT = [(20, 28, 0, 8), (50, 58, 0, 10), (78, 86, 0, 10), (96, 104, 0, 10), (114, 120, 3.5, 8), (121, 125.5, 0, 8)]
BACK = [(12, 20, 0, 8), (48, 56, 0, 8), (73.5, 81.5, 0, 8), (85.5, 93.5, 0, 8), (97, 101.5, 0, 8), (110.45, 115.05, 0, 8), (118, 126.5, 0, 10)]
wall(0, 40, 1, 127, FRONT)
wall(0, 52, 1, 127, BACK)
for a, b, z0, z1 in FRONT + BACK:
    frame(0, 40 if (a, b, z0, z1) in FRONT else 52, a, b, z1, z0=z0)
wall(1, 48, 1, 39.75, [(14, 22, 0, 10)])
wall(1, 88, 1, 39.75, [(12, 28, 0, 10)])
wall(1, 112, 1, 39.75)
frame(1, 48, 14, 22, 10)
frame(1, 88, 12, 28, 10)
wall(1, 32, 52.25, 95)
wall(1, 72, 52.25, 95)
wall(1, 83, 52.25, 83.75)
wall(1, 96, 52.25, 95, tile=(1,))
wall(1, 108, 52.25, 95, tile=(-1,))
slab("azulejo", (96.33, 94.92, 0), (107.67, 95, H), "tile_w", False)
for x0, x1, z0 in ((96.33, 97, 0), (101.5, 107.67, 0), (97, 101.5, 8)):
    slab("azulejo", (x0, 52.25, z0), (x1, 52.33, H), "tile_w", False)
wall(0, 84, 72.25, 95.75, [(74, 81, 3.5, 8), (84, 90.5, 3.5, 8), (91, 95.5, 0, 8)])
window(0, 84, 74, 81, 3.5, 8, 1)
window(0, 84, 84, 90.5, 3.5, 8, 1)
frame(0, 84, 91, 95.5, 8)
wall(1, 117.5, 52.25, 65.75)
wall(0, 65.5, 108.25, 117.25)
wall(1, 115, 65.75, 95, [(67.5, 72, 0, 8)])
frame(1, 115, 67.5, 72, 8)


double(0, 40, 20, 28, 86, -1)
double(0, 52, 12, 20, 86, 1)
double(0, 52, 48, 56, 88, 1)
double(0, 52, 73.5, 81.5, 0)
double(0, 52, 85.5, 93.5, 80, 1)
double(1, .5, 42, 50, 0)
swing(97.13, 52, 0, 4.24, 84, False)
swing(125.37, 40, 180, 4.24, 0)
swing(91.13, 84, 0, 4.24, 84)
swing(115, 71.87, -90, 4.24, 0, False)

# ---------- elevador e escada ----------
EX = 112.75
put(G.elevator_car, (EX, 58.7, 0))
for s in (-1, 1):
    put(G.elevator_door, (EX + s * 3.25, 52.42, .02))
slab("soleira", (110.45, 51.75, 0), (115.05, 52.6, .03), "steel", False)
put(G.call_button, (116.3, 51.75, 4.2))
C.stairs()
slab("borda", (115.25, 78.8, 12), (127, 79, 14), "paint")

# ---------- espera da emergencia ----------
for bx in (6, 13.4, 35, 42.4):
    for y in (9, 19):
        put(G.waiting_chairs, (bx, y, 0))
        put(G.waiting_chairs, (bx, y + 2.75, 0), 180)
put(G.reception_desk, (38.6, 32.5, 0))
for x in (36, 41.2):
    put(G.office_chair, (x, 35, 0), 8 if x < 40 else -12)
put(G.vending, (3.2, 38.3, 0))
put(G.vending, (6.8, 38.3, 0))
put(G.water_fountain, (10.6, 39.75, 0))
put(F.wall_tv, (15.4, 39.75, 7.2))
put(G.trash_bin, (18.2, 38.8, 0))
put(G.plant, (2.4, 2.6, 0))
put(G.plant, (46.4, 2.6, 0), 70)
put(G.wheelchair, (3.4, 32, 0), 80)
put(G.wheelchair, (3.4, 28.2, 0), 96)
put((F.framed, "wall_art", F.ART, 5, 4), (1, 15, 6.6), 90)
put((F.framed, "wall_art_2", ART2, 5, 4), (47.75, 30, 6.6), -90)
put((G.wall_sign, "sign_emergency", G.EMERGENCY, 8, 1.5), (24, 39.75, 9.6))

# ---------- saguao ----------
slab("painel", (59, 39.6, 0), (77, 39.75, H), "wood")
put((G.wall_sign, "sign_logo", G.LOGO, 13, 2.44), (68, 39.6, 7.4))
put(G.reception_desk, (68, 32.5, 0))
for x in (65.4, 70.7):
    put(G.office_chair, (x, 35, 0), 10 if x < 68 else -8)
for x in (55, 81):
    put(G.sofa, (x, 3.4, 0), 180)
    put(G.sofa, (x, 11, 0))
    put(G.coffee_table, (x, 7.2, 0))
for x, y, r in ((49.8, 2.6, 0), (86.2, 2.6, 50), (49.9, 23.8, 120), (86.3, 30.4, 20)):
    put(G.plant, (x, y, 0), r)
put((G.wall_sign, "sign_directory", G.DIRECTORY, 4.4, 5.82), (48.25, 28.5, 6), 90)
put((F.framed, "wall_art_3", ART3, 5, 3.8), (87.75, 33.5, 6.6), -90)
put((G.hanging_sign, "sign_hanging_west", G.GO_W, BLANK, 7.4, .52), (54, 38.6, H))
put((G.hanging_sign, "sign_hanging_east", G.GO_E, BLANK, 7.4, .52), (82, 38.6, H))
put((G.wall_sign, "sign_cafe", G.CAFE, 5, 1.26), (87.75, 20, 11), -90)

# ---------- cafe ----------
put(G.cafe_counter, (105.4, 21, 0), -90)
for y in (17, 25):
    put(G.supply_counter, (111.75, y, 0), -90)
    put((G.wall_sign, "sign_menu", G.MENU, 5.2, 3.27), (111.75, y, 9.8), -90)
for x, y, rs in ((92.6, 6.4, (30, 150, 270)), (99.6, 5.6, (0, 180)), (107, 5.8, (80, 200, 320)), (95.6, 19.5, (20, 200)), (92.4, 33.5, (60, 180, 300)), (108, 34.6, (90, 210, 330))):
    put(G.cafe_table, (x, y, 0), x * 7 % 90)
    for r in rs:  # cadeira de frente para a mesa
        t = math.radians(r)
        put(G.cafe_chair, (x + 2.25 * math.cos(t), y + 2.25 * math.sin(t), 0), r - 90)
put(G.plant, (90, 38, 0), 30)
put(G.trash_bin, (105.4, 38.8, 0))

# ---------- farmacia ----------
slab("balcao", (113.9, 39, 3.35), (120.1, 41.2, 3.5), "stone")
for y in (8, 15, 22):
    put(G.pharmacy_shelf, (119.5, y, 0))
put(G.supply_counter, (112.25, 31, 0), 90)
put(G.medicine_cabinet, (126.2, 30, 0), -90)
put(G.medicine_cabinet, (126.2, 34.2, 0), -90)
put(G.stool, (117, 36.2, 0))
put((G.wall_sign, "sign_pharmacy", G.PHARMACY, 6, 1.51), (117, 40.25, 9.5), 180)

# ---------- corredor ----------
for a, b in ((2, 19), (29, 49), (59, 77), (87, 95), (105, 113)):
    put((G.handrail_wall, b - a), ((a + b) / 2, 40.25, 0), 180)
for a, b in ((2, 11), (21, 47), (57, 72)):
    put((G.handrail_wall, b - a), ((a + b) / 2, 51.75, 0))
for px, x, y, r in ((G.D_TRAUMA, 16, 51.75, 0), (G.D_TREAT, 52, 51.75, 0), (G.D_XRAY, 77.5, 51.75, 0), (G.D_CT, 89.5, 51.75, 0),
                    (G.D_WC, 99.25, 51.75, 0), (G.D_STAIR, 122.2, 51.75, 0)):
    put((G.wall_sign, "sign_door_%d_%d" % px[:2], px, 3.4, .8), (x, y, 8.75 if px != G.D_STAIR else 10.75), r)
put((G.wall_sign, "sign_radiology", G.RADIOLOGY, 5.2, 1.3), (83.5, 51.75, 10.6))
put(G.extinguisher, (83.5, 51.75, 0))
put(G.water_fountain, (104.6, 51.75, 0))
put(G.trash_bin, (107.2, 50.9, 0))
put(G.gurney, (37, 49.5, 0), 90)
put(G.wheelchair, (66.5, 49.2, 0), -8)
put((F.framed, "wall_art", F.ART, 5, 4), (39, 40.25, 6.6), 180)
put((F.framed, "wall_art_2", ART2, 5, 4), (65, 51.75, 6.6))
put((F.framed, "wall_art_3", ART3, 5, 3.8), (68, 40.25, 6.6), 180)
for x, y, r in ((3, 46, 90), (24, 3, 180), (68, 3, 180), (54, 41.3, 180), (82, 41.3, 180)):
    put((G.hanging_sign, "sign_exit", G.EXIT, G.EXIT, 1.7, .86), (x, y, H), r)

# ---------- trauma ----------
for x in (8.5, 24.5):
    put(G.small_headwall, (x, 95, 0))
    put(G.gurney, (x, 89.4, 0))
    put(G.surgical_light, (x - 1.85, 88.4, H))
    put(F.vitals_monitor, (x + 3.2, 92.4, 0), 25)
    put(F.iv_pole, (x - 3.1, 92.2, 0), -20)
    put(G.crash_cart, (x + 6.4 if x < 16 else x - 6.4, 93.6, 0))
    put(G.stool, (x - 2.9, 87, 0))
for y in (60, 68, 76):
    put(G.supply_counter, (1, y, 0), 90)
put(G.medicine_cabinet, (31, 58, 0), -90)
put(G.medicine_cabinet, (31, 62.2, 0), -90)
put(F.handwash, (31.75, 68, 0), -90)
put(G.lightbox, (31.75, 75, 5.8), -90)
put(G.trash_bin, (30.9, 71.2, 0))
put(G.gurney, (16, 72, 0), 90)
put(G.wheelchair, (27.6, 55.2, 0), 160)

# ---------- atendimento ----------


for s, wx, rot in ((1, 32.25, 90), (-1, 71.75, -90)):
    for i, y in enumerate((59.4, 73.75, 88)):
        put(G.small_headwall, (wx, y, 0), rot)
        put(G.gurney, (wx + s * 4.9, y, 0), rot)
        put(F.vitals_monitor, (wx + s * 2.0, y + 3.2, 0), rot + s * 20)
        put(F.iv_pole, (wx + s * 2.0, y - 3.0, 0), rot)
        put(G.stool, (wx + s * 6.5, y + 3.4, 0), 40 * i)
        put(F.bedside_cabinet, (wx + s * 1.1, y - 5.3, 0), rot)
    for y in (66.6, 80.9):
        put(bay_track, (wx, y, H - .5), 0 if s > 0 else 180)
        put((F.curtain, 8, "bay_curtain_8"), (wx + s * 4.6, y, H - .5))
        put((F.curtain, 2.4, "bay_curtain_2"), (wx + s * 12, y - s * 2.8, H - .5), 90)
put(G.reception_desk, (52, 74, 0), 90)
for y, r in ((71.4, 98), (76.6, 80)):
    put(G.office_chair, (49.4, y, 0), r)
put(G.supply_counter, (48, 95, 0))
put(G.supply_counter, (56.2, 95, 0))
put(G.crash_cart, (61.8, 93.9, 0))
put(G.crash_cart, (45.6, 64.2, 0), 90)
put(F.handwash, (45.2, 52.25, 0), 180)
put(G.trash_bin, (42.9, 53.2, 0))
put(G.lightbox, (60.6, 52.25, 6), 180)

# ---------- radiologia ----------
put(G.xray_table, (77.6, 71, 0))
put(G.xray_tube, (77.6, 71, H))
put(G.wall_bucky, (72.25, 61, 0), 90)
put(G.lightbox, (82.75, 64, 6), -90)
put(F.handwash, (82.75, 58.6, 0), -90)
put(G.trash_bin, (82, 61, 0))
put(G.ct_scanner, (88, 71.6, 0))
put(G.stool, (94.9, 55.4, 0))
put(F.iv_pole, (85.2, 64, 0), 30)
put((F.framed, "wall_art", F.ART, 5, 4), (95.75, 64, 6.6), -90)
for x in (77.5, 86):
    put(G.control_desk, (x, 86, 0))
    for d in (-1.8, 1.4):
        put(G.office_chair, (x + d, 88.4, 0), 8 * d)
put(G.supply_counter, (78, 95, 0))
put(G.lightbox, (86.4, 95, 6))
put(G.trash_bin, (84, 94.2, 0))

# ---------- banheiros ----------
for i in range(5):
    y = 67.4 + 5.5 * (i + .5)
    put(G.stall, (104.67, y, .0), -90)
    put(F.toilet, (107.67, y, 0), -90)
    put(G.stall_door, (101.72, y + 1.4, 0), -90 + (78, 6, 34, 2, 8)[i])
put(G.vanity, (107.67, 60.4, 0), -90)
put(G.trash_bin, (106.9, 55.4, 0))
put(G.plant, (98.2, 93, 0))

# ---------- deposito e passagem ----------
for y in (79, 88):
    put(G.pharmacy_shelf, (109.6, y, 0), 90)
put(G.extinguisher, (117.75, 60, 0), 90)
put(G.plant, (125.2, 54.2, 0), 15)
put((F.framed, "wall_art_2", ART2, 5, 4), (127, 66, 6.6), -90)

# ---------- luzes ----------
LIGHTS = [(x, y) for x in (10, 24, 38) for y in (8, 20, 32)] + [(x, y) for x in (56, 68, 80) for y in (8, 20, 31)]
LIGHTS += [(x, y) for x in (94, 106) for y in (8, 21, 34)] + [(119.5, y) for y in (5, 18.5, 33)] + [(8 + 14 * i, 46) for i in range(9)]
LIGHTS += [(x, y) for x in (8.5, 24.5) for y in (59, 72, 83)] + [(x, y) for x in (40, 52, 64) for y in (59, 74, 89)]
LIGHTS += [(74.6, 58), (80.4, 80), (89.5, 59), (89.5, 81), (78, 91), (90, 91), (99, 57), (99, 72), (99, 87), (122.4, 58), (121.5, 72), (111.5, 84)]
for x, y in LIGHTS:
    panel(x, y, 420 if x != 111.5 else 260)

# ---------- cenario provisorio ----------
slab("prov_piso2", (108, 65, 12.5), (128, 79, 14), "vinyl")
for lo, hi in (((114.75, 66, 12), (115.25, 95, 26)), ((127, 66, 12), (127.5, 95, 26)), ((115, 95, 12), (127, 95.5, 26)), ((115, 66, 14), (127, 66.5, 26)), ((114, 66, 26), (128, 96, 26.5))):
    slab("prov_parede", lo, hi, "paint")
panel(121, 85, 620, z=26)
C.outdoors()
A.sky()

# ---------- conferencia ----------
bpy.context.view_layer.update()
A.REC["blocos"] = [b for b in A.REC["blocos"] if not b[0].startswith("prov") and b[1][2] < 15]
A.REC["luzes"] = [x for x in A.REC["luzes"] if x[2] == H]


AREAS = (("espera", 1, 48, 1, 40), ("balcao da espera", 32, 46, 35, 39), ("saguao", 48, 88, 1, 40), ("balcao do saguao", 62, 74, 35, 39), ("cafe", 88, 112, 1, 40),
         ("atras do balcao do cafe", 107, 110, 15, 27), ("farmacia", 112, 127, 1, 40), ("corredor", 1, 127, 40, 52), ("trauma", 1, 32, 53, 95),
         ("atendimento", 33, 71, 53, 95), ("raio-x", 73, 82, 53, 83), ("tomografia", 84, 95, 53, 83), ("comando", 73, 95, 85, 95), ("banheiro", 97, 107, 53, 95),
         ("escada", 116, 127, 66, 78.5), ("deposito", 109, 114.5, 66, 95), ("elevador", 110, 116, 54, 63))
C.check((68, 8), AREAS)
A.report()
A.save_layout(os.path.join(kit.BASE, "export", "ground_layout.json"))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(kit.BASE, "ground_floor.blend"))

# ---------- imagens ----------


def top(o):
    n = base(o)
    return n.startswith(("forro", "moldura", "luz", "prov_p", "prov_a", "sign_hanging", "sign_exit", "bay_curtain_track"))


SHOTS = {  # posicao, alvo, lente, exposicao, o que some
    "espera": ((46.6, 3.2, 8.2), (14, 32, 2.6), 18, 0, None),
    "saguao": ((50.6, 11.8, 7.4), (72.5, 35, 3.9), 18, 0, None),
    "cafe": ((89.4, 37.4, 7.6), (106, 14, 3.4), 18, 0, None),
    "corredor": ((29.6, 43.2, 6.8), (70, 47, 4.4), 21, 0, None),
    "atendimento": ((57.6, 57.4, 8.4), (45, 82, 2.4), 17, 0, None),
    "trauma": ((28.5, 70, 7.4), (9.5, 91, 3.4), 18, 0, None),
    "tomografia": ((91.6, 54.6, 7.4), (87.4, 74, 3.4), 17, 0, None),
    "raiox": ((79.6, 53.4, 7.4), (76.6, 73, 3.6), 17, 0, None),
    "farmacia": ((123.4, 38.4, 7), (117.4, 18, 3.4), 18, 0, None),
    "balcao_farmacia": ((110.6, 50.6, 6.6), (118.6, 38, 5), 20, 0, None),
    "banheiros": ((98.6, 57.6, 7), (104, 73, 3), 17, 0, None),
    "escada": ((122.4, 56.4, 6), (121, 84, 5.4), 19, 0, None),
    "elevador": ((108.2, 41.6, 6), (114.4, 56, 4.2), 18, 0, None),
    "planta": ((64, -62, 118), (64, 44, 0), 33, .2, top),
}
A.setup_render(SCALE, SAMPLES)
for name, shot in SHOTS.items():
    if not ONLY or name in ONLY:
        A.shoot(os.path.join(OUT, name + ".jpg"), *shot)
