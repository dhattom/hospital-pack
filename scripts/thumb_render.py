"""Thumb em 3D: renderiza o prédio (exterior.blend) com contornos Freestyle.
Uso (na raiz do projeto):
  blender -b --factory-startup -P scripts/thumb_render.py
Saida: promo/thumb_3d_raw.png (sem texto; o texto e as sombras entram depois).
O enquadramento é automático (AUTO_FRAME); mude CAM_DIR ou FRAME_MARGIN se quiser outro ângulo.
Renderiza em CPU por padrao; para GPU, trocar DEVICE para "GPU" (precisa de preferencias de dispositivo).
"""
import bpy
import math
import pathlib
from mathutils import Vector

BASE = pathlib.Path(__file__).resolve().parent.parent
SRC = BASE / "exterior.blend"
OUT = BASE / "promo" / "thumb_3d_raw.png"

RES_X, RES_Y = 3840, 2160          # 4K
SAMPLES = 96
DEVICE = "CPU"
AUTO_FRAME = True                 # enquadra sozinho; False usa CAM_POS e CAM_AIM
CAM_DIR = (-0.55, -0.85, 0.6)     # de onde a câmera olha (3/4 aéreo, como a thumb)
FRAME_MARGIN = 1.15               # folga em volta do prédio
MAX_PART = 300.0                  # peças maiores que isso (chão, céu) não contam no enquadramento
CAM_POS = (-170.0, -300.0, 190.0)
CAM_AIM = (0.0, 0.0, 12.0)
LENS = 35.0
LINE_PX = 2.4                     # espessura do contorno em 4K

bpy.ops.wm.open_mainfile(filepath=str(SRC))
scene = bpy.context.scene

# câmera: enquadra o prédio automaticamente (ignora objetos enormes, como o chão)
def building_bounds():
    mn, mx = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in scene.objects:
        if o.type != "MESH" or o.hide_render or max(o.dimensions) > MAX_PART:
            continue
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mn = Vector(min(a, b) for a, b in zip(mn, w))
            mx = Vector(max(a, b) for a, b in zip(mx, w))
    return mn, mx

if AUTO_FRAME:
    mn, mx = building_bounds()
    center = (mn + mx) / 2
    size = max(mx - mn)
    direction = Vector(CAM_DIR).normalized()
    hfov = 2 * math.atan(18.0 / LENS)           # sensor de 36 mm
    dist = (size / 2) / math.tan(hfov / 2) * FRAME_MARGIN
    cam_pos = center + direction * dist
    cam_aim = center + Vector((0, 0, size * 0.04))
else:
    cam_pos, cam_aim = Vector(CAM_POS), Vector(CAM_AIM)

cam = bpy.data.objects.get("thumb_cam")
if cam is None:
    cam = bpy.data.objects.new("thumb_cam", bpy.data.cameras.new("thumb_cam"))
    scene.collection.objects.link(cam)
cam.data.clip_start, cam.data.clip_end = 0.1, 5000
cam.data.lens = LENS
cam.location = cam_pos
cam.rotation_euler = (cam_aim - cam_pos).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam
print("Camera:", tuple(round(v, 1) for v in cam_pos), "mira", tuple(round(v, 1) for v in cam_aim))

# Cycles, amostragem e cor
scene.render.engine = "CYCLES"
scene.cycles.device = DEVICE
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 8
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"

# resolucao e saida
r = scene.render
r.resolution_x, r.resolution_y, r.resolution_percentage = RES_X, RES_Y, 100
r.image_settings.file_format = "PNG"
for k in r.bl_rna.properties.keys():      # sem metadados de caminho local
    if k.startswith("use_stamp"):
        setattr(r, k, False)

# contornos Freestyle (traços pretos nas bordas e vincos)
r.use_freestyle = True
fs = bpy.context.view_layer.freestyle_settings
if fs.linesets:
    ls = fs.linesets[0]
else:
    ls = fs.linesets.new("Contorno")
ls.select_silhouette = True
ls.select_border = True
ls.select_crease = True
ls.select_external_contour = True
style = ls.linestyle
style.color = (0.04, 0.05, 0.06)
style.thickness = LINE_PX
style.alpha = 1.0

r.filepath = str(OUT)
bpy.ops.render.render(write_still=True)
print("Imagem:", OUT)
