import math
import os
import random
import struct
import zlib

W = 1024
H = 1024
rng = random.Random(20261225)
pixels = bytearray(W * H * 3)


def blend(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            pixels[i], pixels[i + 1], pixels[i + 2] = color
        else:
            pixels[i] = int(pixels[i] * (1 - alpha) + color[0] * alpha)
            pixels[i + 1] = int(pixels[i + 1] * (1 - alpha) + color[1] * alpha)
            pixels[i + 2] = int(pixels[i + 2] * (1 - alpha) + color[2] * alpha)


def rect(x0, y0, x1, y1, color, alpha=1.0):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            blend(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                blend(x, y, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha)


def line(x0, y0, x1, y1, color, thick=3, alpha=1.0):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        t = s / steps
        circle(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t),
               thick, color, alpha)


def gradient_wall():
    top = (58, 34, 44)
    bottom = (96, 52, 40)
    for y in range(H):
        t = y / H
        color = tuple(int(top[i] + (bottom[i] - top[i]) * t)
                      for i in range(3))
        rect(0, y, W, y + 1, color)


def floorboards():
    rect(0, 820, W, H, (74, 44, 30))
    for x in range(0, W, 128):
        line(x, 820, x - 60, H, (52, 30, 20), 3)
    for y in range(850, H, 42):
        line(0, y, W, y, (88, 54, 36), 2, 0.6)


def snowy_window():
    rect(56, 90, 330, 430, (38, 26, 30))
    rect(72, 106, 314, 414, (24, 38, 72))
    ellipse(250, 160, 34, 34, (238, 240, 220))
    ellipse(238, 150, 30, 30, (24, 38, 72))
    for _ in range(260):
        x = rng.randint(76, 310)
        y = rng.randint(110, 410)
        circle(x, y, rng.randint(1, 3), (240, 244, 255), 0.9)
    rect(72, 360, 314, 414, (226, 232, 244))
    ellipse(150, 368, 90, 26, (238, 242, 250))
    ellipse(262, 374, 70, 22, (232, 238, 248))
    line(193, 106, 193, 414, (38, 26, 30), 7)
    line(72, 260, 314, 260, (38, 26, 30), 7)
    rect(48, 424, 338, 442, (92, 58, 38))
    for x in range(70, 330, 26):
        ellipse(x, 420, 15, 9, (244, 248, 252))


def oven():
    rect(700, 330, 980, 800, (66, 40, 36))
    rect(700, 330, 980, 368, (88, 54, 44))
    for y in range(380, 800, 56):
        line(700, y, 980, y, (50, 30, 28), 3, 0.7)
    for x in range(756, 980, 56):
        line(x, 368, x, 800, (50, 30, 28), 2, 0.5)
    rect(748, 430, 932, 660, (30, 18, 16))
    for r in range(120, 10, -8):
        t = 1 - r / 120
        glow = (int(120 + 135 * t), int(50 + 110 * t), int(18 + 40 * t))
        ellipse(840, 560, r, int(r * 0.72), glow, 0.55)
    for fx in range(770, 920, 22):
        fh = rng.randint(46, 96)
        ellipse(fx, 640 - fh // 2, 11, fh // 2, (255, 140, 40), 0.85)
        ellipse(fx, 648 - fh // 3, 6, fh // 3, (255, 205, 90), 0.9)
    rect(748, 648, 932, 660, (20, 12, 10))
    rect(730, 408, 950, 430, (110, 70, 48))
    circle(840, 700, 16, (180, 150, 90))
    circle(840, 700, 9, (120, 92, 50))
    rect(796, 262, 884, 332, (80, 50, 42))
    for _ in range(40):
        x = 840 + rng.randint(-46, 46)
        y = rng.randint(120, 260)
        circle(x, y, rng.randint(6, 20), (210, 205, 205), 0.10)


def shelves():
    for sy in (150, 252):
        rect(392, sy + 74, 676, sy + 90, (96, 60, 38))
        line(392, sy + 90, 676, sy + 90, (60, 36, 22), 3)
        for jx in range(412, 660, 62):
            jar = rng.choice([(176, 84, 60), (96, 140, 92),
                              (196, 150, 84), (140, 92, 128)])
            rect(jx, sy + 18, jx + 42, sy + 74, jar)
            rect(jx - 3, sy + 8, jx + 45, sy + 20, (70, 44, 30))
            rect(jx + 6, sy + 34, jx + 36, sy + 58, (240, 228, 196))
            circle(jx + 21, sy + 46, 7, (172, 60, 52))


def garland_and_lights():
    bulb_colors = [(255, 90, 80), (255, 200, 90), (120, 220, 150),
                   (110, 180, 255), (255, 150, 200)]
    for row, base_y in enumerate((64, 118)):
        for x in range(0, W, 8):
            y = int(base_y + 34 * math.sin(x / W * math.pi * 3 + row))
            circle(x, y, 3, (36, 70, 44))
        for x in range(28, W, 64):
            y = int(base_y + 34 * math.sin(x / W * math.pi * 3 + row))
            color = bulb_colors[(x // 64 + row) % len(bulb_colors)]
            for r in range(26, 4, -6):
                circle(x, y + 16, r, color, 0.10)
            circle(x, y + 16, 8, color)
            circle(x - 2, y + 13, 3, (255, 255, 240))
    for x in range(20, W, 46):
        ellipse(x, 96 + (x % 3) * 8, 13, 7, (44, 96, 56))
        circle(x + 12, 104 + (x % 3) * 8, 5, (198, 52, 52))


def counter():
    rect(90, 640, 934, 676, (122, 78, 48))
    rect(90, 640, 934, 652, (150, 100, 62))
    rect(110, 676, 914, 850, (92, 56, 38))
    for x in range(150, 900, 150):
        rect(x, 700, x + 110, 826, (78, 46, 30))
        rect(x + 8, 708, x + 102, 818, (86, 52, 34))
    for _ in range(500):
        x = rng.randint(100, 924)
        y = rng.randint(642, 672)
        circle(x, y, rng.randint(1, 4), (248, 244, 234), 0.75)


def treats_on_counter():
    for cx, cy in ((210, 622), (300, 630), (760, 624), (852, 632)):
        ellipse(cx, cy + 14, 62, 13, (214, 200, 180))
        for dx in (-34, 0, 34):
            ellipse(cx + dx, cy, 24, 17, (196, 128, 70))
            ellipse(cx + dx, cy - 6, 15, 9, (222, 158, 92))
            for _ in range(7):
                circle(cx + dx + rng.randint(-13, 13),
                       cy + rng.randint(-9, 6), 3, (92, 52, 30))
    ellipse(150, 600, 40, 46, (168, 96, 58))
    ellipse(150, 578, 30, 20, (196, 128, 78))
    for dx, dy in ((-16, -8), (0, -16), (16, -8), (0, 4)):
        circle(150 + dx, 596 + dy, 6, (240, 230, 210))
    line(150, 560, 150, 540, (90, 60, 40), 4)
    ellipse(906, 596, 34, 52, (150, 44, 48))
    rect(884, 540, 928, 556, (196, 158, 84))
    circle(906, 586, 17, (244, 238, 224))
    circle(906, 586, 9, (198, 52, 52))


def rolling_pin_and_bowl():
    ellipse(648, 622, 56, 30, (150, 150, 160))
    ellipse(648, 612, 56, 20, (226, 220, 208))
    ellipse(648, 610, 40, 13, (244, 238, 226))
    line(690, 596, 736, 566, (120, 120, 130), 6)
    line(330, 636, 470, 636, (206, 164, 112), 15)
    line(306, 636, 332, 636, (160, 116, 72), 9)
    line(468, 636, 494, 636, (160, 116, 72), 9)
    ellipse(400, 648, 96, 15, (246, 240, 228), 0.9)


def cat_baker():
    cx, cy = 512, 520
    ellipse(cx + 128, cy + 96, 30, 88, (232, 138, 62))
    for i in range(5):
        line(cx + 112, cy + 40 + i * 30, cx + 146, cy + 52 + i * 30,
             (196, 104, 44), 7)
    ellipse(cx, cy + 96, 118, 104, (238, 150, 74))
    ellipse(cx, cy + 118, 76, 80, (250, 232, 208))
    rect(cx - 84, cy + 34, cx + 84, cy + 196, (246, 242, 234))
    rect(cx - 84, cy + 34, cx + 84, cy + 52, (198, 52, 52))
    line(cx - 84, cy + 52, cx - 118, cy - 6, (246, 242, 234), 10)
    line(cx + 84, cy + 52, cx + 118, cy - 6, (246, 242, 234), 10)
    circle(cx, cy + 96, 15, (198, 52, 52))
    circle(cx, cy + 96, 7, (244, 220, 170))
    ellipse(cx - 128, cy + 118, 34, 58, (232, 138, 62))
    ellipse(cx + 128, cy + 118, 34, 58, (232, 138, 62))
    circle(cx - 132, cy + 172, 26, (250, 232, 208))
    circle(cx + 132, cy + 172, 26, (250, 232, 208))
    for px in (-140, -132, -124, 124, 132, 140):
        line(cx + px, cy + 160, cx + px, cy + 180, (210, 180, 150), 3)
    ellipse(cx, cy - 44, 104, 92, (242, 158, 80))
    for sx in (-1, 1):
        for y in range(cy - 168, cy - 84):
            t = (y - (cy - 168)) / 84
            half = int(44 * t)
            rect(cx + sx * 62 - half, y, cx + sx * 62 + half, y + 1,
                 (238, 150, 74))
        for y in range(cy - 150, cy - 96):
            t = (y - (cy - 150)) / 54
            half = int(26 * t)
            rect(cx + sx * 62 - half, y, cx + sx * 62 + half, y + 1,
                 (246, 178, 168))
    for i, dx in enumerate((-52, -26, 0, 26, 52)):
        line(cx + dx, cy - 128, cx + dx, cy - 102, (204, 112, 48), 8)
    for sx in (-1, 1):
        ellipse(cx + sx * 42, cy - 52, 17, 23, (44, 84, 52))
        ellipse(cx + sx * 42, cy - 52, 7, 17, (18, 24, 18))
        circle(cx + sx * 36, cy - 62, 5, (255, 255, 250))
        line(cx + sx * 66, cy - 30, cx + sx * 128, cy - 44,
             (250, 244, 232), 3, 0.9)
        line(cx + sx * 68, cy - 16, cx + sx * 130, cy - 14,
             (250, 244, 232), 3, 0.9)
        line(cx + sx * 66, cy - 2, cx + sx * 124, cy + 12,
             (250, 244, 232), 3, 0.9)
        ellipse(cx + sx * 72, cy - 8, 20, 12, (246, 168, 148), 0.65)
    ellipse(cx, cy - 18, 12, 8, (214, 104, 112))
    line(cx, cy - 12, cx, cy - 2, (160, 80, 70), 3)
    line(cx, cy - 2, cx - 16, cy + 6, (160, 80, 70), 3)
    line(cx, cy - 2, cx + 16, cy + 6, (160, 80, 70), 3)
    ellipse(cx, cy - 140, 88, 34, (250, 248, 244))
    ellipse(cx - 56, cy - 168, 44, 40, (250, 248, 244))
    ellipse(cx + 56, cy - 168, 44, 40, (250, 248, 244))
    ellipse(cx, cy - 186, 52, 46, (252, 250, 246))
    rect(cx - 88, cy - 142, cx + 88, cy - 116, (238, 234, 226))
    line(cx - 88, cy - 116, cx + 88, cy - 116, (206, 198, 186), 4)
    circle(cx + 64, cy - 196, 13, (198, 52, 52))
    ellipse(cx + 82, cy - 182, 16, 8, (52, 120, 66))
    for _ in range(160):
        x = cx + rng.randint(-110, 110)
        y = cy + rng.randint(-120, 190)
        circle(x, y, rng.randint(1, 3), (252, 250, 244), 0.55)


def flour_pawprints():
    for i in range(6):
        x = 190 + i * 118
        y = 884 + (i % 2) * 44
        ellipse(x, y, 17, 13, (246, 240, 228), 0.8)
        for dx in (-18, -6, 6, 18):
            circle(x + dx, y - 18, 6, (246, 240, 228), 0.8)


def warm_vignette_and_grain():
    for y in range(H):
        for x in range(0, W, 4):
            d = math.hypot(x - 512, y - 500) / 760
            if d > 0.62:
                blend(x, y, (26, 14, 18), min(0.42, (d - 0.62) * 0.8))
                blend(x + 1, y, (26, 14, 18), min(0.42, (d - 0.62) * 0.8))
                blend(x + 2, y, (26, 14, 18), min(0.42, (d - 0.62) * 0.8))
                blend(x + 3, y, (26, 14, 18), min(0.42, (d - 0.62) * 0.8))
    for _ in range(52000):
        x = rng.randint(0, W - 1)
        y = rng.randint(0, H - 1)
        tone = rng.choice([(255, 240, 220), (30, 18, 16), (255, 200, 140)])
        blend(x, y, tone, 0.13)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw.extend(pixels[y * stride:(y + 1) * stride])

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as handle:
        handle.write(png)
    os.chmod(path, 0o644)


def main():
    gradient_wall()
    snowy_window()
    shelves()
    oven()
    cat_baker()
    counter()
    treats_on_counter()
    rolling_pin_and_bowl()
    garland_and_lights()
    floorboards()
    flour_pawprints()
    warm_vignette_and_grain()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    write_png(target)
    print(target)


if __name__ == "__main__":
    main()
