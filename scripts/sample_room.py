"""Quarto de amostra (16 x 28 x 12): blender -b --factory-startup -P scripts/sample_room.py -- [escala %] [cameras]"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector, noise

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
import furniture as F
import kit
from kit import Piece, material

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SCALE = int(args[0]) if args else 100
ONLY = args[1].split(",") if len(args) > 1 else None
OUT = os.path.join(kit.BASE, "previews")
W, D, H = 16, 28, 12                 # largura, fundo, pe-direito
BW, BD = 7.5, 9.5                    # banheiro, incluindo a parede

decals = bpy.data.images.load(os.path.join(kit.TEX, "decals.png"))
atlas = kit.atlas_material()
MATS = [atlas, material("Telas", rough=.25, emit=.55, image=decals),
        material("Luz", (255, 250, 240), emit=7), material("Vidro", (225, 240, 240), .02, trans=1)]
scene = bpy.context.scene


def put(piece, loc, rot=0, tilt=0):
    o = piece.done(MATS)
    o.location = loc
    o.rotation_euler = (math.radians(tilt), 0, math.radians(rot))
    return o


# ---------- superficies da sala ----------
def grid_mat(name, color, line, w, h, rough, gap=.02, noise=.0, plane="xy", bump=0):
    """Placas com junta, em studs do mundo."""
    m = material(name, color, rough)
    nt = m.node_tree
    N, L, b = nt.nodes, nt.links, nt.nodes["Principled BSDF"]
    geo, sep, com = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeCombineXYZ")
    L.new(geo.outputs["Position"], sep.inputs[0])
    if plane == "xy":
        L.new(sep.outputs["X"], com.inputs[0])
        L.new(sep.outputs["Y"], com.inputs[1])
    else:
        add = N.new("ShaderNodeMath")
        L.new(sep.outputs["X"], add.inputs[0])
        L.new(sep.outputs["Y"], add.inputs[1])
        L.new(add.outputs[0], com.inputs[0])
        L.new(sep.outputs["Z"], com.inputs[1])
    br = N.new("ShaderNodeTexBrick")
    br.offset = 0

    def lin(c):
        return (*[(v / 255) ** 2.2 for v in c], 1)
    br.inputs["Color1"].default_value = lin(color)
    br.inputs["Color2"].default_value = lin([v * (1 - noise) for v in color])
    br.inputs["Mortar"].default_value = lin(line)
    for k, v in (("Scale", 1), ("Mortar Size", gap), ("Mortar Smooth", .1), ("Brick Width", w), ("Row Height", h)):
        br.inputs[k].default_value = v
    L.new(com.outputs[0], br.inputs["Vector"])
    L.new(br.outputs["Color"], b.inputs["Base Color"])
    if bump:
        bp = N.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.invert = True
        L.new(br.outputs["Fac"], bp.inputs["Height"])
        L.new(bp.outputs[0], b.inputs["Normal"])
    return m


paint = material("Parede", (233, 229, 219), .75)
accent = material("Faixa", (22, 98, 108), .6)
skirt = material("Rodape", (92, 100, 103), .6)
vinyl = grid_mat("Piso", (190, 193, 192), (166, 170, 170), 4, 4, .3, .012, .05)
tile_f = grid_mat("PisoBanheiro", (150, 160, 162), (120, 128, 130), 1, 1, .4, .03, .06, bump=.2)
tile_w = grid_mat("Azulejo", (236, 238, 235), (198, 202, 200), 2, 1, .18, .02, .02, "wall", .25)
ceil = grid_mat("Forro", (238, 238, 234), (205, 206, 203), 4, 2, .9, .05, .02, bump=.3)
frame = material("Esquadria", (70, 76, 80), .4, .6)


def slab(name, lo, hi, m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=[(a + b) / 2 for a, b in zip(lo, hi)])
    o = bpy.context.object
    o.name, o.scale = name, [b - a for a, b in zip(lo, hi)]
    o.data.materials.append(m)
    return o


def wall(lo, hi, opening=None, stripe=True, m=paint):
    """Parede reta com vao opcional (a0, a1, z0, z1) no eixo mais longo."""
    ax = 0 if hi[0] - lo[0] > hi[1] - lo[1] else 1
    parts = [(lo[ax], hi[ax], 0, H)]
    if opening:
        a0, a1, z0, z1 = opening
        parts = [(lo[ax], a0, 0, H), (a1, hi[ax], 0, H), (a0, a1, z1, H)] + ([(a0, a1, 0, z0)] if z0 else [])
    for a, b, z0, z1 in parts:
        if b - a < .01:
            continue
        l, h = [*lo, z0], [*hi, z1]
        l[ax], h[ax] = a, b
        slab("parede", l, h, m)
        for z2, z3, e, mm in ((0, .5, .05, skirt), (3.3, 3.8, .025, accent)):
            if stripe and z0 <= z2 and z1 >= z3:
                l2, h2 = [*lo, z2], [*hi, z3]
                l2[ax], h2[ax] = a, b
                l2[1 - ax] -= e
                h2[1 - ax] += e
                slab("faixa", l2, h2, mm)


slab("piso", (0, 0, -.5), (W, D, 0), vinyl)
slab("piso_banheiro", (.25, .25, 0), (BW - .5, BD - .5, .02), tile_f)
slab("forro", (0, 0, H), (W, D, H + .5), ceil)
DX = 11.75                           # centro da porta do corredor
WX0, WX1 = 3, 13                     # janela
BY0, BY1 = .6, 5.1                   # porta do banheiro
wall((0, -.25), (W, .25), (DX - 2.25, DX + 2.25, 0, 8))
wall((-.25, 0), (.25, D))
wall((W - .25, 0), (W + .25, D))
wall((0, D - .5), (W, D + .5), (WX0, WX1, 3, 9.5), stripe=False)
slab("rodape", (0, D - .55, 0), (W, D - .5, .5), skirt)
wall((BW - .5, 0), (BW, BD), (BY0, BY1, 0, 8))
wall((0, BD - .5), (BW, BD))
for lo, hi in (((.25, .25, 0), (.34, BD - .5, H)), ((.25, .25, 0), (BW - .5, .34, H)), ((.25, BD - .59, 0), (BW - .5, BD - .5, H))):
    slab("azulejo", lo, hi, tile_w)
for y0, y1, z0, z1 in ((.25, BY0, 0, H), (BY1, BD - .5, 0, H), (BY0, BY1, 8, H)):
    slab("azulejo", (BW - .59, y0, z0), (BW - .5, y1, z1), tile_w)


def jamb(axis, a0, a1, t0, t1, h=8):
    """Batente: dois montantes e uma travessa dentro do vao."""
    for lo, hi in (((a0, 0), (a0 + .12, h)), ((a1 - .12, 0), (a1, h)), ((a0, h - .12), (a1, h))):
        l, u = (lo[0], t0 - .06, lo[1]), (hi[0], t1 + .06, hi[1])
        if axis == 1:
            l, u = (t0 - .06, lo[0], lo[1]), (t1 + .06, hi[0], hi[1])
        slab("batente", l, u, frame)


jamb(0, DX - 2.25, DX + 2.25, -.25, .25)
jamb(1, BY0, BY1, BW - .5, BW)

# janela: peitoril, montantes, vidro e persiana recolhida
slab("peitoril", (WX0 - .2, D - .95, 2.85), (WX1 + .2, D - .4, 3), material("Pedra", (214, 212, 205), .3))
for x in (WX0, WX0 + 3.3, WX1 - 3.5, WX1 - .2):
    slab("montante", (x, D - .15, 3), (x + .2, D + .15, 9.5), frame)
for z in (3, 9.3):
    slab("travessa", (WX0, D - .15, z), (WX1, D + .15, z + .2), frame)
glass = slab("vidro", (WX0, D - .02, 3), (WX1, D + .02, 9.5), MATS[3])
glass.visible_shadow = False
slab("persiana", (WX0, D - .42, 8.5), (WX1, D - .36, 9.45), material("Tecido", (226, 222, 210), .9))
slab("persiana_barra", (WX0, D - .45, 8.42), (WX1, D - .33, 8.52), frame)


def panel(x, y, energy, w=4, d=2):
    """Luminaria embutida no forro."""
    slab("moldura", (x - w / 2, y - d / 2, H - .06), (x + w / 2, y + d / 2, H), paint)
    slab("luz", (x - w / 2 + .12, y - d / 2 + .12, H - .08), (x + w / 2 - .12, y + d / 2 - .12, H - .05), MATS[2])
    li = bpy.data.lights.new("painel", "AREA")
    li.shape, li.size, li.size_y, li.energy, li.color = "RECTANGLE", w, d, energy, (1, .95, .88)
    o = bpy.data.objects.new("painel", li)
    o.location = (x, y, H - .12)
    o.visible_camera = False
    scene.collection.objects.link(o)


for x, y in ((6, 23), (6, 15), (12, 5)):
    panel(x, y, 420)
panel(2, 5, 260)

# ---------- moveis ----------
BY = 18.5
wallx = W - .25
put(F.headwall(), (wallx, BY, 0), -90)
bed = (wallx - 4.45, BY, 0)
put(F.bed_base(), bed, -90)
put(F.bed_deck(), bed, -90)
put(F.bed_back(), (bed[0] + .72, BY, 1.96), -90, 30)
put(F.vitals_monitor(), (14.3, BY + 3.4, 0), -72)
put(F.iv_pole(), (14.2, BY - 3.1, 0), -110)
put(F.bedside_cabinet(), (wallx - 1.1, BY - 5.4, 0), -90)
put(F.overbed_table(), (8.9, BY - 3.4, 0), 8)
put(F.recliner(), (4.2, 24.6, 0), 32)
put(F.wardrobe(), (1.3, 12.1, 0), 90)
put(F.wall_tv(), (.25, BY, 7.2), 90)
put(F.framed("whiteboard", F.BOARD, 2.4, 3, "steel"), (.25, BY + 4.2, 6.6), 90)
put(F.framed("wall_art", F.ART, 3.4, 2.72), (4.9, BD, 6.4), 180)
put(F.handwash(), (wallx, 6.6, 0), -90)
put(F.door_leaf(4.2, 7.85), (DX + 2.0, 2.3, .03), 93)
put(F.framed("room_sign", F.ROOM, 1.1, 1.1, "steel", .06), (DX - 3.2, -.25, 5.6))
# trilho e cortina recolhida
track = Piece("curtain_track")
track.tube([(W - .3, 11.6, H - .5), (6.3, 11.6, H - .5), (6.3, 25.6, H - .5), (W - .3, 25.6, H - .5)], .06, "steel", n=8, bend=1.4)
for x, y in ((11, 11.6), (6.3, 14.5), (6.3, 18.5), (6.3, 22.5), (11, 25.6)):
    track.cyl((x, y, H - .25), .03, .5, "steel", n=6)
put(track, (0, 0, 0))
put(F.curtain(3.2), (W - 2.1, 11.6, H - .5))
# banheiro, com porta de correr pelo lado da passagem
put(F.toilet(), (2.0, BD - .59, 0))
put(F.grab_bar(), (.34, 7.2, 3.2), 90)
put(F.grab_bar(1.5), (3.2, BD - .59, 4.1))
put(F.bathroom_sink(), (5.5, BD - .59, 0))
put(F.shower(), (3.3, .34, 0), 180)
put(F.door_leaf(4.4, 7.95, "door_sliding", False, True), (BW + .24, 7.28, .03), -90)
slab("trilho_porta", (BW, .3, 8), (BW + .42, BD, 8.35), frame)

# ---------- luz de fora e fundo ----------
w = bpy.data.worlds.new("ceu")
scene.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.62, .78, 1, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 1.1
sun = bpy.data.objects.new("sol", bpy.data.lights.new("sol", "SUN"))
sun.data.energy, sun.data.angle, sun.data.color = 7, .02, (1, .9, .76)
sun.rotation_euler = Vector((.42, -.72, -.62)).to_track_quat("-Z", "Y").to_euler()
scene.collection.objects.link(sun)
slab("gramado", (-200, D + 1, -14.2), (220, 400, -14), material("Grama", (112, 138, 84), 1))
folha = [material("Arvore", c, 1) for c in ((74, 102, 60), (88, 116, 66), (64, 92, 58), (98, 120, 74))]
rnd = random.Random(7)
for t in range(34):  # arvores distantes: copas de varios volumes irregulares
    tx, ty, th = -75 + t * 5 + rnd.uniform(-3, 3), D + 80 + rnd.uniform(0, 70), rnd.uniform(9, 17)
    for k in range(7):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=th * rnd.uniform(.2, .34),
            location=(tx + rnd.uniform(-.3, .3) * th, ty + rnd.uniform(-.3, .3) * th, -14 + th * rnd.uniform(.5, 1)))
        me = bpy.context.object.data
        for v in me.vertices:
            v.co *= 1 + .3 * noise.noise(v.co * .9 + Vector((t, k, 0))) + .22 * noise.noise(v.co * 2.6)
        me.materials.append(rnd.choice(folha))
# trecho do corredor, so para nao ver o vazio pela porta
slab("corredor", (-12, -12.25, -.5), (28, -.25, 0), vinyl)
slab("corredor_parede", (-12, -12.75, 0), (28, -12.25, H), paint)
slab("corredor_faixa", (-12, -12.25, 3.3), (28, -12.22, 3.8), accent)
slab("corredor_rodape", (-12, -12.25, 0), (28, -12.2, .5), skirt)
slab("corredor_forro", (-12, -12.75, H), (28, -.25, H + .5), ceil)
panel(8, -6, 420)

# ---------- conferencia ----------
total = 0
for o in bpy.data.objects:
    if o.type == "MESH" and o.data.materials and o.data.materials[0] == atlas:
        o.data.calc_loop_triangles()
        xs = [v.co for v in o.data.vertices]
        size = [round(max(v[i] for v in xs) - min(v[i] for v in xs), 2) for i in (0, 2, 1)]
        total += len(o.data.loop_triangles)
        print("PECA", o.name, "LxAxF", size, "tris", len(o.data.loop_triangles), "base", round(min(v[2] for v in xs), 2))
print("TOTAL tris", total)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(kit.BASE, "sample_room.blend"))

# ---------- render ----------
bpy.ops.preferences.addon_enable(module="cycles")
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"
prefs.get_devices()
for d in prefs.devices:
    d.use = d.type == "OPTIX"
scene.render.engine = "CYCLES"
c = scene.cycles
c.device, c.samples, c.use_denoising, c.denoiser, c.sample_clamp_indirect = "GPU", 256, True, "OPENIMAGEDENOISE", 6
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 1920, 1080, SCALE
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 94
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.clip_start, cam.data.clip_end = .1, 1000
SHOTS = {  # posicao, alvo, lente, exposicao, corte do forro
    "quarto": ((3.0, 10.2, 6.6), (12.4, 21.5, 3.8), 18, 0, 0),
    "cama": ((7.2, 25.6, 5.8), (13.2, 17, 3.6), 26, 0, 0),
    "entrada": ((4.5, 26.6, 6.6), (10.5, 5, 4.2), 20, 0, 0),
    "banheiro": ((6.5, 1.1, 6.6), (2.6, 8.6, 2.8), 17, .3, 0),
    "planta": ((-18, -14, 35), (7.8, 13.2, 3), 34, 0, 1),
}
for name, (pos, aim, lens, expo, cut) in SHOTS.items():
    if ONLY and name not in ONLY:
        continue
    cam.location = pos
    cam.rotation_euler = (Vector(aim) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    scene.view_settings.exposure = expo
    for o in bpy.data.objects:  # vista de cima: some o forro, o corredor e as duas paredes da frente
        n = o.name.split(".")[0]
        front = n in ("parede", "faixa", "azulejo") and (o.location.x < .35 or o.location.y < .35)
        if n in ("forro", "moldura", "luz") or n.startswith("corredor") or front or n in ("gramado", "room_sign", "wall_tv", "whiteboard", "Arvore", "Icosphere"):
            o.visible_camera = not cut
            o.visible_shadow = not cut
    scene.render.filepath = os.path.join(OUT, name + ".jpg")
    bpy.ops.render.render(write_still=True)
    print("Imagem:", name)
