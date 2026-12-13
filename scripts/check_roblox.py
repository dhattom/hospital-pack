"""Reabre os FBX e compara nomes, medidas e triangulos com meshes.json: blender -b --factory-startup -P scripts/check_roblox.py"""
import json
import os

import bpy

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "export", "roblox")
d = json.load(open(os.path.join(D, "meshes.json"), encoding="utf-8"))
want = {p["nome"]: p for v in d["pecas"].values() for p in v}
bad, n = [], 0
for lot, ls in d["lotes"].items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.join(D, lot + ".fbx"))
    got = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
    if set(got) != set(ls):
        bad.append((lot, set(got) ^ set(ls)))
    for k, o in got.items():
        w, n = want[k], n + 1
        s = sorted(v / .01 for v in o.dimensions)             # o arquivo vai em centesimos: 1 stud = 0.01
        if max(abs(a - b) for a, b in zip(s, sorted(w["tamanho"]))) > .01 or len(o.data.polygons) != w["tris"] or not o.data.uv_layers:
            bad.append((k, [round(v, 3) for v in s], w))
print("CONF malhas", n, "problemas", len(bad), bad[:4])
