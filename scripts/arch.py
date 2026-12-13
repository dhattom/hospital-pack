"""Arquitetura: paredes, vaos, janelas, luzes e camera. Tudo fica anotado em REC para remontar no Studio."""
import json
import math
import os

import bpy
from mathutils import Vector

import kit
from kit import material

H = 12
Z = 0    # altura somada a tudo que e colocado (a area externa usa isto no telhado)
scene = bpy.context.scene
REC = {"blocos": [], "pecas": [], "luzes": []}
_mesh, _cache = {}, {}

decals = bpy.data.images.load(os.path.join(kit.TEX, "decals.png"))
ATLAS = kit.atlas_material()
MATS = [ATLAS, material("Telas", rough=.25, emit=.55, image=decals),
        material("Luz", (255, 250, 240), emit=7), material("Vidro", (225, 240, 240), .02, trans=1)]


def lin(c):
    return (*[(v / 255) ** 2.2 for v in c], 1)


def grid_mat(name, color, line, w, h, rough, gap=.02, var=.0, wall=False, bump=0, offset=0):
    """Placas com junta, em studs do mundo."""
    m = material(name, color, rough)
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]
    geo, sep, com = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeCombineXYZ")
    L.new(geo.outputs["Position"], sep.inputs[0])
    if wall:
        add = N.new("ShaderNodeMath")
        L.new(sep.outputs["X"], add.inputs[0])
        L.new(sep.outputs["Y"], add.inputs[1])
        L.new(add.outputs[0], com.inputs[0])
        L.new(sep.outputs["Z"], com.inputs[1])
    else:
        L.new(sep.outputs["X"], com.inputs[0])
        L.new(sep.outputs["Y"], com.inputs[1])
    br = N.new("ShaderNodeTexBrick")
    br.offset = offset
    br.inputs["Color1"].default_value = lin(color)
    br.inputs["Color2"].default_value = lin([v * (1 - var) for v in color])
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


M = {
    "paint": material("Parede", (233, 229, 219), .75),
    "accent": material("Faixa", (22, 98, 108), .6),
    "skirt": material("Rodape", (92, 100, 103), .6),
    "frame": material("Esquadria", (70, 76, 80), .4, .6),
    "stone": material("Pedra", (214, 212, 205), .3),
    "concrete": material("Concreto", (168, 168, 163), .85),
    "steel": material("Aco", (190, 193, 195), .3, 1),
    "wood": grid_mat("Madeira", (196, 156, 112), (140, 104, 70), 3, 4, .5, .015, .08, True, .2),
    "glass": MATS[3], "light": MATS[2],
    "vinyl": grid_mat("Piso", (190, 193, 192), (166, 170, 170), 4, 4, .3, .012, .05),
    "lobby": grid_mat("PisoSaguao", (206, 198, 184), (176, 169, 156), 4, 4, .2, .02, .06),
    "plank": grid_mat("PisoMadeira", (176, 134, 94), (120, 88, 60), 6, .8, .45, .012, .16, offset=.37),
    "tile_f": grid_mat("PisoBanheiro", (150, 160, 162), (120, 128, 130), 1, 1, .4, .03, .06, bump=.2),
    "tile_w": grid_mat("Azulejo", (236, 238, 235), (198, 202, 200), 2, 1, .18, .02, .02, True, .25),
    "ceil": grid_mat("Forro", (238, 238, 234), (205, 206, 203), 4, 2, .9, .05, .02, bump=.3),
    "brick": grid_mat("Tijolo", (196, 172, 142), (170, 160, 146), 1.2, .4, .9, .03, .14, True, .5, .5),
}


