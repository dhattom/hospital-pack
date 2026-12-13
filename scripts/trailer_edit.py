"""
Monta o trailer do hospital: trilha original sintetizada (lo-fi calma), textos e cortes na batida (96 bpm: 1 tempo = 15 quadros).
Uso: blender -b --factory-startup -P scripts/trailer_edit.py      Saida: promo/trailer.mp4 (1920x1080, 24 fps)
Quadros em promo/raw/trailer/ (feitos por trailer_frames.py). STILLS=1,8,12 gera so esses segundos, para conferir.
"""
import os
import pathlib
import shutil
import subprocess
import tempfile
import wave

import bpy
import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
FRAMES = BASE / "promo" / "raw" / "trailer"
TMP = pathlib.Path(tempfile.mkdtemp(prefix="trailer_"))
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
FPS, SR, BEAT, BEATS = 24, 48000, 15, 58  # BEAT em quadros
SEC = BEAT / FPS
TOTAL = BEATS * SEC
# tomadas (pastas), primeiro quadro, velocidade (so inteira: fracao engasga), tempos que dura, entrada
CUTS = [
    (["241_0"], 29, 1, 1, "zoom"), (["243_0"], 2, 2, 1, "right"), (["246_0"], 3, 2, 1, "left"), (["245_0"], 22, 2, 1, "zoom"),
    (["239_0", "240_0"], 1, 1, 8, "zoom"),
    (["241_0"], 14, 1, 5, "zoom"), (["242_0"], 4, 1.0, 3, "left"), (["243_0"], 2, 1.0, 3, "right"), (["244_0"], 2, 1, 5, "zoom"),
    (["245_0"], 8, 1, 4, "left"), (["246_0"], 1, 1, 4, "right"),
]
ROOMS = [("247_0", "Main lobby", 2), ("247_1", "Waiting room", 2), ("249_0", "Coffee shop", 2), ("250_0", "Trauma room", 2),
         ("249_1", "CT scanner", 1), ("250_1", "Intensive care", 1), ("251_0", "Nurses\u2019 station", 1), ("251_1", "Operating room", 1)]
CUTS += [([n], 1, 1 if b == 2 else 2, b, ("right", "left")[i % 2]) for i, (n, _, b) in enumerate(ROOMS)]
CUTS += [(["252_0", "253_0"], 1, 1.0, 10, "zoom")]
LIMIT = {"239_0": 72, "252_0": 72}  # onde a tomada seguinte continua
assert sum(c[3] for c in CUTS) == BEATS

# ---------- trilha ----------
rng = np.random.default_rng(11)
N = int(SR * (TOTAL + 4))
dry, send = np.zeros((2, N)), np.zeros((2, N))   # bateria e efeitos
mdry, msend = np.zeros((2, N)), np.zeros((2, N))  # harmonia (abaixa a cada bumbo)


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def add(sig, at, gain, pan=0.0, wet=0.2, music=True):
    i = max(0, int(at * SR))
    sig = sig[: N - i] * gain
    d, w = (mdry, msend) if music else (dry, send)
    for ch, g in ((0, np.cos((pan + 1) * np.pi / 4)), (1, np.sin((pan + 1) * np.pi / 4))):
        d[ch, i:i + len(sig)] += sig * g
        w[ch, i:i + len(sig)] += sig * g * wet


def band(sig, low=0, high=20000):
    f, q = np.fft.rfft(sig), np.fft.rfftfreq(len(sig), 1 / SR)
    f *= 1 / (1 + (q / high) ** 4)
    if low:
        f *= (q / low) ** 4 / (1 + (q / low) ** 4)
    return np.fft.irfft(f, len(sig))


def ramp(dur):
    return np.arange(int(dur * SR)) / SR


