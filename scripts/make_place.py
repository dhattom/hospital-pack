"""Lugar de teste do hospital: python scripts/make_place.py
Le os layouts e o meshes.json e grava export/roblox/HospitalTest.rbxlx com os dados e o montador (scripts/roblox/Build.luau).
Abrir no Studio e rodar: require(game.ServerStorage.Build)()"""
import json
import math
import os
from xml.sax.saxutils import escape

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(BASE, "export", "roblox")


def load(*p):
    with open(os.path.join(BASE, "export", *p), encoding="utf-8") as f:
        return json.load(f)


M = load("roblox", "meshes.json")
FLOORS = (("ground", "GroundFloor", 0), ("second", "SecondFloor", 14), ("exterior", "Exterior", 0))
NONE = ("sign_", "room_sign", "wall_art", "wall_screen", "wall_tv", "whiteboard", "xray_lightbox", "xray_tube", "grab_bar", "elevator_call", "fire_ext",
        "bay_curtain", "bed_curtain", "exterior_wall_lamp", "surgical_light", "ground_amb", "helipad_marks", "helipad_light", "shower_set", "shrub", "microwave")
SOLID_SIGN = ("sign_way_emergency", "sign_way_parking", "sign_accessible")
PRECISE = ("ct_scanner", "restroom_stall", "elevator_car")
POST = {"tree": (1.6, 9), "street_lamp": (1.6, 17.5), "potted_plant": (1.8, 2.2), "windsock": (.8, 12)}
LAMP = {"street_lamp": 45, "exterior_wall_lamp": 14}


def kind(n):
    if n in SOLID_SIGN:
        return "box"
    if n == "restroom_stall_door":
        return "box"
    if n.startswith(PRECISE):
        return "precise"
    if n.startswith(NONE):
        return "none"
    if n.startswith(tuple(POST)):
        return "post"
    return "hull" if n == "ambulance" else "box"


def swap(v):        # tamanho do Blender para o Roblox
    return [round(v[0], 3), round(v[2], 3), round(v[1], 3)]


def pos(v, z=0):    # ponto do Blender para o Roblox
    return [round(-v[0], 3), round(v[2] + z, 3), round(v[1], 3)]


pieces = {}
for n, ps in M["pecas"].items():
    q = {"col": kind(n), "parts": [[p["nome"], p["parte"], pos(p["centro"]), [max(.001, s) for s in swap(p["tamanho"])]] for p in ps]}
    if q["col"] == "none":
        q["flat"] = True
    for k, v in POST.items():
        if q["col"] == "post" and n.startswith(k):
            q["post"] = v
    for k, v in LAMP.items():
        if n.startswith(k):
            q["lamp"] = v
    pieces[n] = q