def slab(name, lo, hi, m, collide=True):
    """Bloco reto entre dois cantos. m: chave de M."""
    if Z:
        lo, hi = (*lo[:2], lo[2] + Z), (*hi[:2], hi[2] + Z)
    if m not in _mesh:
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.object
        _mesh[m] = o.data
        o.data.materials.append(M[m])
        bpy.data.objects.remove(o)
    o = bpy.data.objects.new(name, _mesh[m])
    o.location = [(a + b) / 2 for a, b in zip(lo, hi)]
    o.scale = [b - a for a, b in zip(lo, hi)]
    scene.collection.objects.link(o)
    if m == "glass":
        o.visible_shadow = False
    REC["blocos"].append([name, [round(v, 3) for v in lo], [round(v, 3) for v in hi], m, collide])
    return o


def put(build, loc, rot=0, tilt=0):
    """Coloca uma peca; pecas iguais dividem a mesma malha. build: funcao ou (funcao, argumentos...)."""
    f, a = (build, ()) if callable(build) else (build[0], build[1:])
    key = (f.__name__, a)
    if key not in _cache:
        _cache[key] = f(*a).done(MATS)
        o = _cache[key]
    else:
        o = _cache[key].copy()
        scene.collection.objects.link(o)
    if Z:
        loc = (*loc[:2], loc[2] + Z)
    o.location = loc
    o.rotation_euler = (math.radians(tilt), 0, math.radians(rot))
    REC["pecas"].append([o.data.name, [round(v, 3) for v in loc], rot, tilt])
    return o


def wall(ax, pos, a, b, openings=(), th=.5, inner=0, sides=(-1, 1), m="paint", tile=(), top=None):
    """Parede ao longo de x (ax=0) ou y (ax=1), centrada em pos.
    openings: (inicio, fim, z0, z1). inner: 0 interna; +1/-1 externa, com o lado de dentro nesse sentido.
    sides: lados com rodape e faixa. tile: lados com azulejo."""
    top = top or H
    segs, cur = [], a
    for o0, o1, z0, z1 in sorted(openings):
        segs.append((cur, o0, 0, top))
        if z0 > 0:
            segs.append((o0, o1, 0, z0))
        if z1 < top:
            segs.append((o0, o1, z1, top))
        cur = o1
    segs.append((cur, b, 0, top))

    def emit(name, s0, s1, z0, z1, t0, t1, mat):
        lo, hi = ((s0, t0, z0), (s1, t1, z1)) if ax == 0 else ((t0, s0, z0), (t1, s1, z1))
        slab(name, lo, hi, mat, name == "parede")
    for s0, s1, z0, z1 in segs:
        if s1 - s0 < .01:
            continue
        if inner:
            half = th / 2
            t = sorted((pos, pos + inner * half))
            emit("parede", s0, s1, z0, z1, *t, m)
            t = sorted((pos, pos - inner * half))
            emit("parede", s0, s1, z0, z1, *t, "brick")
        else:
            emit("parede", s0, s1, z0, z1, pos - th / 2, pos + th / 2, m)
        for s in ((inner,) if inner else sides):
            f = pos + s * th / 2
            if s in tile:
                emit("azulejo", s0, s1, z0, z1, *sorted((f, f + s * .08)), "tile_w")
                continue
            for q0, q1, e, mm in ((0, .5, .05, "skirt"), (3.3, 3.8, .025, "accent")):
                if z0 <= q0 and z1 >= q1:
                    emit("faixa", s0, s1, q0, q1, *sorted((f, f + s * e)), mm)


def frame(ax, pos, a, b, z1, th=.5, z0=0):
    """Batente de um vao."""
    d = th / 2 + .06
    parts = [(a, a + .12, z0, z1), (b - .12, b, z0, z1), (a + .12, b - .12, z1 - .12, z1)]
    for s0, s1, q0, q1 in parts:
        lo, hi = ((s0, pos - d, q0), (s1, pos + d, q1)) if ax == 0 else ((pos - d, s0, q0), (pos + d, s1, q1))
        slab("batente", lo, hi, "frame")