def keys(m, dur=1.6):
    """Piano eletrico suave (FM)."""
    t = ramp(dur)
    f = hz(m)
    mod = 1.3 * np.exp(-t * 9) * np.sin(2 * np.pi * f * 14 * t) * .25 + .9 * np.exp(-t * 4) * np.sin(2 * np.pi * f * t)
    return np.sin(2 * np.pi * f * t + mod) * np.exp(-t * 3.4) * np.clip(t / .004, 0, 1) * np.clip((dur - t) / .06, 0, 1)


def pad(notes, dur, high=1400):
    t = ramp(dur + .5)
    s = np.zeros_like(t)
    for m in notes:
        for det in (-.07, 0, .07):
            s += 2 * ((t * hz(m + det) + rng.random()) % 1) - 1
    return band(s, 120, high) / len(notes) * np.clip(t / .25, 0, 1) * np.clip((dur + .5 - t) / .5, 0, 1)


def bass(m, dur):
    t = ramp(dur)
    f = hz(m)
    return (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) + .12 * np.sin(6 * np.pi * f * t)) * np.clip(t / .008, 0, 1) * np.clip((dur - t) / .05, 0, 1)


def kick():
    t = ramp(.34)
    return np.sin(2 * np.pi * np.cumsum(47 + 110 * np.exp(-t * 42)) / SR) * np.exp(-t * 11) + .15 * band(rng.normal(size=len(t)), 1500, 6000) * np.exp(-t * 300)


def clap():
    t = ramp(.22)
    env = sum(np.where(t >= d, np.exp(-(t - d) * (120 if d < .02 else 24)), 0) for d in (0, .01, .02))
    return band(rng.normal(size=len(t)), 900, 7000) * env


def hat(decay=70):
    t = ramp(.14)
    return band(rng.normal(size=len(t)), 7500, 16000) * np.exp(-t * decay)


def riser(dur):
    t = np.linspace(0, 1, int(dur * SR))
    return band(rng.normal(size=len(t)), 700, 7000) * t ** 3 * np.clip((1 - t) * 25, 0, 1)


def boom():
    t = ramp(2.2)
    return np.sin(2 * np.pi * np.cumsum(40 + 50 * np.exp(-t * 14)) / SR) * np.exp(-t * 2.6) + .25 * band(rng.normal(size=len(t)), 100, 2500) * np.exp(-t * 5)


def snare():
    t = ramp(.24)
    return band(rng.normal(size=len(t)), 500, 4200) * np.exp(-t * 26) + .5 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 34)


def soft_kick():
    t = ramp(.32)
    return np.sin(2 * np.pi * np.cumsum(46 + 60 * np.exp(-t * 40)) / SR) * np.exp(-t * 12) * np.clip(t / .003, 0, 1)


def pop(m=84):
    t = ramp(.16)
    return np.sin(2 * np.pi * np.cumsum(hz(m) * (1 + .5 * np.exp(-t * 60))) / SR) * np.exp(-t * 34) * np.clip(t / .002, 0, 1)


def swish(dur=.42):
    t = np.linspace(0, 1, int(dur * SR))
    return band(rng.normal(size=len(t)), 500, 4200) * np.sin(np.pi * t ** 1.6) ** 2


