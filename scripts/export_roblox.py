"""Malhas para o Roblox: blender -b --factory-startup -P scripts/export_roblox.py
Le os tres layouts e os .blend, junta malhas iguais, separa por material (atlas, telas, luz, vidro) e grava
export/roblox/<lote>.fbx, com varias malhas cada um e sem textura embutida, e export/roblox/meshes.json
(centro de cada parte em relacao a origem da peca, para remontar no Studio)."""
import hashlib
import json
import os
import re

import bpy
from mathutils import Vector

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "export", "roblox")
os.makedirs(OUT, exist_ok=True)
PART = ("atlas", "screen", "light", "glass")
MAX = 19500                                    # o Roblox aceita ate 20 mil triangulos por malha
PILOT = {"hospital_bed_base", "hospital_bed_deck", "hospital_bed_back", "headwall_panel", "vitals_monitor", "door_3.86", "door_glass_leaf"}

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
seen, names, pieces = {}, {}, {}
for floor, blend in (("ground", "ground_floor"), ("second", "second_floor"), ("exterior", "exterior")):
    with open(os.path.join(BASE, "export", floor + "_layout.json"), encoding="utf-8") as f:
        used = sorted({p[0] for p in json.load(f)["pecas"]})
    with bpy.data.libraries.load(os.path.join(BASE, blend + ".blend")) as (src, dst):
        dst.objects = src.objects
    by_mesh = {}
    for o in dst.objects:
        if o.type == "MESH" and o.modifiers:
            by_mesh.setdefault(o.data.name, o)
    for i, me in enumerate({o.data for o in by_mesh.values()}):
        me.name = "lido_%s_%d" % (floor, i)     # libera os nomes: senao o Blender renomeia as malhas do proximo arquivo
    names[floor] = {}
    for n in used:
        o = by_mesh[n]
        me = o.data
        h = hashlib.md5(repr([tuple(round(c, 3) for c in v.co) for v in me.vertices] + [p.material_index for p in me.polygons]
                             + [tuple(round(c, 4) for c in d.uv) for d in me.uv_layers[0].data]).encode()).hexdigest()
        if h not in seen:
            stem = re.sub(r"\.\d{3}$", "", n).replace(".", "_")
            name, k = stem, 2
            while name in pieces:
                name, k = "%s_v%d" % (stem, k), k + 1
            seen[h], pieces[name] = name, o
        names[floor][n] = seen[h]

index, objs, warn = {}, {}, []
for name, o in sorted(pieces.items()):
    if not o.users_scene:
        scene.collection.objects.link(o)
    o.hide_set(False)
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    full = bpy.data.meshes.new_from_object(ev)
    full.calc_loop_triangles()
    parts = []
    for m in sorted({p.material_index for p in full.polygons}):
        tris = [t for t in full.loop_triangles if full.polygons[t.polygon_index].material_index == m]
        for b in range(0, max(1, -(-len(tris) // MAX))):
            chunk = tris[b * MAX:(b + 1) * MAX]
            vid = sorted({v for t in chunk for v in t.vertices})
            at = {v: i for i, v in enumerate(vid)}
            co = [full.vertices[v].co.copy() for v in vid]
            lo, hi = Vector([min(c[i] for c in co) for i in range(3)]), Vector([max(c[i] for c in co) for i in range(3)])
            me = bpy.data.meshes.new(name + "__" + PART[m] + ("" if len(tris) <= MAX else str(b + 1)))
            me.from_pydata([c - (lo + hi) / 2 for c in co], [], [[at[v] for v in t.vertices] for t in chunk])
            uv = me.uv_layers.new(name="UVMap")
            src = full.uv_layers[0].data
            loops = [l for t in chunk for l in t.loops]
            for i, l in enumerate(loops):
                uv.data[i].uv = src[l].uv
            me.normals_split_custom_set([full.corner_normals[l].vector for l in loops])
            q = bpy.data.objects.new(me.name, me)
            objs[me.name] = q
            parts.append({"nome": me.name, "parte": PART[m], "centro": [round(v, 4) for v in (lo + hi) / 2], "tamanho": [round(v, 4) for v in hi - lo], "tris": len(chunk)})
            if min(hi - lo) < .001:
                warn.append(me.name + " (plana)")
    index[name] = parts


def strip(path):
    """Tira do FBX o caminho local, que tem o nome do usuario."""
    data = open(path, "rb").read()
    for root in {BASE, os.path.expanduser("~")}:
        for old in {root, root.replace(os.sep, "/")}:
            data = data.replace(old.encode(), b"_" * len(old.encode()))
    open(path, "wb").write(data)


def lot(piece):
    if piece in PILOT_KEYS:
        return "lote1_teste"
    stems = [k for f in names for k, v in names[f].items() if v == piece]
    return "signs" if "sign" in piece else "exterior" if not any(k in names["ground"] or k in names["second"] for k in stems) else "furniture"


PILOT_KEYS = {p.replace(".", "_") for p in PILOT}
lots = {}
for name, parts in index.items():
    lots.setdefault(lot(name), []).extend(p["nome"] for p in parts)
for name, ls in sorted(lots.items()):
    for o in list(scene.objects):
        scene.collection.objects.unlink(o)
    for i, n in enumerate(ls):
        objs[n].location = (i % 10 * 30, i // 10 * 30, 0)     # separadas, so para o arquivo ficar legivel
        scene.collection.objects.link(objs[n])
        objs[n].select_set(True)
    path = os.path.join(OUT, name + ".fbx")
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, global_scale=.01, object_types={"MESH"}, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
    strip(path)
    print("LOTE", name, "malhas", len(ls), "tris", sum(len(objs[n].data.polygons) for n in ls), "MB", round(os.path.getsize(path) / 1e6, 2))
with open(os.path.join(OUT, "meshes.json"), "w", encoding="utf-8") as f:
    json.dump({"pecas": index, "nomes": names, "lotes": lots}, f, separators=(",", ":"))
print("TOTAL pecas", len(index), "malhas", len(objs), "maior", sorted(((p["tris"], p["nome"]) for v in index.values() for p in v), reverse=True)[:12])
print("AVISO", warn)