def window(ax, pos, a, b, z0, z1, n=3, sill=0, th=.3):
    """Caixilho com vidro. sill: lado do peitoril interno (+1/-1)."""
    def e(name, s0, s1, q0, q1, t, mat, off=0):
        lo, hi = ((s0, pos + off - t, q0), (s1, pos + off + t, q1))
        if ax:
            lo, hi = (pos + off - t, s0, q0), (pos + off + t, s1, q1)
        slab(name, lo, hi, mat)
    for i in range(n + 1):
        x = a + (b - a - .2) * i / n
        e("montante", x, x + .2, z0, z1, th / 2, "frame")
    for z in (z0, z1 - .2):
        e("travessa", a, b, z, z + .2, th / 2, "frame")
    e("vidro", a + .05, b - .05, z0 + .05, z1 - .05, .03, "glass")
    if sill:
        e("peitoril", a - .2, b + .2, z0 - .15, z0, .35, "stone", sill * .6)


def panel(x, y, energy=420, w=4, d=2, z=None):
    """Luminaria embutida no forro."""
    z = z or H
    slab("moldura", (x - w / 2, y - d / 2, z - .06), (x + w / 2, y + d / 2, z), "paint", False)
    slab("luz", (x - w / 2 + .12, y - d / 2 + .12, z - .08), (x + w / 2 - .12, y + d / 2 - .12, z - .05), "light", False)
    li = bpy.data.lights.new("painel", "AREA")
    li.shape, li.size, li.size_y, li.energy, li.color = "RECTANGLE", w, d, energy, (1, .95, .88)
    o = bpy.data.objects.new("painel", li)
    o.location = (x, y, z + Z - .12)
    o.visible_camera = False
    scene.collection.objects.link(o)
    REC["luzes"].append([x, y, z + Z, w, d])


def sky(direction=(.42, .6, -.62), power=5):
    w = bpy.data.worlds.new("ceu")
    scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (.62, .78, 1, 1)
    bg.inputs[1].default_value = 1.1
    s = bpy.data.objects.new("sol", bpy.data.lights.new("sol", "SUN"))
    s.data.energy, s.data.angle, s.data.color = power, .02, (1, .9, .76)
    s.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(s)


def setup_render(scale, samples=160):
    bpy.ops.preferences.addon_enable(module="cycles")
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "OPTIX"
    r, c = scene.render, scene.cycles
    r.engine = "CYCLES"
    c.device, c.samples, c.use_denoising, c.denoiser, c.sample_clamp_indirect = "GPU", samples, True, "OPENIMAGEDENOISE", 6
    c.max_bounces = 8
    r.use_persistent_data = True
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, scale
    r.image_settings.file_format = "JPEG"
    r.image_settings.quality = 93
    for k in r.bl_rna.properties.keys():     # sem caminho local nem data nos metadados da imagem
        if k.startswith("use_stamp"):
            setattr(r, k, False)


def shoot(path, pos, aim, lens=20, expo=0, hide=None):
    """Renderiza; hide(objeto) diz o que some na imagem (vistas de cima)."""
    cam = scene.camera
    if not cam:
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        scene.collection.objects.link(cam)
        scene.camera = cam
        cam.data.clip_start, cam.data.clip_end = .1, 2000
    cam.location = pos
    cam.rotation_euler = (Vector(aim) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    scene.view_settings.exposure = expo
    for o in scene.objects:
        if o.type == "MESH":
            o.hide_render = bool(hide and hide(o))
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("Imagem:", os.path.basename(path))


def save_layout(path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(REC, f, ensure_ascii=False, separators=(",", ":"))


def report():
    """Medidas e triangulos por peca, quantas vezes aparece e o total da cena."""
    count, total = {}, 0
    for n, *_ in REC["pecas"]:
        count[n] = count.get(n, 0) + 1
    for n, q in sorted(count.items()):
        me = bpy.data.meshes[n]
        me.calc_loop_triangles()
        size = [round(max(v.co[i] for v in me.vertices) - min(v.co[i] for v in me.vertices), 2) for i in (0, 2, 1)]
        t = len(me.loop_triangles)
        total += t * q
        print("PECA", n, "LxAxF", size, "tris", t, "x", q)
    print("TOTAL pecas", len(REC["pecas"]), "malhas", len(count), "blocos", len(REC["blocos"]), "tris", total)