# acordes com setima, calmos: baixo e quatro notas
Dmaj, Bm, Gmaj, A7, Em, Fsm = (38, 57, 61, 66, 69), (35, 57, 62, 66, 69), (31, 59, 62, 66, 71), (33, 57, 62, 64, 69), (40, 55, 62, 66, 71), (42, 57, 61, 64, 69)
BARS = [Dmaj, Gmaj, A7, Dmaj, Bm, Gmaj, Em, A7, Dmaj, Bm, Gmaj, Em, A7, Dmaj]  # 14 compassos de 4 tempos
SWING = .58
kicks = []
for b, (root, *notes) in enumerate(BARS):
    at = b * 4 * SEC
    if b == 13:  # acorde final, aberto
        for i, m in enumerate([root + 12, *notes, 73, 78]):
            add(keys(m, 3.4), at + i * .07, .2, (i - 3) / 6, .7)
        add(bass(root, 3), at, .2, 0, .05)
        add(pad(notes, 3.2, 1000), at, .13, 0, .6)
        add(soft_kick(), at, .5, 0, .1, False)
        continue
    add(pad(notes, 4 * SEC, 900), at, .12, 0, .5)
    for x, g in ((0, .17), (1.5, .11), (2.5, .12)):  # acordes do piano eletrico, levemente arpejados
        for i, m in enumerate(notes):
            add(keys(m, 2.0), at + x * SEC + i * .014 + rng.uniform(0, .008), g * rng.uniform(.85, 1), (-.4, .4, -.15, .2)[i], .4)
    for x, d, up in ((0, 1.3, 0), (1.5, .4, 0), (2, 1.3, 0), (3.5, .4, 7 if b % 2 else 12)):
        add(bass(root + up, d * SEC), at + x * SEC, .25, 0, .02)
    if b == 0:
        continue
    for x in (0, 1.5 + (SWING - .5), 2.0) if b % 2 else (0, 2.5 + (SWING - .5)):
        add(soft_kick(), at + x * SEC, .55, 0, .03, False)
        kicks.append(at + x * SEC)
    for x in (1, 3):
        add(snare(), at + x * SEC, .15, .05, .25, False)
    for i in range(4):
        add(hat(90), at + i * SEC, .035, .3, .1, False)
        add(hat(60), at + (i + SWING) * SEC, .055, -.25, .15, False)
    if 9 <= b <= 11:  # passeio pelas salas: brilho extra, sem subir a energia
        for i in range(8):
            add(keys(notes[i % 4] + 24, .7), at + (i // 2 + (SWING if i % 2 else 0)) * SEC, .045, (-.6, .6)[i % 2], .7)

# melodia calma: inicio em tempos, duracao em tempos, nota
TUNE = [(4, 1.5, 74), (5.5, .5, 73), (6, 2, 71), (8, 1.5, 69), (9.5, .5, 71), (10, 2, 73), (12.5, .5, 78), (13, 1, 76), (14, 2, 73), (16.5, .5, 74), (17, 1, 73), (18, 2, 69),
        (20.5, .5, 71), (21, 1, 74), (22, 2, 78), (24, 1.5, 76), (25.5, .5, 74), (26, 2, 71), (28.5, .5, 69), (29, 1, 73), (30, 2, 76), (32.5, .5, 78), (33, 1, 81), (34, 2, 78),
        (36, 1.5, 78), (37.5, .5, 76), (38, 2, 74), (40, 1.5, 74), (41.5, .5, 76), (42, 2, 78), (44, 1, 79), (45, 1, 78), (46, 1, 76), (47, 1, 74), (48.5, .5, 73), (49, 1, 74), (50, 2, 76)]
for at, dur, m in TUNE:
    add(keys(m, max(1.2, dur * SEC + .9)), (int(at) + (SWING if at % 1 else 0)) * SEC, .17, .12, .6)

# sons curtos e discretos, junto de cada corte e texto
beat = 0
for i, (_, _, _, length, kind) in enumerate(CUTS):
    t = beat * SEC
    if i:
        add(swish(.42 if length > 1 else .3), t - (.25 if length > 1 else .18), .10 if kind == "zoom" else .13, {"left": .5, "right": -.5}.get(kind, 0), .25, False)
    beat += length
for t in (0, 1, 2, 3, 4, 12, 17, 23, 28, 32, 48, 49, 50, 51):
    add(pop(81 if t % 2 else 86), t * SEC + .04, .13, 0, .5, False)

duck = np.ones(N)  # a harmonia respira de leve com o bumbo
shape = 1 - .22 * np.exp(-ramp(.4) * 10)
for k in kicks:
    i = int(k * SR)
    duck[i:i + len(shape)] = np.minimum(duck[i:i + len(shape)], shape)
n = int(2.0 * SR)
size = 2 ** int(np.ceil(np.log2(N + n)))
mix = np.zeros((2, N))
for ch in (0, 1):
    ir = band(rng.normal(size=n) * np.exp(-ramp(2.0)[:n] * 3.2), 250, 5000)
    ir /= np.sqrt((ir ** 2).sum())
    wet = np.fft.irfft(np.fft.rfft(msend[ch] * duck + send[ch], size) * np.fft.rfft(ir, size), size)[:N]
    mix[ch] = band(mdry[ch] * duck, 0, 6500) + dry[ch] + .6 * wet
mix = mix.T[: int(TOTAL * SR)]
mix = np.tanh(mix / np.sqrt((mix ** 2).mean()) * .135)
mix *= min(1, .84 / np.abs(mix).max())
mix[-int(1.2 * SR):] *= np.linspace(1, 0, int(1.2 * SR))[:, None]
with wave.open(str(TMP / "music.wav"), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
print("Trilha: RMS %.1f dB, pico %.2f; por trecho:" % (20 * np.log10(np.sqrt((mix ** 2).mean())), np.abs(mix).max()),
      [round(float(20 * np.log10(np.sqrt((mix[a * SR:(a + 5) * SR] ** 2).mean()))), 1) for a in range(0, 35, 5)])

# ---------- textos (PNG transparente) ----------
CSS = """<style>*{margin:0;box-sizing:border-box}body{width:1920px;height:1080px;overflow:hidden;color:#fff;font-family:'Segoe UI',Arial,sans-serif;position:relative}
h1{font-size:140px;line-height:1;font-weight:800;letter-spacing:-3px}h2{font-size:104px;line-height:1.05;font-weight:800;letter-spacing:-2px}
p{font-size:42px;line-height:1.3;margin-top:10px;color:#e4f0f0}.mid{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
.huge{font-size:270px;line-height:1;font-weight:900;letter-spacing:-8px;text-shadow:0 8px 60px rgba(0,20,26,.65)}
.bl{position:absolute;left:96px;bottom:76px}.row{display:flex;align-items:center;gap:36px}.num{width:132px;height:132px;border-radius:30px;background:#e0403a;font-size:84px;font-weight:800;line-height:126px;text-align:center}
.steps{display:flex;gap:12px;margin-top:34px}.steps i{width:150px;height:10px;border-radius:9px;background:rgba(255,255,255,.3)}.steps .on{background:#fff}</style>"""
LOW = "<div style='position:absolute;inset:0;background:linear-gradient(0deg,rgba(6,30,36,.9) 0,rgba(6,30,36,.62) 22%,rgba(6,30,36,0) 48%)'></div>"
SIDE = "<div style='position:absolute;inset:0;background:linear-gradient(90deg,rgba(6,30,36,.9) 0,rgba(6,30,36,.62) 30%,rgba(6,30,36,0) 58%)'></div>"
DARK = "<div style='position:absolute;inset:0;background:rgba(6,30,36,.74)'></div>"
VEIL = "<div style='position:absolute;inset:0;background:radial-gradient(rgba(6,30,36,.62),rgba(6,30,36,.28))'></div>"


def feature(n, head, sub):
    steps = "".join("<i class='%s'></i>" % ("on" if i < n else "") for i in range(5))
    return "<div class=bl><div class=row><div class=num>%d</div><div><h2>%s</h2><p>%s</p></div></div><div class=steps>%s</div></div>" % (n, head, sub, steps)


def huge(word, size=270):
    return "<div class=mid><div class=huge style='font-size:%dpx'>%s</div></div>" % (size, word)


def png(name, html):
    page, out = TMP / (name + ".html"), TMP / (name + ".png")
    page.write_text("<meta charset=utf-8>" + CSS + html, encoding="utf-8")
    subprocess.run([EDGE, "--headless", "--disable-gpu", "--hide-scrollbars", "--default-background-color=00000000", "--user-data-dir=%s" % (TMP / "profile"),
                    "--window-size=1920,1080", "--screenshot=%s" % out, page.as_uri()], capture_output=True, timeout=90)
    assert out.exists(), name
    return str(out)


CORNER, MID = (.05, .07), (.5, .5)
CHIP = "<span style='border:2px solid rgba(255,255,255,.55);border-radius:99px;padding:12px 34px;font-size:36px;font-weight:600'>%s</span>"
# texto, centro do movimento, entrada e saida (em tempos)
TEXTS = [(huge(w), MID, i, i + 1) for i, w in enumerate(("Doors", "Elevator", "Curtains", "Beds"))]
TEXTS += [
    (huge("They all work.", 220), MID, 4, 6),
    ("<div style='position:absolute;left:96px;top:330px'><h1>American<br>Hospital</h1><p style='font-size:50px;margin-top:26px'>Ready-to-use building for Roblox</p></div>", (.05, .55), 6.5, 12),
    (feature(1, "Automatic doors", "They slide open when someone walks up"), CORNER, 12, 17),
    (feature(2, "Working elevator", "From the lobby to the rooftop"), CORNER, 17, 23),
    (feature(3, "Rooftop helipad", "Reached by elevator or stairs"), CORNER, 23, 28),
    (feature(4, "Adjustable beds", "Raise the bed and tilt the back"), CORNER, 28, 32),
    (feature(5, "Privacy curtains", "Open and close around each bed"), CORNER, 32, 36),
]
at = 36
for _, label, length in ROOMS:
    TEXTS.append(("<div class=bl><h2 style='font-size:124px'>%s</h2></div>" % label, CORNER, at, at + length))
    at += length
for i, (value, what) in enumerate((("52", "doors to open"), ("20", "curtains to close"), ("14", "adjustable beds"), ("8", "patient rooms"))):
    TEXTS.append(("<div class=mid><div class=huge style='font-size:400px'>%s</div><h2 style='font-size:84px'>%s</h2></div>" % (value, what), MID, 48 + i, 49 + i))
TEXTS.append(("<div class=mid><h1 style='font-size:156px'>American Hospital</h1><p style='font-size:50px;margin-top:22px'>Fully furnished building for Roblox</p>"
              "<div style='margin-top:60px;display:flex;gap:26px'>" + "".join(CHIP % c for c in (".rbxm + FBX files", "Scripts included", "Guides in English and Portuguese")) + "</div></div>", MID, 52, 58))
SHADES = [(VEIL, 0, 6), (SIDE, 6, 12), (LOW, 12, 48), (DARK, 48, 58)]

# ---------- montagem ----------
scene = bpy.context.scene
r = scene.render
r.fps = FPS
r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, 100
scene.view_settings.view_transform = "Standard"
scene.frame_start, scene.frame_end = 1, BEATS * BEAT
strips = scene.sequence_editor_create().strips


def fr(beats):
    return int(round(beats * BEAT)) + 1


def animate(target, prop, keys_):
    for f, v in keys_:
        setattr(target, prop, v)
        target.keyframe_insert(prop, frame=f)


def ease(a, b, frames):
    """Entrada rapida que freia suave."""
    return [a + (b - a) * (1 - (1 - i / frames) ** 3) for i in range(frames + 1)]


beat = 0
for i, (folders, first, speed, length, kind) in enumerate(CUTS):
    source = [f for d in folders for f in sorted((FRAMES / d).glob("*.jpg"))[: LIMIT.get(d)]]
    start, count = fr(beat), length * BEAT
    folder = TMP / ("cut%02d" % i)
    folder.mkdir()
    for k in range(count):
        n_ = first - 1 + int(k * speed)
        if n_ >= len(source):
            assert i == len(CUTS) - 1, (folders, n_, len(source))  # so o fim pode segurar o ultimo quadro
            n_ = len(source) - 1
        shutil.copy(source[n_], folder / ("%04d.jpg" % k))
    files = sorted(folder.glob("*.jpg"))
    s = strips.new_image("cut%d" % i, str(files[0]), 1, start)
    for f in files[1:]:
        s.elements.append(f.name)
    s.frame_final_duration = count
    s.transform.filter = "BILINEAR"
    steps = 7 if length > 1 else 5
    top = {"zoom": 1.16, "left": 1.2, "right": 1.2}[kind] if i else 1.06
    scale = ease(top, 1.0, steps)
    end = 1.0 + (.05 if length > 1 else .03)  # aproximacao lenta, para nunca parar
    for axis in ("scale_x", "scale_y"):
        animate(s.transform, axis, [(start + k, v + (end - 1) * k / count) for k, v in enumerate(scale)] + [(start + count - 1, end)])
    if kind != "zoom":
        side = 1 if kind == "left" else -1
        animate(s.transform, "offset_x", [(start + k, side * (v - 1) * 900) for k, v in enumerate(scale)])
        blur = strips.new_effect("blur%d" % i, "GAUSSIAN_BLUR", 2, start, length=4, input1=s)
        blur.size_y = 0
        animate(blur, "size_x", [(start, 60), (start + 1, 34), (start + 2, 14), (start + 3, 2)])
    beat += length

for i, (html, a, b) in enumerate(SHADES):
    s = strips.new_image("shade%d" % i, png("shade%d" % i, html), 3, fr(a))
    s.frame_final_duration = fr(b) - fr(a)
    s.blend_type = "ALPHA_OVER"
    if a:
        animate(s, "blend_alpha", [(fr(a), .0), (fr(a) + 5, 1.0)])

for i, (html, origin, a, b) in enumerate(TEXTS):
    f0 = fr(a) + (0 if i == 0 else 1)
    s = strips.new_image("text%d" % i, png("text%d" % i, html), 4, f0)
    s.frame_final_duration = fr(b) - f0
    s.blend_type = "ALPHA_OVER"
    s.transform.origin = origin
    for axis in ("scale_x", "scale_y"):  # salta e assenta
        animate(s.transform, axis, [(f0, .82), (f0 + 2, 1.03), (f0 + 4, 1.015), (f0 + 6, 1.0)])
    animate(s, "blend_alpha", [(f0, .35 if i else 1.0), (f0 + 2, 1.0)])

black = strips.new_effect("black", "COLOR", 5, 1, length=BEATS * BEAT)
black.color, black.blend_type = (0, 0, 0), "ALPHA_OVER"
animate(black, "blend_alpha", [(1, 0.0), (BEATS * BEAT - 14, 0.0), (BEATS * BEAT - 1, 1.0)])
strips.new_sound("music", str(TMP / "music.wav"), 6, 1)

r.use_sequencer = True
for flag in [p.identifier for p in r.bl_rna.properties if p.identifier.startswith("use_stamp")]:
    setattr(r, flag, False)  # sem metadados no video
img = r.image_settings
out = os.environ.get("TRAILER_OUT", str(BASE / "promo" / "trailer.mp4"))
if os.environ.get("STILLS"):
    img.media_type = "IMAGE"
    img.file_format = "JPEG"
    for f in os.environ["STILLS"].split(","):
        scene.frame_set(int(float(f) * FPS) + 1)
        r.filepath = os.path.join(os.path.dirname(out), "still_%06.2f.jpg" % float(f))
        bpy.ops.render.render(write_still=True)
else:
    img.media_type = "VIDEO"
    img.file_format = "FFMPEG"
    ff = r.ffmpeg
    ff.format, ff.codec, ff.constant_rate_factor, ff.ffmpeg_preset = "MPEG4", "H264", "HIGH", "GOOD"
    ff.gopsize = 24
    ff.audio_codec, ff.audio_bitrate, ff.audio_mixrate = "AAC", 256, SR
    ff.audio_channels = "STEREO"
    r.filepath = out
    bpy.ops.render.render(animation=True)
print("Pronto:", out)
