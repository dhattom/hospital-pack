"""Base do pacote do hospital: atlas de cores, materiais e formas. 1 unidade = 1 stud."""
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector, noise

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX = os.path.join(BASE, "textures")

# nome: (RGB, rugosidade, metal, veios de madeira)
SW = {
    "white": ((236, 235, 230), .38, 0, 0), "offwhite": ((222, 218, 208), .5, 0, 0),
    "grey_l": ((186, 190, 191), .45, 0, 0), "grey": ((128, 134, 137), .5, 0, 0),
    "dark": ((46, 50, 54), .55, 0, 0), "black": ((18, 20, 22), .35, 0, 0),
    "teal": ((22, 98, 108), .5, 0, 0), "teal_l": ((118, 172, 170), .6, 0, 0),
    "steel": ((190, 193, 195), .28, 1, 0), "chrome": ((225, 227, 229), .1, 1, 0),
    "wood": ((196, 156, 112), .5, 0, 1), "wood_d": ((146, 106, 70), .5, 0, 1),
    "linen": ((240, 240, 236), .9, 0, 0), "blanket": ((70, 134, 140), .95, 0, 0),
    "vinyl": ((60, 108, 116), .45, 0, 0), "curtain": ((158, 190, 186), .95, 0, 0),
    "ceramic": ((244, 244, 241), .12, 0, 0), "red": ((190, 52, 44), .45, 0, 0),
    "green": ((58, 146, 88), .45, 0, 0), "yellow": ((224, 178, 62), .45, 0, 0),
    "rubber": ((34, 35, 37), .85, 0, 0), "blue": ((44, 92, 160), .45, 0, 0),
    "leaf": ((66, 110, 62), .6, 0, 0), "mirror": ((235, 238, 240), .03, 1, 0),
    "leaf_d": ((44, 78, 42), .75, 0, 0), "leaf_l": ((98, 134, 70), .65, 0, 0), "bark": ((98, 80, 62), .9, 0, 0),
}
NAMES = list(SW)
G, CELL = 8, 256


def save_png(name, arr, data=False):
    h, w = arr.shape[:2]
    img = bpy.data.images.new(name, w, h, alpha=False)
    img.colorspace_settings.name = "Non-Color" if data else "sRGB"
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = arr if arr.ndim == 3 else arr[..., None]
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = os.path.join(TEX, name + ".png")
    img.file_format = "PNG"
    img.save()
    return img


