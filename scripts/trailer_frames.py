"""
Extrai os quadros do trailer de uma gravacao do Studio (video_capture), feita em camera lenta 4,8x.
O Studio em segundo plano grava em intervalos irregulares (65 e 135 ms); aqui sai um quadro a cada 200 ms, que vira 24 fps na velocidade normal.
Uso: blender -b --factory-startup -P scripts/trailer_frames.py -- VIDEO.mp4 PTS.json PASTA
Cada tomada comeca logo depois da tela magenta de marcacao e vai para PASTA_0, PASTA_1...
"""
import bisect
import json
import os
import sys
import tempfile

import bpy
import numpy as np

src, times, dest = sys.argv[sys.argv.index("--") + 1:][:3]
pts = [p["pts"] / 90000 for p in json.load(open(times))]
sc = bpy.context.scene
clip = bpy.data.movieclips.load(os.path.abspath(src))
total, fps = clip.frame_duration, clip.fps
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = 64, 36, 100, 30
sc.view_settings.view_transform = "Standard"
strip = sc.sequence_editor_create().strips.new_movie("m", os.path.abspath(src), 1, 1, fit_method="FILL")
tmp = tempfile.mkdtemp()
r.image_settings.file_format, r.filepath = "BMP", tmp + "/f"
sc.frame_start, sc.frame_end = 1, total
bpy.ops.render.render(animation=True)
cuts, before = [], False
for f in range(1, total + 1):
    im = bpy.data.images.load(tmp + "/f%04d.bmp" % f)
    px = np.array(im.pixels[:]).reshape(-1, 4)[:, :3].mean(0)
    bpy.data.images.remove(im)
    mark = px[0] > .8 and px[1] < .3 and px[2] > .8
    if before and not mark:
        cuts.append(f)
    before = mark
sc.sequence_editor.strips.remove(strip)
r.resolution_x, r.resolution_y = 1920, 1080
strip = sc.sequence_editor.strips.new_movie("m", os.path.abspath(src), 1, 1, fit_method="FILL")
strip.transform.filter = "CUBIC_MITCHELL"
r.image_settings.file_format, r.image_settings.quality = "JPEG", 96
for k, cut in enumerate(cuts):
    t0 = (cut - 1) / fps
    first = min(range(len(pts)), key=lambda i: abs(pts[i] - t0))
    end = (cuts[k + 1] - 1) / fps - 1.9 if k + 1 < len(cuts) else pts[-1] - .1

    def sequence(j):
        out, t = [], pts[j]
        while t < end:
            b = min(bisect.bisect_left(pts, t - .04), len(pts) - 1)
            out.append(b)
            t = pts[b] + .2
        return out

    best = min((sequence(first + 1), sequence(first + 2)), key=lambda o: np.std(np.diff([pts[i] for i in o])))
    folder = os.path.abspath("%s_%d" % (dest, k))
    os.makedirs(folder, exist_ok=True)
    for q, i in enumerate(best, 1):
        gap = min((pts[i + 1] if i + 1 < len(pts) else pts[i] + .06) - pts[i], .066)
        sc.frame_set(min(total, int((pts[i] + gap * .6) * fps) + 1))
        r.filepath = "%s/%04d.jpg" % (folder, q)
        bpy.ops.render.render(write_still=True)
    print("TOMADA", folder, len(best), "quadros")