EN = {  # nome do bloco: (pasta, nome em ingles)
    "parede": ("Walls", "Wall"), "parede_alta": ("Walls", "UpperWall"), "canto": ("Walls", "Corner"), "pilastra": ("Walls", "Pilaster"), "acabamento": ("Walls", "Finish"),
    "poco": ("Walls", "ElevatorShaft"), "platibanda": ("Walls", "Parapet"), "pilarete": ("Walls", "Post"), "azulejo": ("Walls", "WallTile"), "faixa_entrepiso": ("Walls", "FloorBand"),
    "soco": ("Walls", "Plinth"), "filete": ("Walls", "Fillet"), "rufo": ("Walls", "Coping"), "coluna": ("Walls", "Column"), "coluna_base": ("Walls", "ColumnBase"),
    "faixa": ("Trim", "Trim"), "batente": ("Trim", "DoorFrame"), "trilho_porta": ("Trim", "DoorTrack"), "trilho_uti": ("Trim", "DoorTrack"), "soleira": ("Trim", "Threshold"),
    "borda": ("Trim", "Edge"), "painel": ("Trim", "WoodPanel"), "balcao": ("Trim", "Counter"), "capacho": ("Trim", "Mat"),
    "montante": ("Windows", "Mullion"), "travessa": ("Windows", "Rail"), "vidro": ("Windows", "Glass"), "peitoril": ("Windows", "Sill"), "peitoril_ext": ("Windows", "OuterSill"),
    "verga_ext": ("Windows", "Lintel"), "persiana": ("Windows", "Blind"), "persiana_barra": ("Windows", "BlindBar"),
    "piso": ("Floors", "Floor"), "piso_banheiro": ("Floors", "BathroomFloor"), "degrau": ("Stairs", "Step"), "piso_degrau": ("Stairs", "Tread"), "laje": ("Floors", "Slab"),
    "laje_casa": ("Roof", "PenthouseSlab"), "cobertura": ("Roof", "RoofFloor"), "heliponto": ("Roof", "HelipadDeck"), "rampa": ("Roof", "HelipadRamp"),
    "forro": ("Ceilings", "Ceiling"), "moldura": ("Ceilings", "LightFrame"), "luz": ("Ceilings", "CeilingLight"),
    "marquise": ("Canopies", "Canopy"), "marquise_forro": ("Canopies", "CanopySoffit"), "marquise_testa": ("Canopies", "CanopyFascia"),
    "asfalto": ("Ground", "Asphalt"), "calcada": ("Ground", "Sidewalk"), "grama": ("Ground", "Lawn"), "pintura": ("Ground", "Marking"), "canteiro": ("Ground", "Planter"), "terra": ("Ground", "Soil"),
}


