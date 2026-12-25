"""Designed art pieces for Shorts covers (assembled in Canva over a photo, like the GTA face-off).

Style: thick dark outline + white inner rim + gradient fill + hard drop shadow (crisp at phone size).
  price_tag.png   paper price tag, launch price struck through, today's price in red   (GPU prices Short)
  ai_chip.png     chip-shaped badge reading "AI", glowing amber                        (GPU prices Short)
  cl16.png/cl30.png  big latency numbers with "DDR4"/"DDR5" labels                       (DDR5 latency Short)
  eq_10ns.png     round badge "= 10 ns"                                                (DDR5 latency Short)
  shade_split.png 1080x1920 overlay: darkens top/bottom, cyan|green seam at y=960       (DDR5 latency Short)
Run: python3 brand/shorts_art.py  -> writes into brand/shorts_art/
"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from render import BRAND_TITLE_FONT
OUT = os.path.join(HERE, "shorts_art"); os.makedirs(OUT, exist_ok=True)
F = lambda s: ImageFont.truetype(BRAND_TITLE_FONT, s)


def vgrad(w, h, stops):
    g = Image.new("RGB", (w, h)); d = ImageDraw.Draw(g)
    for y in range(h):
        f = y / max(1, h - 1)
        for i in range(len(stops) - 1):
            if stops[i][0] <= f <= stops[i + 1][0]:
                t = (f - stops[i][0]) / (stops[i + 1][0] - stops[i][0]); a, b = stops[i][1], stops[i + 1][1]
                d.line([(0, y), (w, y)], fill=tuple(int(a[k] + (b[k] - a[k]) * t) for k in range(3))); break
    return g.convert("RGBA")


def mask(size, org, text, font, stroke=0):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).text(org, text, font=font, fill=255, stroke_width=stroke, stroke_fill=255)
    return m


def styled(text, size, stops, outline=(14, 10, 30), label=None, label_col=(255, 255, 255)):
    """Big outlined number with gradient fill, optional small label underneath, one PNG."""
    f = F(size); lf = F(int(size * 0.32)) if label else None
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    l, t, r, b = d.textbbox((0, 0), text, font=f)
    pad, sh = int(size * 0.12), int(size * 0.04)
    lw = lh = 0
    if label:
        ll, lt, lr, lb = d.textbbox((0, 0), label, font=lf, stroke_width=int(size * 0.035)); lw, lh = lr - ll, lb - lt
    W = max(r - l, lw) + 2 * pad + sh; H = (b - t) + (lh + int(size * 0.04) if label else 0) + 2 * pad + sh
    org = ((W - sh - (r - l)) // 2 - l, pad - t)
    outer, rim, inner = (mask((W, H), org, text, f, int(size * s)) for s in (0.075, 0.045, 0))
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow = Image.new("L", (W, H), 0); shadow.paste(outer, (sh, sh))
    if label:
        lorg = ((W - sh - lw) // 2 - d.textbbox((0, 0), label, font=lf)[0], pad + (b - t) + int(size * 0.04) - d.textbbox((0, 0), label, font=lf)[1])
        lout = mask((W, H), lorg, label, lf, int(size * 0.035))
        s2 = Image.new("L", (W, H), 0); s2.paste(lout, (sh, sh))
        shadow = Image.composite(Image.new("L", (W, H), 255), shadow, s2)
    blk = Image.new("RGBA", (W, H), (0, 0, 0, 255)); blk.putalpha(shadow.point(lambda v: v * 200 // 255))
    img = Image.alpha_composite(img, blk)
    for m, c in ((outer, outline + (255,)), (rim, (255, 255, 255, 255))):
        layer = Image.new("RGBA", (W, H), c); layer.putalpha(m); img = Image.alpha_composite(img, layer)
    fill = vgrad(W, H, stops); fill.putalpha(inner); img = Image.alpha_composite(img, fill)
    if label:
        layer = Image.new("RGBA", (W, H), outline + (255,)); layer.putalpha(lout); img = Image.alpha_composite(img, layer)
        layer = Image.new("RGBA", (W, H), label_col + (255,)); layer.putalpha(mask((W, H), lorg, label, lf)); img = Image.alpha_composite(img, layer)
    return img


def price_tag():
    W, H = 900, 560
    img = Image.new("RGBA", (W + 60, H + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    tag = [(150, 30), (W - 10, 30), (W - 10, H - 10), (150, H - 10), (20, H // 2)]
    d.polygon([(x + 22, y + 22) for x, y in tag], fill=(0, 0, 0, 170))            # hard shadow
    d.polygon(tag, fill=(14, 10, 30, 255))                                         # outline
    inner = [(160, 46), (W - 26, 46), (W - 26, H - 26), (160, H - 26), (42, H // 2)]
    d.polygon(inner, fill=(250, 244, 230, 255))                                    # paper
    d.ellipse([92, H // 2 - 26, 144, H // 2 + 26], fill=(14, 10, 30, 255))         # hole
    d.ellipse([104, H // 2 - 14, 132, H // 2 + 14], fill=(0, 0, 0, 0))
    # string
    d.line([(118, H // 2), (40, 0)], fill=(250, 244, 230, 255), width=8)
    # old price, struck through
    f1 = F(130); d.text((560, 150), "$299", font=f1, fill=(120, 120, 135, 255), anchor="mm")
    d.line([(400, 165), (720, 130)], fill=(230, 30, 60, 255), width=18)
    # new price
    f2 = F(230); d.text((560, 360), "$500", font=f2, fill=(230, 30, 60, 255), anchor="mm", stroke_width=6, stroke_fill=(14, 10, 30, 255))
    f3 = F(40); d.text((560, H - 60), "RTX 5060 · NOV 2026", font=f3, fill=(14, 10, 30, 255), anchor="mm")
    img = img.rotate(-8, resample=Image.BICUBIC, expand=True)
    img.save(os.path.join(OUT, "price_tag.png"))


def ai_chip():
    S = 420; img = Image.new("RGBA", (S + 40, S + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    c0, c1 = 70, S - 70
    for k in range(5):                                       # pins on 4 sides
        p = c0 + 25 + k * (c1 - c0 - 50) / 4
        for (x0, y0, x1, y1) in ((p - 9, 20, p + 9, c0), (p - 9, c1, p + 9, S - 20), (20, p - 9, c0, p + 9), (c1, p - 9, S - 20, p + 9)):
            d.rounded_rectangle([x0 + 14, y0 + 14, x1 + 14, y1 + 14], 4, fill=(0, 0, 0, 160))
            d.rounded_rectangle([x0, y0, x1, y1], 4, fill=(255, 200, 80, 255), outline=(14, 10, 30, 255), width=4)
    d.rounded_rectangle([c0 + 16, c0 + 16, c1 + 16, c1 + 16], 34, fill=(0, 0, 0, 170))
    d.rounded_rectangle([c0, c0, c1, c1], 34, fill=(14, 10, 30, 255))
    body = vgrad(c1 - c0 - 24, c1 - c0 - 24, [(0, (255, 196, 60)), (1, (255, 110, 40))])
    m = Image.new("L", body.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, body.width - 1, body.height - 1], 24, fill=255)
    img.paste(body, (c0 + 12, c0 + 12), m)
    d.text(((c0 + c1) // 2, (c0 + c1) // 2), "AI", font=F(150), fill=(14, 10, 30, 255), anchor="mm")
    img.save(os.path.join(OUT, "ai_chip.png"))


def eq_badge():
    S = 360; img = Image.new("RGBA", (S + 30, S + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.ellipse([22, 22, S + 22, S + 22], fill=(0, 0, 0, 170))
    d.ellipse([0, 0, S, S], fill=(14, 10, 30, 255))
    d.ellipse([14, 14, S - 14, S - 14], fill=(255, 255, 255, 255))
    body = vgrad(S - 44, S - 44, [(0, (60, 255, 150)), (1, (20, 170, 255))])
    m = Image.new("L", body.size, 0); ImageDraw.Draw(m).ellipse([0, 0, body.width - 1, body.height - 1], fill=255)
    img.paste(body, (22, 22), m)
    d.text((S // 2, S // 2 - 52), "=", font=F(150), fill=(14, 10, 30, 255), anchor="mm")
    d.text((S // 2, S // 2 + 70), "10 ns", font=F(92), fill=(14, 10, 30, 255), anchor="mm")
    img.save(os.path.join(OUT, "eq_10ns.png"))


def shade_split():
    W, H = 1080, 1920
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def g(y0, y1, a0, a1):
        for y in range(y0, y1): d.line([(0, y), (W, y)], fill=(6, 8, 16, int(a0 + (a1 - a0) * (y - y0) / max(1, y1 - y0 - 1))))
    g(0, 420, 180, 60); g(420, 954, 60, 150); g(966, 1500, 150, 60); g(1500, H, 60, 190)
    d.rectangle([0, 954, W, 966], fill=(255, 255, 255, 255))
    d.rectangle([0, 946, W, 953], fill=(20, 170, 255, 255)); d.rectangle([0, 967, W, 974], fill=(60, 255, 150, 255))
    im.save(os.path.join(OUT, "shade_split.png"))


if __name__ == "__main__":
    price_tag(); ai_chip(); eq_badge(); shade_split()
    styled("CL16", 520, [(0, (120, 220, 255)), (1, (30, 110, 255))], label="DDR4").save(os.path.join(OUT, "cl16.png"))
    styled("CL30", 520, [(0, (140, 255, 180)), (1, (20, 190, 110))], label="DDR5").save(os.path.join(OUT, "cl30.png"))
    for n in sorted(os.listdir(OUT)):
        print(n, Image.open(os.path.join(OUT, n)).size)


def blame_ai():
    """'BLAME' in the outlined gradient style with the AI chip badge locked to its right, one piece."""
    word = styled("BLAME", 300, [(0, (255, 110, 110)), (1, (215, 20, 55))])
    chip = Image.open(os.path.join(OUT, "ai_chip.png")).resize((400, 400), Image.LANCZOS).rotate(-10, resample=Image.BICUBIC, expand=True)
    W = word.width + chip.width - 60; H = max(word.height, chip.height)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.alpha_composite(word, (0, (H - word.height) // 2 + 10))
    out.alpha_composite(chip, (word.width - 60, (H - chip.height) // 2))
    out.save(os.path.join(OUT, "blame_ai.png")); return out.size


if __name__ == "__main__":
    print("blame_ai", blame_ai())


def pixel_grid():
    """A GPU warp: 32 pixels (8x4). Lit pixels run together; the 'shadow' pixels sit dark, waiting."""
    cols, rows, s, g = 8, 4, 110, 16
    W, H = cols * s + (cols - 1) * g + 60, rows * s + (rows - 1) * g + 60
    img = Image.new("RGBA", (W + 20, H + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([20, 20, W + 20, H + 20], 40, fill=(0, 0, 0, 170))
    d.rounded_rectangle([0, 0, W, H], 40, fill=(14, 10, 30, 255))
    shadow = {(5, 0), (6, 0), (7, 0), (6, 1), (7, 1), (7, 2), (4, 1), (5, 2), (6, 2), (6, 3), (7, 3), (5, 3)}
    for r in range(rows):
        for c in range(cols):
            x, y = 30 + c * (s + g), 30 + r * (s + g)
            if (c, r) in shadow:
                d.rounded_rectangle([x, y, x + s, y + s], 18, fill=(40, 30, 70, 255), outline=(255, 70, 110, 255), width=6)
            else:
                tile = vgrad(s, s, [(0, (120, 240, 255)), (1, (40, 140, 255))])
                m = Image.new("L", (s, s), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, s - 1, s - 1], 18, fill=255)
                img.paste(tile, (x, y), m)
    img.save(os.path.join(OUT, "pixel_grid.png"))


def stopwatch():
    S = 420; img = Image.new("RGBA", (S + 40, S + 120), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    cx, cy, R = S // 2, S // 2 + 80, S // 2 - 10
    d.rounded_rectangle([cx - 45 + 18, 6 + 18, cx + 45 + 18, 70 + 18], 14, fill=(0, 0, 0, 160))
    d.rounded_rectangle([cx - 45, 6, cx + 45, 70], 14, fill=(255, 200, 80, 255), outline=(14, 10, 30, 255), width=8)
    d.ellipse([cx - R + 22, cy - R + 22, cx + R + 22, cy + R + 22], fill=(0, 0, 0, 170))
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(14, 10, 30, 255))
    d.ellipse([cx - R + 16, cy - R + 16, cx + R - 16, cy + R - 16], fill=(255, 255, 255, 255))
    face = vgrad(2 * R - 56, 2 * R - 56, [(0, (255, 120, 170)), (1, (150, 70, 230))])
    m = Image.new("L", face.size, 0); ImageDraw.Draw(m).ellipse([0, 0, face.width - 1, face.height - 1], fill=255)
    img.paste(face, (cx - R + 28, cy - R + 28), m)
    for k in range(12):
        a = math.radians(k * 30); r0, r1 = R - 60, R - 38
        d.line([(cx + r0 * math.sin(a), cy - r0 * math.cos(a)), (cx + r1 * math.sin(a), cy - r1 * math.cos(a))], fill=(255, 255, 255, 230), width=7)
    d.text((cx, cy + 6), "30s", font=F(140), fill=(255, 255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=(14, 10, 30, 255))
    img.save(os.path.join(OUT, "stopwatch_30s.png"))


if __name__ == "__main__":
    pixel_grid(); stopwatch()
    styled("32", 560, [(0, (120, 240, 255)), (1, (90, 90, 255))], label="PIXELS").save(os.path.join(OUT, "num_32.png"))
    gta = [(0, (64, 70, 230)), (0.35, (170, 70, 210)), (0.62, (255, 80, 150)), (1, (255, 190, 80))]
    styled("PASS?", 330, gta, outline=(46, 8, 72)).save(os.path.join(OUT, "pass_gta.png"))
    print("dec1 art done")


def chip_badge(label, out, size=420):
    """Chip-shaped badge (same look as ai_chip) with any short label."""
    S = size; img = Image.new("RGBA", (S + 40, S + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    c0, c1 = 70, S - 70
    for k in range(5):
        p = c0 + 25 + k * (c1 - c0 - 50) / 4
        for (x0, y0, x1, y1) in ((p - 9, 20, p + 9, c0), (p - 9, c1, p + 9, S - 20), (20, p - 9, c0, p + 9), (c1, p - 9, S - 20, p + 9)):
            d.rounded_rectangle([x0 + 14, y0 + 14, x1 + 14, y1 + 14], 4, fill=(0, 0, 0, 160))
            d.rounded_rectangle([x0, y0, x1, y1], 4, fill=(255, 200, 80, 255), outline=(14, 10, 30, 255), width=4)
    d.rounded_rectangle([c0 + 16, c0 + 16, c1 + 16, c1 + 16], 34, fill=(0, 0, 0, 170))
    d.rounded_rectangle([c0, c0, c1, c1], 34, fill=(14, 10, 30, 255))
    body = vgrad(c1 - c0 - 24, c1 - c0 - 24, [(0, (90, 220, 255)), (1, (60, 90, 240))])
    m = Image.new("L", body.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, body.width - 1, body.height - 1], 24, fill=255)
    img.paste(body, (c0 + 12, c0 + 12), m)
    fs = int(S * 0.24)
    while fs > 20 and d.textlength(label, font=F(fs)) > (c1 - c0) - 50: fs -= 4      # shrink long labels to fit
    d.text(((c0 + c1) // 2, (c0 + c1) // 2), label, font=F(fs), fill=(14, 10, 30, 255), anchor="mm")
    img.save(os.path.join(OUT, out))


if __name__ == "__main__":
    styled("32", 600, [(0, (120, 240, 255)), (1, (90, 90, 255))]).save(os.path.join(OUT, "num_32.png"))
    styled("WAIT", 300, [(0, (255, 110, 140)), (1, (215, 20, 70))]).save(os.path.join(OUT, "wait_red.png"))
    chip_badge("CPU", "cpu_chip.png")
    print("v2 art done")


def verdict_card(rows, out):
    """GTA-style verdict card: dark card, sunset gradient border, rows of (ok?, label) with check / cross badges."""
    W, rh = 900, 210; H = 60 + rh * len(rows)
    img = Image.new("RGBA", (W + 40, H + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([24, 24, W + 24, H + 24], 46, fill=(0, 0, 0, 180))
    border = vgrad(W, H, [(0, (64, 70, 230)), (0.4, (200, 70, 200)), (0.75, (255, 80, 150)), (1, (255, 190, 80))])
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, W - 1, H - 1], 46, fill=255)
    img.paste(border, (0, 0), m)
    d.rounded_rectangle([14, 14, W - 14, H - 14], 36, fill=(20, 10, 34, 255))
    for i, (ok, label) in enumerate(rows):
        cy = 30 + rh * i + rh // 2
        if i: d.line([(60, 30 + rh * i), (W - 60, 30 + rh * i)], fill=(255, 255, 255, 40), width=3)
        c = (40, 210, 110) if ok else (235, 40, 70)
        d.ellipse([60, cy - 70, 200, cy + 70], fill=(14, 10, 30, 255))
        d.ellipse([70, cy - 60, 190, cy + 60], fill=c + (255,))
        if ok: d.line([(98, cy + 2), (122, cy + 28), (166, cy - 26)], fill=(255, 255, 255, 255), width=20, joint="curve")
        else:
            d.line([(104, cy - 26), (156, cy + 26)], fill=(255, 255, 255, 255), width=20)
            d.line([(156, cy - 26), (104, cy + 26)], fill=(255, 255, 255, 255), width=20)
        d.text((240, cy), label, font=F(118), fill=(255, 255, 255, 255), anchor="lm", stroke_width=5, stroke_fill=(14, 10, 30, 255))
    img.rotate(-4, resample=Image.BICUBIC, expand=True).save(os.path.join(OUT, out))


if __name__ == "__main__":
    verdict_card([(True, "8 CORES"), (False, "4 CORES")], "gta_cpu_card.png")
    print("card done")


def tag(text, out, col=(230, 30, 60), W=560, H=300, rot=-6):
    """Simple paper price tag with one big price."""
    img = Image.new("RGBA", (W + 60, H + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    shape = [(110, 20), (W - 10, 20), (W - 10, H - 10), (110, H - 10), (14, H // 2)]
    d.polygon([(x + 18, y + 18) for x, y in shape], fill=(0, 0, 0, 170))
    d.polygon(shape, fill=(14, 10, 30, 255))
    d.polygon([(118, 34), (W - 24, 34), (W - 24, H - 24), (118, H - 24), (34, H // 2)], fill=(250, 244, 230, 255))
    d.ellipse([66, H // 2 - 20, 106, H // 2 + 20], fill=(14, 10, 30, 255))
    d.text(((W + 110) // 2, H // 2 + 6), text, font=F(int(H * 0.52)), fill=col + (255,), anchor="mm", stroke_width=5, stroke_fill=(14, 10, 30, 255))
    img.rotate(rot, resample=Image.BICUBIC, expand=True).save(os.path.join(OUT, out))


def round_badge(text, out, stops, S=300, fs=130):
    img = Image.new("RGBA", (S + 30, S + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.ellipse([22, 22, S + 22, S + 22], fill=(0, 0, 0, 170)); d.ellipse([0, 0, S, S], fill=(14, 10, 30, 255))
    d.ellipse([12, 12, S - 12, S - 12], fill=(255, 255, 255, 255))
    body = vgrad(S - 40, S - 40, stops); m = Image.new("L", body.size, 0); ImageDraw.Draw(m).ellipse([0, 0, body.width - 1, body.height - 1], fill=255)
    img.paste(body, (20, 20), m)
    d.text((S // 2, S // 2 + 4), text, font=F(fs), fill=(255, 255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=(14, 10, 30, 255))
    img.save(os.path.join(OUT, out))


def dlss_grid():
    """3x3 grid; the top-left 2x2 is lit = (2/3)^2 = 44% of the pixels drawn, the rest rebuilt."""
    s, g = 250, 22; W = 3 * s + 2 * g + 60
    img = Image.new("RGBA", (W + 24, W + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([24, 24, W + 24, W + 24], 44, fill=(0, 0, 0, 170)); d.rounded_rectangle([0, 0, W, W], 44, fill=(14, 10, 30, 255))
    for r in range(3):
        for c in range(3):
            x, y = 30 + c * (s + g), 30 + r * (s + g)
            if r < 2 and c < 2:
                t = vgrad(s, s, [(0, (120, 255, 170)), (1, (20, 190, 110))]); m = Image.new("L", (s, s), 0)
                ImageDraw.Draw(m).rounded_rectangle([0, 0, s - 1, s - 1], 26, fill=255); img.paste(t, (x, y), m)
            else:
                d.rounded_rectangle([x, y, x + s, y + s], 26, fill=(36, 32, 60, 255), outline=(120, 120, 170, 255), width=5)
                for k in range(-s, s, 34):   # hatching = pixels the upscaler fills in
                    d.line([(x + max(0, k), y + max(0, -k)), (x + min(s, s + k), y + min(s, s - k))], fill=(90, 90, 140, 255), width=4)
    d.text((30 + s + g // 2, 30 + s + g // 2), "44%", font=F(170), fill=(255, 255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=(14, 10, 30, 255))
    img.save(os.path.join(OUT, "dlss_grid.png"))


def spike_graph():
    """Power trace: steady ~350 W with a 1 ms spike to 528 W, dashed limit line."""
    W, H = 960, 640
    img = Image.new("RGBA", (W + 24, H + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([24, 24, W + 24, H + 24], 44, fill=(0, 0, 0, 170)); d.rounded_rectangle([0, 0, W, H], 44, fill=(14, 10, 30, 255))
    d.rounded_rectangle([14, 14, W - 14, H - 14], 34, outline=(80, 80, 120, 255), width=3)
    y = lambda w: H - 70 - (w - 150) * (H - 170) / (560 - 150)
    for gx in range(80, W - 40, 110): d.line([(gx, 60), (gx, H - 60)], fill=(255, 255, 255, 22), width=2)
    pts = []
    for x in range(60, W - 50, 6):
        base = 350 + 12 * math.sin(x / 23) + 8 * math.sin(x / 7)
        if 560 < x < 620: base = 528 - abs(x - 590) * 2.5
        pts.append((x, y(base)))
    d.line(pts, fill=(80, 230, 255, 255), width=10, joint="curve")
    spike = [p for p in pts if 560 < p[0] < 620]; d.line(spike, fill=(255, 50, 80, 255), width=12, joint="curve")
    for x0 in range(60, W - 60, 46): d.line([(x0, y(450)), (x0 + 24, y(450))], fill=(255, 200, 80, 255), width=6)
    f = F(46)
    d.text((70, y(450) - 34), "PSU", font=f, fill=(255, 200, 80, 255), anchor="lm")
    d.text((80, y(350) + 50), "350 W", font=F(60), fill=(80, 230, 255, 255), anchor="lm", stroke_width=4, stroke_fill=(14, 10, 30, 255))
    d.text((640, y(528) + 4), "528 W", font=F(84), fill=(255, 70, 100, 255), anchor="lm", stroke_width=6, stroke_fill=(14, 10, 30, 255))
    img.save(os.path.join(OUT, "spike_graph.png"))


if __name__ == "__main__":
    tag("$230", "tag_230.png"); tag("$490", "tag_490.png", rot=6)
    round_badge("2×", "badge_2x.png", [(0, (255, 200, 80)), (1, (255, 110, 40))])
    styled("DDR4", 420, [(0, (120, 220, 255)), (1, (30, 110, 255))]).save(os.path.join(OUT, "ddr4_word.png"))
    styled("DDR5", 420, [(0, (140, 255, 180)), (1, (20, 190, 110))]).save(os.path.join(OUT, "ddr5_word.png"))
    dlss_grid(); spike_graph()
    styled("⅔ × ⅔", 300, [(0, (140, 255, 180)), (1, (20, 170, 255))]).save(os.path.join(OUT, "two_thirds.png"))
    styled("TRIPPED", 260, [(0, (255, 110, 140)), (1, (215, 20, 70))]).save(os.path.join(OUT, "tripped.png"))
    print("dec2 art done")


def hud_fps():
    """FPS-counter HUD: MENU label, huge red 2000 FPS (an uncapped menu runs at thousands of FPS)."""
    W, H = 900, 560
    img = Image.new("RGBA", (W + 24, H + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([24, 24, W + 24, H + 24], 44, fill=(0, 0, 0, 170))
    d.rounded_rectangle([0, 0, W, H], 44, fill=(14, 10, 30, 255))
    d.rounded_rectangle([14, 14, W - 14, H - 14], 34, outline=(255, 70, 100, 255), width=6)
    d.text((60, 70), "MENU", font=F(64), fill=(160, 160, 200, 255), anchor="lm")
    d.ellipse([W - 110, 48, W - 62, 96], fill=(255, 60, 90, 255))          # red "live" dot
    d.text((W // 2, 300), "2000", font=F(270), fill=(255, 70, 100, 255), anchor="mm", stroke_width=8, stroke_fill=(60, 0, 20, 255))
    d.text((W // 2, 480), "FPS", font=F(96), fill=(255, 255, 255, 255), anchor="mm")
    img.save(os.path.join(OUT, "hud_2000fps.png"))


def sound_waves():
    """Three nested arcs (a whine radiating out), drawn for the right side; flip in Canva for the left."""
    W, H = 360, 560
    img = Image.new("RGBA", (W + 20, H + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    for k, (r, a) in enumerate(((140, 255), (240, 200), (340, 150))):
        box = [-r + 20, H // 2 - r + 10, r + 20, H // 2 + r + 10]
        d.arc([b + 12 for b in box], -50, 50, fill=(0, 0, 0, 150), width=34)
        d.arc(box, -50, 50, fill=(255, 200, 80, a), width=34)
    img.save(os.path.join(OUT, "sound_waves.png"))


def ram_sticks(n, out):
    """n RAM sticks side by side: green PCB, black chips, gold contacts, dark outline + shadow."""
    sw, sh, g = 120, 520, 40
    W = n * sw + (n - 1) * g + 40
    img = Image.new("RGBA", (W + 24, sh + 64), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    for i in range(n):
        x = 20 + i * (sw + g); y = 20
        d.rounded_rectangle([x + 16, y + 16, x + sw + 16, y + sh + 16], 14, fill=(0, 0, 0, 160))
        d.rounded_rectangle([x, y, x + sw, y + sh], 14, fill=(14, 10, 30, 255))
        pcb = vgrad(sw - 16, sh - 16, [(0, (60, 200, 120)), (1, (20, 120, 70))])
        m = Image.new("L", pcb.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, pcb.width - 1, pcb.height - 1], 10, fill=255)
        img.paste(pcb, (x + 8, y + 8), m)
        for c in range(5):
            cy = y + 40 + c * 82
            d.rounded_rectangle([x + 24, cy, x + sw - 24, cy + 60], 6, fill=(25, 25, 30, 255))
        for c in range(9):
            cy = y + 34 + c * 50
            d.rectangle([x + sw - 14, cy, x + sw - 2, cy + 30], fill=(255, 200, 80, 255))
        d.rectangle([x + 8, y + sh // 2 - 14, x + 18, y + sh // 2 + 14], fill=(14, 10, 30, 255))   # key notch
    img.save(os.path.join(OUT, out))


if __name__ == "__main__":
    hud_fps(); sound_waves(); ram_sticks(2, "sticks_2.png"); ram_sticks(4, "sticks_4.png")
    round_badge("CAP IT", "badge_capit.png", [(0, (120, 255, 170)), (1, (20, 170, 110))], S=360, fs=96)
    round_badge("2 > 4", "badge_2gt4.png", [(0, (255, 200, 80)), (1, (255, 110, 40))], S=300, fs=92)
    styled("5600", 330, [(0, (140, 255, 180)), (1, (20, 190, 110))], label="MT/s").save(os.path.join(OUT, "num_5600.png"))
    styled("3600", 330, [(0, (255, 110, 140)), (1, (215, 20, 70))], label="MT/s").save(os.path.join(OUT, "num_3600.png"))
    print("dec3 art done")


if __name__ == "__main__":
    # 26 Intel vs AMD (Dec 7): CPU prices from the video's sources (TechSpot, late 2026)
    styled("INTEL", 400, [(0, (120, 200, 255)), (1, (20, 90, 230))]).save(os.path.join(OUT, "intel_word.png"))
    styled("AMD", 400, [(0, (255, 140, 110)), (1, (220, 40, 40))]).save(os.path.join(OUT, "amd_word.png"))
    tag("$155", "tag_155.png"); tag("$145", "tag_145.png", rot=6)
    round_badge("VS", "badge_vs.png", [(0, (255, 200, 80)), (1, (255, 110, 40))], S=300, fs=130)
    print("dec7 art done")


def psu_row():
    """Three PSU units (450 / 650 / 1000 W): 650 gets a green check and glow, 450 amber (tight), 1000 a red X (overkill)."""
    bw, bh, g = 330, 250, 40
    W = 3 * bw + 2 * g + 60; H = bh + 120
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    specs = [("450 W", (255, 190, 60), None), ("650 W", (60, 230, 120), True), ("1000 W", (255, 60, 80), False)]
    for i, (lab, col, ok) in enumerate(specs):
        x, y = 20 + i * (bw + g), 70
        if ok: d.rounded_rectangle([x - 14, y - 14, x + bw + 14, y + bh + 14], 34, outline=col + (255,), width=10)
        d.rounded_rectangle([x + 16, y + 16, x + bw + 16, y + bh + 16], 26, fill=(0, 0, 0, 170))
        d.rounded_rectangle([x, y, x + bw, y + bh], 26, fill=(14, 10, 30, 255))
        body = vgrad(bw - 20, bh - 20, [(0, (70, 74, 90)), (1, (34, 36, 48))])
        m = Image.new("L", body.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, body.width - 1, body.height - 1], 20, fill=255)
        img.paste(body, (x + 10, y + 10), m)
        cx, cy, r = x + 95, y + bh // 2, 72                      # fan grille
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(20, 20, 28, 255), outline=(150, 150, 170, 255), width=6)
        for k in range(6):
            a = math.radians(k * 60)
            d.line([(cx, cy), (cx + r * 0.85 * math.cos(a), cy + r * 0.85 * math.sin(a))], fill=(150, 150, 170, 255), width=5)
        d.text((x + 245, cy), lab.split()[0], font=F(84 if len(lab) < 6 else 68), fill=col + (255,), anchor="mm", stroke_width=4, stroke_fill=(14, 10, 30, 255))
        d.text((x + 245, cy + 62), "W", font=F(48), fill=(230, 230, 240, 255), anchor="mm")
        if ok is not None:                                          # check / cross badge on the top edge
            bx, by = x + bw - 30, y - 10
            d.ellipse([bx - 52, by - 52, bx + 52, by + 52], fill=(14, 10, 30, 255))
            d.ellipse([bx - 42, by - 42, bx + 42, by + 42], fill=col + (255,))
            if ok: d.line([(bx - 20, by + 2), (bx - 4, by + 20), (bx + 24, by - 18)], fill=(255, 255, 255, 255), width=12, joint="curve")
            else:
                d.line([(bx - 17, by - 17), (bx + 17, by + 17)], fill=(255, 255, 255, 255), width=12)
                d.line([(bx + 17, by - 17), (bx - 17, by + 17)], fill=(255, 255, 255, 255), width=12)
    img.save(os.path.join(OUT, "psu_row.png"))


def watt_gauge(value=380, vmax=1000, out="gauge_380w.png"):
    """Semicircle power gauge 0..vmax with the needle at `value` (the test PC's ~380 W gaming draw)."""
    W, H = 620, 400; cx, cy, R = W // 2, 340, 270
    img = Image.new("RGBA", (W + 20, H + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([20, 20, W + 20, H + 20], 40, fill=(0, 0, 0, 170)); d.rounded_rectangle([0, 0, W, H], 40, fill=(14, 10, 30, 255))
    for k in range(60):                                            # coloured arc green -> amber -> red
        f = k / 60; a0, a1 = 180 + 180 * f, 180 + 180 * (f + 1 / 60) + 0.5
        c = (int(60 + 195 * min(1, f * 2)), int(230 - 170 * max(0, f * 2 - 1)), 90)
        d.arc([cx - R, cy - R, cx + R, cy + R], a0, a1, fill=c + (255,), width=34)
    for v in (0, 250, 500, 750, 1000):
        a = math.radians(180 + 180 * v / vmax)
        d.line([(cx + (R - 50) * math.cos(a), cy + (R - 50) * math.sin(a)), (cx + (R - 24) * math.cos(a), cy + (R - 24) * math.sin(a))], fill=(255, 255, 255, 200), width=5)
    a = math.radians(180 + 180 * value / vmax)
    d.line([(cx, cy), (cx + (R - 40) * math.cos(a), cy + (R - 40) * math.sin(a))], fill=(255, 255, 255, 255), width=14)
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=(255, 255, 255, 255))
    d.text((cx, cy - 95), f"~{value} W", font=F(84), fill=(255, 255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=(14, 10, 30, 255))
    img.save(os.path.join(OUT, out))


if __name__ == "__main__":
    psu_row(); watt_gauge()
    styled("650 W", 330, [(0, (140, 255, 180)), (1, (20, 190, 110))]).save(os.path.join(OUT, "word_650w.png"))
    print("psu art done")
