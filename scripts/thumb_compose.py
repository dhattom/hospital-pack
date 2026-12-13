"""Thumb final: pega o render 3D (promo/thumb_3d_raw.png) e põe sombras, selo H e textos.
Uso (na raiz do projeto): python scripts/thumb_compose.py
Precisa de Pillow (pip install pillow). Saida: promo/thumb.png
"""
import pathlib
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

BASE = pathlib.Path(__file__).resolve().parent.parent
SRC = BASE / "promo" / "thumb_3d_raw.png"
OUT = BASE / "promo" / "thumb.png"
FONT_DIR = pathlib.Path(__file__).resolve().parent / "fonts"   # Inter (opcional)

TITLE = "AMERICAN HOSPITAL"
SUB = "Furnished  ·  Working elevator  ·  2 floors"


def font(name, size):
    """Inter (scripts/fonts ou instalada no sistema); se não achar, Segoe UI ou a fonte padrão do Pillow."""
    bold = "Bold" in name or "SemiBold" in name
    candidates = [
        FONT_DIR / name,
        pathlib.Path("/usr/share/fonts/opentype/inter") / name,
        pathlib.Path("C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf"),
    ]
    for p in candidates:
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default(size=size)


def main():
    img = Image.open(SRC).convert("RGB")
    W, H = img.size
    S = W / 1920                          # escala em relação ao layout de 1920 x 1080
    img = ImageEnhance.Contrast(img).enhance(1.02).convert("RGBA")

    # sombra inferior
    grad = Image.linear_gradient("L").rotate(90).resize((W, H)).point(lambda v: int(max(0, v - 120) * 1.1))
    shade = Image.new("RGBA", (W, H), (6, 24, 30, 0))
    shade.putalpha(grad)
    img = Image.alpha_composite(img, shade)

    # vinheta
    vig = Image.radial_gradient("L").resize((W, H)).point(lambda v: int(max(0, v - 150) * 0.9))
    vign = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vign.putalpha(vig)
    img = Image.alpha_composite(img, vign)

    f_title = font("Inter-SemiBold.otf", round(76 * S))
    f_sub = font("Inter-Regular.otf", round(32 * S))
    f_badge = font("Inter-Bold.otf", round(46 * S))

    def shadowed(base, xy, txt, fnt, fill):
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((xy[0] + 3 * S, xy[1] + 5 * S), txt, font=fnt, fill=(0, 0, 0, 170))
        base = Image.alpha_composite(base, sh.filter(ImageFilter.GaussianBlur(8 * S)))
        ImageDraw.Draw(base).text(xy, txt, font=fnt, fill=fill)
        return base

    # selo H
    bx, by, bs = round(96 * S), round(800 * S), round(64 * S)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((bx + 2 * S, by + 4 * S, bx + bs + 2 * S, by + bs + 4 * S),
                                         radius=12 * S, fill=(0, 0, 0, 150))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(6 * S)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((bx, by, bx + bs, by + bs), radius=12 * S, fill=(24, 92, 178, 255))
    hb = d.textbbox((0, 0), "H", font=f_badge)
    d.text((bx + bs / 2 - (hb[2] - hb[0]) / 2 - hb[0], by + bs / 2 - (hb[3] - hb[1]) / 2 - hb[1]),
           "H", font=f_badge, fill=(255, 255, 255, 255))

    img = shadowed(img, (round(184 * S), round(790 * S)), TITLE, f_title, (255, 255, 255, 255))
    img = shadowed(img, (round(186 * S), round(878 * S)), SUB, f_sub, (222, 240, 238, 255))

    img.convert("RGB").save(OUT, "PNG", optimize=True)
    print("Imagem:", OUT, (W, H))


if __name__ == "__main__":
    main()
