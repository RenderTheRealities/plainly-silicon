"""Designed long-video covers drawn in code at 2x (2560x1440), same art style as brand/shorts_art.py.

Owner, Dec 12, 2026: "Whatever long video has been uploaded on the channel, can you please make the thumbnail for it?"
Each cover: designed graphics (receipt, chips, verdict card, timeline), at most 3 big words, bottom-right
corner kept clear for YouTube's duration badge, logo stamped top-right afterwards by brand_thumb.py.

Run: python3 brand/long_covers.py  -> writes videos/<slug>/thumbnail_raw.png for each cover below.
"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
from shorts_art import F, vgrad, styled, verdict_card, round_badge, OUT

W, H = 2560, 1440
INK = (14, 10, 30)


def background(top, bottom, glow, gx=0.3, gy=0.45):
    """Dark gradient with a soft colour glow and a faint grid."""
    img = vgrad(W, H, [(0, top), (1, bottom)])
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    r = 900; cx, cy = int(W * gx), int(H * gy)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=glow + (110,))
    img = Image.alpha_composite(img, g.filter(ImageFilter.GaussianBlur(260)))
    grid = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(grid)
    for x in range(0, W, 128): d.line([(x, 0), (x, H)], fill=(255, 255, 255, 14), width=2)
    for y in range(0, H, 128): d.line([(0, y), (W, y)], fill=(255, 255, 255, 14), width=2)
    return Image.alpha_composite(img, grid)


def place(canvas, piece, x, y, w=None):
    if isinstance(piece, str): piece = Image.open(piece).convert("RGBA")
    if w: piece = piece.resize((w, round(piece.height * w / piece.width)), Image.LANCZOS)
    canvas.alpha_composite(piece, (int(x), int(y)))
    return piece.size


def shadowed_box(d, box, r, fill, sh=22, outline=INK, width=10):
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0 + sh, y0 + sh, x1 + sh, y1 + sh], r, fill=(0, 0, 0, 170))
    d.rounded_rectangle(box, r, fill=fill, outline=outline + (255,), width=width)


# ---------- 1. Ethernet vs Wi-Fi: a latency receipt (Wi-Fi is a sliver, distance is most of the 60 ms) ----------
def receipt():
    RW, RH = 1000, 1180
    img = Image.new("RGBA", (RW + 60, RH + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    teeth = [(x, RH - (18 if (x // 40) % 2 else 0)) for x in range(0, RW + 1, 40)]
    paper = [(0, 0), (RW, 0)] + teeth[::-1]
    d.polygon([(x + 26, y + 26) for x, y in paper], fill=(0, 0, 0, 170))
    d.polygon(paper, fill=(250, 246, 236, 255), outline=INK + (255,))
    d.text((RW // 2, 95), "PING RECEIPT", font=F(92), fill=INK + (255,), anchor="mm")
    for y in (170, 900): d.line([(50, y), (RW - 50, y)], fill=(40, 36, 60, 255), width=6)
    rows = [("Wi-Fi", 0.11, (30, 180, 100)), ("Router", 0.05, (90, 140, 230)), ("Your PC", 0.06, (150, 110, 230)),
            ("DISTANCE", 0.78, (225, 30, 60))]
    y = 250
    for lab, frac, col in rows:
        big = lab == "DISTANCE"
        d.text((60, y), lab, font=F(96 if big else 70), fill=(col if big else (40, 36, 60)) + (255,), anchor="lm")
        bw = int((RW - 120) * frac)
        d.rounded_rectangle([60, y + 62, 60 + bw, y + (130 if big else 100)], 14, fill=col + (255,))
        y += 200 if big else 150
    d.text((60, 1000), "TOTAL", font=F(84), fill=INK + (255,), anchor="lm")
    d.text((RW - 60, 1000), "60 ms", font=F(110), fill=(225, 30, 60, 255), anchor="rm")
    return img.rotate(4, resample=Image.BICUBIC, expand=True)


def cable_tag():
    """RJ45 plug with a paper tag reading $15."""
    img = Image.new("RGBA", (900, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.line([(0, 380), (180, 380), (300, 300)], fill=(0, 0, 0, 160), width=60)
    d.line([(0, 360), (180, 360), (280, 280)], fill=(60, 140, 255, 255), width=46, joint="curve")
    shadowed_box(d, (260, 160, 520, 400), 30, (225, 235, 250, 255))
    for k in range(6): d.rectangle([300 + k * 34, 190, 318 + k * 34, 250], fill=(230, 180, 60, 255))
    d.rectangle([340, 400, 440, 450], fill=INK + (255,))
    shape = [(600, 120), (880, 120), (880, 420), (600, 420), (540, 270)]
    d.line([(520, 280), (560, 270)], fill=INK + (255,), width=8)
    d.polygon([(x + 18, y + 18) for x, y in shape], fill=(0, 0, 0, 170)); d.polygon(shape, fill=INK + (255,))
    d.polygon([(608, 134), (866, 134), (866, 406), (608, 406), (556, 270)], fill=(250, 244, 230, 255))
    d.text((740, 276), "$15", font=F(140), fill=(30, 170, 90, 255), anchor="mm", stroke_width=6, stroke_fill=INK + (255,))
    return img.rotate(-6, resample=Image.BICUBIC, expand=True)


def cover_ethernet():
    c = background((10, 22, 40), (6, 10, 22), (40, 120, 255), gx=0.25)
    place(c, receipt(), 90, 70, w=1020)
    word = styled("IT'S DISTANCE", 230, [(0, (255, 130, 150)), (1, (215, 20, 60))])
    place(c, word, 1150, 230, w=1330)
    place(c, cable_tag(), 1240, 560, w=1180)
    return c


# ---------- 2. 8 GB VRAM: memory chip "8 GB?" + verdict card 1080p yes / 1440p no + "-26%" ray-tracing badge ----------
def vram_chip(label="8 GB"):
    S = 1000; img = Image.new("RGBA", (S + 40, 700), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 40, 120, S - 40, 560
    for k in range(14):                                                     # gold pins top and bottom
        px = x0 + 50 + k * (x1 - x0 - 100) / 13
        for (a, b) in ((60, y0), (y1, 620)):
            d.rectangle([px - 12 + 14, a + 14, px + 12 + 14, b + 14], fill=(0, 0, 0, 150))
            d.rectangle([px - 12, a, px + 12, b], fill=(240, 190, 70, 255), outline=INK + (255,), width=4)
    shadowed_box(d, (x0, y0, x1, y1), 40, INK + (255,), sh=26)
    body = vgrad(x1 - x0 - 30, y1 - y0 - 30, [(0, (70, 74, 96)), (1, (30, 32, 46))])
    m = Image.new("L", body.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, body.width - 1, body.height - 1], 30, fill=255)
    img.paste(body, (x0 + 15, y0 + 15), m)
    d.text((x0 + 70, y0 + 60), "GDDR7", font=F(54), fill=(170, 175, 200, 255), anchor="lm")
    word = styled(label, 300, [(0, (255, 220, 120)), (1, (255, 120, 40))])
    img.alpha_composite(word, ((S + 40 - word.width) // 2, (y0 + y1) // 2 - word.height // 2 + 30))
    return img


def cover_vram():
    c = background((26, 12, 40), (10, 6, 20), (255, 120, 40), gx=0.28)
    place(c, vram_chip(), 60, 300, w=1180)
    verdict_card([(True, "1080p"), (False, "1440p")], "vram_card.png")
    place(c, os.path.join(OUT, "vram_card.png"), 1340, 300, w=1050)
    round_badge("-26%", "badge_26.png", [(0, (255, 110, 140)), (1, (215, 20, 70))], S=380, fs=120)
    place(c, os.path.join(OUT, "badge_26.png"), 1400, 930, w=330)
    d = ImageDraw.Draw(c)
    d.text((1760, 1095), "WITH RAY TRACING", font=F(64), fill=(255, 255, 255, 240), anchor="lm", stroke_width=6, stroke_fill=INK + (255,))
    return c


# ---------- 3. Boot: power button + "0 ms" + timeline where RAM training is the long red bar ----------
def power_button():
    S = 760; img = Image.new("RGBA", (S + 60, S + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse([30, 30, S + 30, S + 30], fill=(60, 230, 255, 160))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(40))); d = ImageDraw.Draw(img)
    c, R = S // 2 + 10, S // 2 - 60
    d.ellipse([c - R + 24, c - R + 24, c + R + 24, c + R + 24], fill=(0, 0, 0, 170))
    d.ellipse([c - R, c - R, c + R, c + R], fill=INK + (255,))
    d.ellipse([c - R + 18, c - R + 18, c + R - 18, c + R - 18], fill=(255, 255, 255, 255))
    face = vgrad(2 * R - 72, 2 * R - 72, [(0, (70, 80, 110)), (1, (24, 26, 40))])
    m = Image.new("L", face.size, 0); ImageDraw.Draw(m).ellipse([0, 0, face.width - 1, face.height - 1], fill=255)
    img.paste(face, (c - R + 36, c - R + 36), m)
    r = int(R * 0.5)
    d.arc([c - r, c - r, c + r, c + r], 300, 240, fill=(80, 235, 255, 255), width=40)
    d.line([(c, c - r - 30), (c, c - 10)], fill=(80, 235, 255, 255), width=42)
    return img


def timeline():
    TW, TH = 1560, 400
    img = Image.new("RGBA", (TW + 40, TH + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    shadowed_box(d, (0, 0, TW, TH), 40, (20, 14, 36, 255))
    segs = [("PSU", 0.12, (255, 190, 60)), ("CHIP", 0.1, (150, 110, 240)), ("RAM TRAINING", 0.62, (230, 30, 60)), ("WIN", 0.16, (60, 220, 120))]
    x = 50; y0, y1 = 190, 330
    for lab, frac, col in segs:
        w = int((TW - 100) * frac) - 12
        d.rounded_rectangle([x, y0, x + w, y1], 22, fill=col + (255,), outline=INK + (255,), width=6)
        d.text((x + w // 2, y0 - 70), lab, font=F(84 if lab == "RAM TRAINING" else 62), fill=(255, 255, 255, 255), anchor="mm",
               stroke_width=5, stroke_fill=INK + (255,))
        x += w + 12
    d.text((x - 20, (y0 + y1) // 2), "", font=F(10))
    return img


def cover_boot():
    c = background((12, 20, 36), (6, 8, 18), (40, 200, 255), gx=0.22, gy=0.35)
    place(c, power_button(), 40, 40, w=720)
    place(c, styled("0 ms", 400, [(0, (140, 245, 255)), (1, (40, 150, 255))]), 820, 120, w=1150)
    place(c, timeline(), 70, 820, w=1700)
    return c


# ---------- 4. Motherboard chipsets: tier list (S = B850/B650 ... F = flagships) + $600 = $130 same frames ----------
def tier_list():
    rows = [("S", "B850  B650", (255, 90, 110)), ("A", "B860", (255, 170, 70)), ("B", "X870  Z890", (250, 220, 80)),
            ("C", "A620  H810", (120, 220, 120)), ("F", "X870E", (120, 150, 255))]
    TW, rh = 1180, 196; TH = rh * len(rows) + 20
    img = Image.new("RGBA", (TW + 40, TH + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    shadowed_box(d, (0, 0, TW, TH), 30, (22, 16, 36, 255), sh=24)
    for i, (t, chips, col) in enumerate(rows):
        y = 10 + i * rh
        d.rounded_rectangle([16, y + 8, 210, y + rh - 8], 20, fill=col + (255,), outline=INK + (255,), width=6)
        d.text((113, y + rh // 2), t, font=F(130), fill=INK + (255,), anchor="mm")
        if i: d.line([(230, y), (TW - 20, y)], fill=(255, 255, 255, 40), width=3)
        d.text((260, y + rh // 2), chips, font=F(96), fill=(255, 255, 255, 255), anchor="lm", stroke_width=5, stroke_fill=INK + (255,))
    return img


def cover_motherboard():
    from shorts_art import tag
    c = background((30, 12, 36), (8, 6, 20), (255, 80, 140), gx=0.25)
    place(c, tier_list(), 70, 120, w=1260)
    tag("$600", "tag_600.png", col=(225, 30, 60), W=640, H=320, rot=8)
    tag("$130", "tag_130.png", col=(30, 170, 90), W=640, H=320, rot=-6)
    place(c, os.path.join(OUT, "tag_600.png"), 1440, 120, w=640)
    place(c, os.path.join(OUT, "tag_130.png"), 1440, 560, w=640)
    round_badge("=", "badge_eq.png", [(0, (140, 245, 255)), (1, (40, 150, 255))], S=260, fs=170)
    place(c, os.path.join(OUT, "badge_eq.png"), 2120, 380, w=240)
    word = styled("SAME FPS", 200, [(0, (140, 245, 255)), (1, (40, 150, 255))])
    place(c, word, 1420, 980, w=960)
    return c


# ---------- 5. AIO vs air cooler: face-off, $33 tower vs $125 360 mm AIO, "3-6 °C" gap badge on the seam ----------
def fan(d, cx, cy, r, ring=(150, 150, 170)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(20, 20, 28, 255), outline=ring + (255,), width=8)
    for k in range(7):
        a = math.radians(k * 360 / 7)
        d.pieslice([cx - r + 14, cy - r + 14, cx + r - 14, cy + r - 14], math.degrees(a), math.degrees(a) + 30, fill=(70, 74, 96, 255))
    d.ellipse([cx - r * 0.28, cy - r * 0.28, cx + r * 0.28, cy + r * 0.28], fill=(40, 42, 56, 255), outline=ring + (255,), width=5)


def air_tower():
    TW, TH = 760, 900
    img = Image.new("RGBA", (TW + 40, TH + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    shadowed_box(d, (80, 40, 680, 860), 24, (190, 196, 210, 255), sh=26)
    for y in range(70, 840, 26): d.line([(96, y), (664, y)], fill=(120, 126, 142, 255), width=8)     # fin stack
    for x in (230, 330, 430, 530): d.rounded_rectangle([x - 14, 0, x + 14, 60], 8, fill=(220, 140, 70, 255), outline=INK + (255,), width=4)
    d.rounded_rectangle([40, 170, 720, 730], 40, fill=INK + (255,))                                    # front fan frame
    fan(d, 380, 450, 250)
    return img


def aio_rad():
    RW, RH = 1050, 760
    img = Image.new("RGBA", (RW + 40, RH + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.line([(300, 330), (300, 520), (240, 620)], fill=INK + (255,), width=46); d.line([(420, 330), (420, 540), (470, 640)], fill=INK + (255,), width=46)
    d.line([(300, 330), (300, 520), (240, 620)], fill=(40, 40, 52, 255), width=34); d.line([(420, 330), (420, 540), (470, 640)], fill=(40, 40, 52, 255), width=34)
    shadowed_box(d, (20, 20, RW - 20, 340), 30, (30, 32, 44, 255), sh=24)                             # 360 mm radiator, 3 fans
    for k in range(3): fan(d, 190 + k * 335, 180, 140, ring=(90, 200, 255))
    shadowed_box(d, (190, 560, 530, 760 - 20), 36, (40, 42, 58, 255), sh=20)                          # pump block
    d.ellipse([300, 590, 420, 710], fill=(90, 200, 255, 255), outline=INK + (255,), width=6)
    return img


def cover_cooling():
    from shorts_art import tag
    c = background((14, 18, 34), (6, 8, 18), (255, 140, 60), gx=0.22)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse([1500, 200, 2700, 1400], fill=(60, 160, 255, 110))
    c = Image.alpha_composite(c, glow.filter(ImageFilter.GaussianBlur(240)))
    d = ImageDraw.Draw(c)
    d.line([(1180, 0), (1080, H)], fill=(255, 255, 255, 230), width=14)                               # face-off seam
    place(c, air_tower(), 170, 330, w=760)
    place(c, aio_rad(), 1330, 420, w=1080)
    tag("$33", "tag_33.png", col=(30, 170, 90), W=560, H=300, rot=-8)
    tag("$125", "tag_125.png", col=(225, 30, 60), W=600, H=300, rot=6)
    place(c, os.path.join(OUT, "tag_33.png"), 120, 60, w=560)
    place(c, os.path.join(OUT, "tag_125.png"), 1600, 60, w=600)
    round_badge("3-6°", "badge_36c.png", [(0, (255, 210, 90)), (1, (255, 120, 40))], S=420, fs=130)
    place(c, os.path.join(OUT, "badge_36c.png"), 900, 470, w=420)
    return c


# ---------- 6. SSD steals GPU lanes: x16 lane bar with half the lanes cut + M.2 stick + "-1%" badge ----------
def lane_bar():
    """GPU slot drawn as 16 lanes: 8 lit green, 8 cut red, x16 crossed out -> x8."""
    BW, BH = 1500, 560
    img = Image.new("RGBA", (BW + 40, BH + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    shadowed_box(d, (0, 0, BW, BH), 40, (24, 28, 44, 255), sh=26)
    d.text((60, 85), "GPU SLOT", font=F(70), fill=(190, 200, 225, 255), anchor="lm")
    lw = (BW - 120) / 16
    for k in range(16):
        x0 = 60 + k * lw + 8; x1 = 60 + (k + 1) * lw - 8
        lit = k < 8
        col = (40, 220, 120) if lit else (90, 30, 44)
        d.rounded_rectangle([x0, 170, x1, 430], 12, fill=col + (255,), outline=INK + (255,), width=5)
    d.line([(60 + 8 * lw + 20, 150), (BW - 60, 450)], fill=(235, 40, 70, 255), width=22)
    d.line([(60 + 8 * lw + 20, 450), (BW - 60, 150)], fill=(235, 40, 70, 255), width=22)
    d.text((60, 500), "x16", font=F(80), fill=(150, 150, 170, 255), anchor="lm")
    d.line([(55, 500), (205, 500)], fill=(235, 40, 70, 255), width=12)
    d.text((240, 500), "x8", font=F(96), fill=(40, 220, 120, 255), anchor="lm", stroke_width=5, stroke_fill=INK + (255,))
    return img


def m2_stick():
    img = Image.new("RGBA", (1100, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    shadowed_box(d, (20, 40, 1040, 240), 18, (20, 90, 60, 255), sh=20)
    for k in range(3): d.rounded_rectangle([110 + k * 270, 80, 330 + k * 270, 200], 10, fill=(30, 30, 40, 255))
    for k in range(10): d.rectangle([1040, 70 + k * 16, 1080, 80 + k * 16], fill=(240, 190, 70, 255))
    d.text((220, 140), "M.2", font=F(80), fill=(255, 255, 255, 255), anchor="mm")
    d.text((490, 140), "SSD", font=F(80), fill=(255, 255, 255, 255), anchor="mm")
    return img.rotate(8, resample=Image.BICUBIC, expand=True)


def cover_pcie():
    c = background((8, 24, 30), (4, 10, 16), (40, 220, 160), gx=0.3)
    word = styled("HALF LANES", 230, [(0, (120, 255, 190)), (1, (30, 190, 110))])
    place(c, word, 90, 90, w=1500)
    place(c, lane_bar(), 90, 470, w=1700)
    place(c, m2_stick(), 1560, 250, w=860)
    round_badge("-1%", "badge_1pct.png", [(0, (255, 210, 90)), (1, (255, 120, 40))], S=420, fs=140)
    place(c, os.path.join(OUT, "badge_1pct.png"), 1880, 560, w=460)
    d = ImageDraw.Draw(c)
    d.text((2110, 1070), "IN GAMES", font=F(70), fill=(255, 255, 255, 240), anchor="mm", stroke_width=6, stroke_fill=INK + (255,))
    return c


# ---------- 7. Do you need a graphics card: face-off, $186 8600G alone vs $371 7500F + used RX 6600 ----------
def gpu_card():
    GW, GH = 1000, 470
    img = Image.new("RGBA", (GW + 40, GH + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rectangle([60, GH - 40, 520, GH + 10], fill=(240, 190, 70, 255), outline=INK + (255,), width=5)   # PCIe fingers
    for k in range(18): d.line([(80 + k * 24, GH - 30), (80 + k * 24, GH)], fill=(190, 140, 40, 255), width=6)
    shadowed_box(d, (20, 20, GW - 20, GH - 40), 36, (40, 44, 60, 255), sh=24)
    for cx in (270, 730): fan(d, cx, (GH - 20) // 2, 170, ring=(255, 110, 120))
    return img


def cover_gpu_needed():
    from shorts_art import tag, chip_badge
    c = background((22, 12, 36), (8, 6, 18), (60, 200, 255), gx=0.22)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse([1500, 200, 2700, 1400], fill=(255, 70, 110, 100))
    c = Image.alpha_composite(c, glow.filter(ImageFilter.GaussianBlur(240)))
    d = ImageDraw.Draw(c)
    d.line([(1120, 0), (1020, H)], fill=(255, 255, 255, 230), width=14)                               # face-off seam
    word = styled("CHIP ONLY", 200, [(0, (140, 240, 255)), (1, (60, 140, 255))])
    place(c, word, 70, 70, w=960)
    chip_badge("8600G", "chip_8600g.png", size=520)
    place(c, os.path.join(OUT, "chip_8600g.png"), 200, 420, w=600)
    tag("$186", "tag_186.png", col=(30, 170, 90), W=560, H=300, rot=-8)
    place(c, os.path.join(OUT, "tag_186.png"), 140, 1040, w=520)
    chip_badge("7500F", "chip_7500f.png", size=520)
    place(c, os.path.join(OUT, "chip_7500f.png"), 1260, 120, w=420)
    d.text((1760, 330), "+", font=F(220), fill=(255, 255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=INK + (255,))
    place(c, gpu_card(), 1340, 560, w=1060)
    tag("$371", "tag_371.png", col=(225, 30, 60), W=600, H=300, rot=6)
    place(c, os.path.join(OUT, "tag_371.png"), 1820, 200, w=520)
    return c


# ---------- 8. HDMI vs DisplayPort: same 1440p monitor, HDMI plug 144 Hz (red) vs DisplayPort plug 180 Hz (green) ----------
def plug(kind, col):
    """Cable plug seen face-on: HDMI is a trapezoid, DisplayPort has one cut corner."""
    PW, PH = 760, 900
    img = Image.new("RGBA", (PW + 40, PH + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.line([(PW // 2, PH - 260), (PW // 2, PH + 20)], fill=INK + (255,), width=150)             # cable
    d.line([(PW // 2, PH - 260), (PW // 2, PH + 20)], fill=(50, 52, 66, 255), width=124)
    shadowed_box(d, (120, 300, PW - 120, PH - 230), 40, (48, 50, 66, 255), sh=24)               # boot
    if kind == "hdmi":
        shell = [(70, 40), (PW - 70, 40), (PW - 70, 200), (PW - 150, 300), (150, 300), (70, 200)]
    else:
        shell = [(70, 40), (PW - 70, 40), (PW - 70, 300), (190, 300), (70, 180)]
    d.polygon([(x + 22, y + 22) for x, y in shell], fill=(0, 0, 0, 170))
    d.polygon(shell, fill=(200, 205, 220, 255), outline=INK + (255,))
    inner = [(x + (18 if x < PW / 2 else -18), y + (18 if y < 150 else -18)) for x, y in shell]
    d.polygon(inner, fill=(30, 30, 40, 255))
    for k in range(10): d.rectangle([140 + k * 50, 120, 166 + k * 50, 200], fill=(240, 190, 70, 255))
    d.text((PW // 2, 470), "HDMI" if kind == "hdmi" else "DP", font=F(140), fill=col + (255,), anchor="mm", stroke_width=6, stroke_fill=INK + (255,))
    return img


def cover_hdmi_dp():
    c = background((30, 10, 24), (10, 6, 16), (255, 60, 90), gx=0.2)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse([1400, 100, 2700, 1400], fill=(40, 220, 130, 100))
    c = Image.alpha_composite(c, glow.filter(ImageFilter.GaussianBlur(240)))
    d = ImageDraw.Draw(c)
    d.line([(1330, 0), (1230, H)], fill=(255, 255, 255, 230), width=14)                           # face-off seam
    word = styled("SAME SCREEN", 170, [(0, (255, 255, 255)), (1, (200, 205, 230))])
    place(c, word, 560, 40, w=1440)
    place(c, plug("hdmi", (255, 120, 140)), 80, 340, w=640)
    place(c, styled("144", 300, [(0, (255, 130, 150)), (1, (215, 20, 60))], label="Hz"), 700, 640, w=520)
    place(c, plug("dp", (120, 255, 170)), 1380, 340, w=640)
    place(c, styled("180", 300, [(0, (140, 255, 190)), (1, (30, 190, 100))], label="Hz"), 1980, 400, w=540)
    return c


# ---------- 9. Is 16 GB enough: face-off, 16 GB kit you already own (green) vs 32 GB DDR5 kit at $439 (red tag) ----------
def cover_16gb():
    from shorts_art import tag, ram_sticks
    c = background((10, 26, 22), (6, 10, 12), (40, 220, 130), gx=0.2)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse([1450, 150, 2700, 1400], fill=(255, 60, 90, 95))
    c = Image.alpha_composite(c, glow.filter(ImageFilter.GaussianBlur(240)))
    d = ImageDraw.Draw(c)
    d.line([(1290, 0), (1190, H)], fill=(255, 255, 255, 230), width=14)                           # face-off seam
    place(c, styled("BUY NOTHING", 190, [(0, (140, 255, 190)), (1, (30, 190, 100))]), 60, 60, w=1110)
    ram_sticks(2, "sticks_2.png")
    sticks = Image.open(os.path.join(OUT, "sticks_2.png")).convert("RGBA").rotate(90, expand=True)
    place(c, sticks, 70, 420, w=780)
    place(c, styled("16", 360, [(0, (140, 255, 190)), (1, (30, 190, 100))], label="GB"), 840, 380, w=370)
    place(c, sticks, 1330, 620, w=780)
    place(c, styled("32", 360, [(0, (255, 130, 150)), (1, (215, 20, 60))], label="GB"), 2110, 560, w=370)
    tag("$439", "tag_439.png", col=(225, 30, 60), W=600, H=300, rot=6)
    place(c, os.path.join(OUT, "tag_439.png"), 1400, 180, w=640)
    return c


COVERS = {"33-16gb-ram-enough-2027": cover_16gb, "19-hdmi-vs-displayport": cover_hdmi_dp, "18-integrated-vs-dedicated-graphics": cover_gpu_needed, "17-pcie-lanes-explained": cover_pcie, "15-air-vs-liquid-cooling": cover_cooling, "14-motherboard-chipsets-explained": cover_motherboard,
"20-ethernet-vs-wifi-gaming": cover_ethernet, "28-is-8gb-vram-enough": cover_vram, "13-boot-process": cover_boot}

if __name__ == "__main__":
    for slug, fn in COVERS.items():
        if len(sys.argv) > 1 and slug not in sys.argv[1:]: continue
        os.makedirs(os.path.join(ROOT, "videos", slug), exist_ok=True)
        fn().convert("RGB").save(os.path.join(ROOT, "videos", slug, "thumbnail_raw.png"))
        print("wrote", slug)