def make_atlas():
    rng = np.random.default_rng(4)
    n = G * CELL
    col, rou, met = np.zeros((n, n, 3), np.float32), np.ones((n, n), np.float32), np.zeros((n, n), np.float32)
    yy, xx = np.mgrid[0:CELL, 0:CELL] / CELL
    for i, name in enumerate(NAMES):
        rgb, r, m, grain = SW[name]
        c = np.ones((CELL, CELL, 3), np.float32) * np.array(rgb) / 255
        f = np.ones((CELL, CELL), np.float32)
        if grain:  # veios ao longo de u
            warp = yy + .03 * np.sin(xx * 5 + 1) + .012 * np.sin(xx * 13)
            lines = sum(a * np.sin(warp * k * 6.283 + p) for a, k, p in ((.35, 7, 0), (.3, 17, 2), (.2, 41, 1), (.15, 83, 4)))
            f += .085 * lines + .02 * np.repeat(rng.standard_normal((CELL, CELL // 32)), 32, 1)
        elif name in ("linen", "blanket", "curtain"):
            f += .02 * rng.standard_normal((CELL, CELL))
        y, x = (i // G) * CELL, (i % G) * CELL
        col[y:y + CELL, x:x + CELL] = np.clip(c * f[..., None], 0, 1)
        rou[y:y + CELL, x:x + CELL] = r
        met[y:y + CELL, x:x + CELL] = m
    return save_png("atlas_color", col), save_png("atlas_roughness", rou, True), save_png("atlas_metalness", met, True)


def material(name, color=None, rough=.5, metal=0, emit=0, image=None, trans=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    if color:
        b.inputs["Base Color"].default_value = (*[(c / 255) ** 2.2 for c in color], 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Transmission Weight"].default_value = trans
    if image:
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = image
        m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
        m.node_tree.links.new(t.outputs[0], b.inputs["Emission Color"])
    elif color:
        b.inputs["Emission Color"].default_value = b.inputs["Base Color"].default_value
    b.inputs["Emission Strength"].default_value = emit
    return m


def atlas_material():
    color, rough, metal = make_atlas()
    m = material("HospitalAtlas", image=color)
    nt = m.node_tree
    for img, sock in ((rough, "Roughness"), (metal, "Metallic")):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = img
        nt.links.new(t.outputs[0], nt.nodes["Principled BSDF"].inputs[sock])
    return m


class Piece:
    """Uma malha feita de varias formas. Materiais: 0 atlas, 1 telas/placas, 2 luz, 3 vidro."""

    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")

    def add(self, bm, sw, m, mat=0):
        """Junta uma forma temporaria: projeta a UV na celula da cor e aplica a matriz."""
        uv = bm.loops.layers.uv.get("UVMap") or bm.loops.layers.uv.new("UVMap")
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        lo = Vector([min(v.co[i] for v in bm.verts) for i in range(3)])
        dim = Vector([max(v.co[i] for v in bm.verts) for i in range(3)]) - lo
        order = sorted(range(3), key=lambda i: -dim[i])
        i = NAMES.index(sw)
        cx, cy, k = i % G, i // G, max(dim[order[0]], 1e-4)
        for f in bm.faces:
            f.normal_update()
            a = max(range(3), key=lambda j: abs(f.normal[j]))
            ua, va = [j for j in order if j != a]
            for l in f.loops:
                u, v = (l.vert.co[ua] - lo[ua]) / k, (l.vert.co[va] - lo[va]) / k
                l[uv].uv = ((cx + .04 + .92 * u) / G, (cy + .04 + .92 * v) / G)
            f.material_index = mat
            f.smooth = True
        self.merge(bm, m)

    def merge(self, bm, m):
        bm.transform(m)
        me = bpy.data.meshes.new("tmp")
        bm.to_mesh(me)
        bm.free()
        self.bm.from_mesh(me)
        bpy.data.meshes.remove(me)

    def box(self, c, s, sw, b=.04, rot=(0, 0, 0), seg=2, mat=0):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        bm.transform(Matrix.Diagonal((*s, 1)))
        b = min(b, min(s) * .49)
        if b > 0:
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=seg, profile=.5, affect="EDGES")
        self.add(bm, sw, Matrix.Translation(c) @ Euler([math.radians(r) for r in rot]).to_matrix().to_4x4(), mat)

    def cyl(self, c, r, h, sw, axis="z", r2=None, n=20, b=.02, mat=0, rot=None):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h)
        if b > 0:
            rim = [e for e in bm.edges if any(len(f.verts) > 4 for f in e.link_faces)]
            bmesh.ops.bevel(bm, geom=rim, offset=min(b, h * .4, r * .4), segments=2, profile=.5, affect="EDGES")
        e = rot or {"z": (0, 0, 0), "x": (0, 90, 0), "y": (90, 0, 0)}[axis]
        self.add(bm, sw, Matrix.Translation(c) @ Euler([math.radians(a) for a in e]).to_matrix().to_4x4(), mat)

    def tube(self, pts, r, sw, n=8, bend=.25, closed=False):
        """Tubo ao longo de pontos, com cantos arredondados."""
        pts = [Vector(p) for p in pts]
        path, m = [], len(pts)
        for i, p in enumerate(pts):
            if not closed and i in (0, m - 1):
                path.append(p)
                continue
            a, c = pts[i - 1], pts[(i + 1) % m]
            d = min(bend, (a - p).length * .48, (c - p).length * .48)
            s, e = p + (a - p).normalized() * d, p + (c - p).normalized() * d
            path += [s.lerp(p, t).lerp(p.lerp(e, t), t) for t in (0, .25, .5, .75, 1)]
        bm, rings, k = bmesh.new(), [], len(path)
        side = None
        for i, p in enumerate(path):
            a = path[i - 1] if i or closed else p
            c = path[(i + 1) % k] if i < k - 1 or closed else p
            t = (c - a).normalized()
            if side is None:
                side = t.orthogonal().normalized()
            side = (side - t * side.dot(t)).normalized()
            up = t.cross(side)
            rings.append([bm.verts.new(p + (side * math.cos(q) + up * math.sin(q)) * r) for q in [j * 2 * math.pi / n for j in range(n)]])
        for i in range(k if closed else k - 1):
            A, B = rings[i], rings[(i + 1) % k]
            for j in range(n):
                bm.faces.new((A[j], A[(j + 1) % n], B[(j + 1) % n], B[j]))
        if not closed:
            bm.faces.new(rings[0][::-1])
            bm.faces.new(rings[-1])
        self.add(bm, sw, Matrix())

    def lathe(self, c, prof, sw, n=24, sx=1, sy=1):
        """Perfil (raio, z) girado em torno de z; sx e sy deixam oval."""
        bm = bmesh.new()
        rings = [[bm.verts.new((r * sx * math.cos(j * 2 * math.pi / n), r * sy * math.sin(j * 2 * math.pi / n), z)) for j in range(n)] for r, z in prof]
        for A, B in zip(rings, rings[1:]):
            for j in range(n):
                bm.faces.new((A[j], A[(j + 1) % n], B[(j + 1) % n], B[j]))
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
        self.add(bm, sw, Matrix.Translation(c))

    def cloth(self, c, s, sw, nx=14, ny=14, amp=.05, drop=.5, seed=0, rot=(0, 0, 0)):
        """Pano sobre uma superficie: topo levemente amassado, beiradas caidas."""
        bm = bmesh.new()
        w, l = s
        vs = [[None] * (ny + 1) for _ in range(nx + 1)]
        flat = .84
        for i in range(nx + 1):
            for j in range(ny + 1):
                u, v = i / nx * 2 - 1, j / ny
                x = max(-1, min(1, u / flat)) * w / 2
                over = max(0, (abs(u) - flat) / (1 - flat))
                z = -drop * over ** 1.1
                p = Vector((x * 1.3 + seed, v * l * 1.1, seed))
                z += amp * noise.noise(p) * (1 - .4 * over) + amp * .5 * noise.noise(p * 2.7)
                x += (.05 * over + .04 * over * math.sin(v * 26 + seed)) * (1 if u > 0 else -1)
                vs[i][j] = bm.verts.new((x, v * l - l / 2, z))
        for i in range(nx):
            for j in range(ny):
                bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
        ext = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
        bmesh.ops.translate(bm, vec=(0, 0, -.06), verts=[g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)])
        self.add(bm, sw, Matrix.Translation(c) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4())

    def decal(self, c, w, h, px, rot=(90, 0, 0)):
        """Retangulo com um recorte (x, y, largura, altura em px) da folha de telas. Padrao: de frente para -y."""
        bm = bmesh.new()
        uv = bm.loops.layers.uv.new("UVMap")
        x, y, pw, ph = px
        vs = [bm.verts.new((sx * w / 2, sy * h / 2, 0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        f = bm.faces.new(vs)
        for l, (u, v) in zip(f.loops, ((x, y + ph), (x + pw, y + ph), (x + pw, y), (x, y))):
            l[uv].uv = (u / 2048, 1 - v / 2048)
        f.material_index = 1
        self.merge(bm, Matrix.Translation(c) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4())

    def done(self, mats, col=None):
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in mats:
            me.materials.append(m)
        me.set_sharp_from_angle(angle=math.radians(40))
        o = bpy.data.objects.new(self.name, me)
        (col or bpy.context.scene.collection).objects.link(o)
        w = o.modifiers.new("normais", "WEIGHTED_NORMAL")
        w.keep_sharp = True
        return o