def door(floor, L, k, at, rot):
    """Dados de uma porta: modo, grupo, aberta, dobradica (x local no Roblox), posicao fechada e aberta (x, giro) em relacao a atual."""
    x, y = at[:2]
    if k == "door_glass_leaf":                       # as duas folhas do meio correm sobre as fixas
        if y < .5:
            return None
        s = 1 if (x - 18) % 44 < 6 else -1
        return ["Auto", "%s_entry_%d" % (floor, x // 44), False, 0, [0, 0], [s * 2.9, 0]]
    if k == "door_sliding":
        return ["Prompt", "%s_slide_%d" % (floor, x), True, 0, [-4.43, 0], [0, 0]]
    if k == "restroom_stall_door":
        a = rot + 90
        return ["Prompt", "%s_stall_%d" % (floor, y), a > 45, 0, [0, -a], [0, 0 if a > 45 else 80 - a]]
    if not k.startswith(("door_3", "door_4")):
        return None
    w = 3.86 if "_3_" in k else 4.24

    def to(a, d):
        return math.cos(math.radians(a)) * d, math.sin(math.radians(a)) * d
    hx, hy = (v - d for v, d in zip((x, y), to(rot, w / 2)))
    for i, (n, lo, hi, *_) in enumerate(L["blocos"]):
        if n != "batente" or hi[2] - lo[2] > .13:    # so a travessa de cima do batente
            continue
        for c in (0, 90, 180, 270):
            a = (rot - c + 180) % 360 - 180          # quanto esta aberta
            cx, cy = (v + d for v, d in zip((hx, hy), to(c, w / 2)))
            if abs(a) <= 100 and lo[0] - .1 <= cx <= hi[0] + .1 and lo[1] - .1 <= cy <= hi[1] + .1 and abs(at[2] + 8 - hi[2]) < 1:
                is_open = abs(a) > 45
                o = a if is_open else 86 if c == 0 or w > 4 and c == 180 or x == 115 else -86  # x = 115: depositos, abrem para o hall
                return ["Prompt", "%s_%d" % (floor, i), is_open, w / 2, [0, -a], [0, o - a]]
    if x == .5:                                      # saida das ambulancias: vao sem travessa anotada
        return ["Prompt", floor + "_ambulance", False, w / 2, [0, 0], [0, -86 if rot == 90 else 86]]
    raise SystemExit("porta sem vao: %s %s" % (k, at))


def extra(floor, k, at):
    """Pecas do elevador (andar, posicao fechada e aberta em x) e das camas (numero da cama)."""
    n = {0: 1, 14: 2, 28: 3}.get(round(at[2]) // 14 * 14 + (14 if floor == "SecondFloor" else 0))
    if k == "elevator_door":
        s = 1 if at[0] > 112.75 else -1
        return ["Lift", n, 112.75 + s * 1.17, 112.75 + s * 3.25]
    if k == "elevator_call_button":
        return ["Call", n]
    if k.startswith("hospital_bed_"):
        return ["Bed", "%s_%d_%d" % (floor, at[0] // 16, at[1]), {"base": "Base", "deck": "Deck", "back": "Back"}[k[13:]]]
    return None


def curtain(floor, k, at):
    """Cortina que corre: paineis [aberta (x, y, largura), fechada, giro, inicio e fim na animacao, some quando aberta]. Aberta = como no layout."""
    x, y, z = at
    if k == "bay_curtain_2":                         # lado da frente do box: entra junto com a de 8
        return None
    if floor == "GroundFloor" or k == "bay_curtain_4":
        w, dx = (8.08, 4.6) if k == "bay_curtain_8" else (4.08, 2.95)
        s = 1 if x < 54 else -1
        wx = x - s * dx
        side = [wx + s * 12, y - s * 2.8, 2.48] if w > 8 else [wx + s * 12, y - s * .6, .5]
        ps = [[[x, y, w], [wx + s * 5.9, y, 11.2], 0, 0, .6, False], [side, [wx + s * 12, y - s * 4.65, 8.3], 90, 0 if w > 8 else .5, 1, w < 8]]
    elif y < 28:                                     # quarto: lado da porta e depois o pe da cama
        L = x - 1.85
        ps = [[[x, y, 3.27], [L + 4.6, y, 8.7], 0, 0, .5, False], [[L + 9.45, y - .6, .5], [L + 9.45, y - 7, 13], 90, .4, 1, True]]
    else:                                            # UTI: trilho reto
        ps = [[[x, y, 3.27], [x, y + 7, 16.8], 90, 0, 1, False]]
    for q in ps:
        for j in (0, 1):
            a, b, w = q[j]
            q[j] = pos((a, b, z - 4.9), FLOORS[[f[1] for f in FLOORS].index(floor)][2]) + [w]
    return [floor, ps]


blocks, items, curtains = [], [], []
for f, name, dz in FLOORS:
    L = load(f + "_layout.json")
    for n, lo, hi, m, c in L["blocos"]:
        if f == "exterior" and n in ("parede", "faixa") and lo[2] >= 28 and hi[2] <= 38 and lo[0] >= 108.5 and hi[0] < 109.1 and lo[1] < 52.25 < hi[1]:
            hi = [hi[0], 52.25, hi[2]]               # dentro do poco a cabine do elevador passa por aqui
        g, en = EN[n]
        blocks.append([name, g, en, pos([(a + b) / 2 for a, b in zip(lo, hi)], dz), swap([b - a for a, b in zip(lo, hi)]), m, c])
    for n, at, size, ang, m in L.get("rampas", []):
        blocks.append([name, *EN[n], pos(at, dz), swap(size), m, True, ang])
    for n, at, rot, tilt in L["pecas"]:
        k = M["nomes"][f][n]
        g = "Doors" if "door" in k and "outdoor" not in k and "sign" not in k else "Signs" if "sign" in k else "Furniture" if name != "Exterior" else "Props"
        if k.startswith(("bay_curtain", "bed_curtain")) and "track" not in k:
            c = curtain(name, k, at)
            if c:
                curtains.append(c)
            continue
        items.append([name, g, k, pos(at, dz), rot, tilt, door(name, L, k, at, rot) or extra(name, k, at)][:7])

# lances do 2o andar ao telhado: mesma escada do terreo, com degraus de 1,3 (common.stairs(1.3)); second_floor.py so os desenha como cenario
for k in range(1, 14):
    if k == 7:
        x0, x1, y0, y1, a, b = 115.25, 127, 88, 95, .06, 0
    elif k < 7:
        x0, x1, y0, y1, a, b = 121, 127, 77.5 + k * 1.5, 79 + k * 1.5, .06, 0
    else:
        x0, x1, y0, y1, a, b = 115.25, 121, 98.5 - k * 1.5, 100 - k * 1.5, 0, .06
    for n, lo, hi, m in (("degrau", (x0, y0, k - 1.3), (x1, y1, k - .12), "paint"), ("piso_degrau", (x0, y0 - a, k - .12), (x1, y1 + b, k), "stone")):
        blocks.append(["SecondFloor", *EN[n], pos([(c + d) / 2 for c, d in zip(lo, hi)], 14), swap([d - c for c, d in zip(lo, hi)]), m, True])
for at, rot in (((121.25, 79, 0), 0), ((120.75, 88, 7), 180)):
    items.append(["SecondFloor", "Furniture", "stair_rail", pos(at, 14), rot, 0])


def item(cls, name, props="", kids=""):
    return '<Item class="%s"><Properties><string name="Name">%s</string>%s</Properties>%s</Item>' % (cls, name, props, kids)


def text(name, data):
    s = json.dumps(data, ensure_ascii=True, separators=(",", ":"))
    n = 150000
    return item("Folder", name, kids="".join(item("StringValue", str(i // n + 1), '<string name="Value">%s</string>' % escape(s[i:i + n])) for i in range(0, len(s), n)))


with open(os.path.join(BASE, "scripts", "roblox", "Build.luau"), encoding="utf-8") as f:
    build = f.read()
with open(os.path.join(BASE, "scripts", "roblox", "DoorController.server.luau"), encoding="utf-8") as f:
    doors = f.read()
scripts = {"DoorController": doors}
for n in ("ElevatorController", "CurtainController", "BedController", "LightingSetup"):
    with open(os.path.join(BASE, "scripts", "roblox", n + ".server.luau"), encoding="utf-8") as f:
        scripts[n] = f.read()
with open(os.path.join(BASE, "scripts", "roblox", "ElevatorRider.client.luau"), encoding="utf-8") as f:
    scripts["ElevatorRider"] = f.read()
spawn = item("SpawnLocation", "SpawnLocation", '<bool name="Anchored">true</bool><float name="Transparency">1</float><bool name="CanCollide">false</bool><int name="Duration">0</int>'
             '<Vector3 name="size"><X>6</X><Y>0.2</Y><Z>6</Z></Vector3><CoordinateFrame name="CFrame"><X>-24</X><Y>0.2</Y><Z>-10</Z>'
             "<R00>1</R00><R01>0</R01><R02>0</R02><R10>0</R10><R11>1</R11><R12>0</R12><R20>0</R20><R21>0</R21><R22>1</R22></CoordinateFrame>")
xml = '<roblox version="4">' + item("Workspace", "Workspace", kids=spawn) + item("Lighting", "Lighting", '<token name="Technology">4</token>') + item(
    "ServerStorage", "ServerStorage", kids=item("ModuleScript", "Build", '<ProtectedString name="Source"><![CDATA[%s]]></ProtectedString>' % build)
    + item("Folder", "Controllers", kids="".join(item("Script", n, '<token name="RunContext">' + ("2" if n == "ElevatorRider" else "0") + '</token><bool name="Disabled">true</bool><ProtectedString name="Source"><![CDATA[%s]]></ProtectedString>' % s) for n, s in scripts.items()))
    + item("Folder", "Data", kids=text("pieces", pieces) + text("blocks", blocks) + text("items", items) + text("curtains", curtains))) + "</roblox>"
with open(os.path.join(R, "HospitalTest.rbxlx"), "w", encoding="utf-8", newline="\n") as f:
    f.write(xml)
print("pecas", len(pieces), "blocos", len(blocks), "itens", len(items), "KB", len(xml) // 1024)
