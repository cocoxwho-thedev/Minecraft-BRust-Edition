"""REA / BRust Edition - rebuild the Minecraft title logo.

Original logo extracted from the APK is 851x146 (transparent).
We upscale it 3x, add headroom on top for Ferris the Rust crab
sitting/riding on the letters, composite the crab, and add a
'BRust Edition' subtitle underneath in a Minecraft font that
preserves case (Minecraft Seven Pixel Perfect Bold, from the APK;
Minecraft Ten is all-caps only and would render 'BRUST').
Output aspect drives the height patch in the JS bundle (56rem width).
"""
import glob, os, zipfile
from PIL import Image, ImageDraw, ImageFont
from paths import WORK, ARM64_APK

EXTRACTED = WORK / "extracted"
SRC = EXTRACTED / "minecraft-logo-c907bcc6d2cfac6f58fa.png"
FONT_GLOB = str(EXTRACTED / "Minecraft-Seven-Pixel-Perfect-Bold*.ttf")
OUT = WORK / "patched" / "minecraft-logo-c907bcc6d2cfac6f58fa.png"
LOGO_ENTRY = "assets/assets/gui/dist/hbui/assets/minecraft-logo-c907bcc6d2cfac6f58fa.png"


def ensure_extracted():
    """Extract logo + subtitle font from the source APK if not already present (fresh CI checkout)."""
    EXTRACTED.mkdir(parents=True, exist_ok=True)
    (WORK / "patched").mkdir(parents=True, exist_ok=True)
    if SRC.exists() and glob.glob(FONT_GLOB):
        return
    print(f"extracting logo/font from {ARM64_APK}")
    z = zipfile.ZipFile(ARM64_APK)
    if not SRC.exists():
        SRC.write_bytes(z.read(LOGO_ENTRY))
    if not glob.glob(FONT_GLOB):
        for n in z.namelist():
            if "hbui/fonts/Minecraft-Seven-Pixel-Perfect-Bold" in n:
                (EXTRACTED / os.path.basename(n)).write_bytes(z.read(n))
                break

SCALE = 3
TOP = 240        # px at 3x scale reserved above the letters for the crab
BOTTOM = 215     # px below the letters for the subtitle


def draw_crab(w=920, h=730):
    """Flat-design Ferris-style crab, front facing, claws raised. RGBA layer."""
    S = 3  # supersample
    img = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def P(x, y):
        return (x * S, y * S)

    def ellipse(box, fill, outline=None, width=1):
        d.ellipse([box[0] * S, box[1] * S, box[2] * S, box[3] * S],
                  fill=fill, outline=outline, width=max(1, width * S))

    def polyline(points, fill, width):
        d.line([P(x, y) for x, y in points], fill=fill, width=width * S, joint="curve")
        r = width / 2
        for x, y in points:
            d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=fill)

    OUTLINE = (110, 32, 8, 255)
    MAIN = (232, 84, 32, 255)
    DARK = (185, 52, 18, 255)
    LIGHT = (248, 150, 88, 255)
    BELLY = (251, 190, 138, 255)

    cx = w / 2

    # arms up to claws (behind body)
    for side in (-1, 1):
        polyline([(cx + side * 205, 355), (cx + side * 290, 265), (cx + side * 322, 210)], DARK, 48)

    # eye stalks (behind body top)
    for side in (-1, 1):
        polyline([(cx + side * 85, 270), (cx + side * 102, 185)], DARK, 40)

    # claws: two stacked fingers, wedge mouth erased between them (opens outwards)
    for side in (-1, 1):
        ccx, ccy = cx + side * 330, 145
        ellipse([ccx - 108, ccy - 102, ccx + 102, ccy + 18], MAIN, OUTLINE, 7)   # upper finger
        ellipse([ccx - 96, ccy + 2, ccx + 108, ccy + 102], MAIN, OUTLINE, 7)     # lower finger
        # erase V wedge: apex near claw centre, opening to the outer side
        apex = P(ccx - side * 10, ccy + 6)
        o1 = P(ccx + side * 165, ccy - 78)
        o2 = P(ccx + side * 165, ccy + 38)
        d.polygon([apex, o1, o2], fill=(0, 0, 0, 0))
        # outline the cut edges
        d.line([apex, o1], fill=OUTLINE, width=6 * S)
        d.line([apex, o2], fill=OUTLINE, width=6 * S)
        # highlight on upper finger, away from the mouth
        ellipse([ccx - 62, ccy - 76, ccx + 30, ccy - 28], LIGHT, None, 1)

    # body
    ellipse([cx - 285, 235, cx + 285, 550], MAIN, OUTLINE, 8)
    ellipse([cx - 160, 405, cx + 160, 542], BELLY, None, 1)          # belly
    ellipse([cx - 175, 258, cx - 15, 335], LIGHT, None, 1)           # top-left sheen

    # legs in FRONT of body bottom edge: fanned, tips below the body = gripping
    for side in (-1, 1):
        legs = [
            [(cx + side * 258, 415), (cx + side * 338, 455), (cx + side * 352, 540), (cx + side * 318, 605)],
            [(cx + side * 242, 478), (cx + side * 312, 528), (cx + side * 302, 612), (cx + side * 262, 660)],
            [(cx + side * 192, 520), (cx + side * 238, 585), (cx + side * 208, 655), (cx + side * 168, 692)],
        ]
        for pts in legs:
            polyline(pts, DARK, 38)

    # cheeks
    for side in (-1, 1):
        ellipse([cx + side * 155 - 40, 420, cx + side * 155 + 40, 462], (244, 114, 90, 255), None, 1)

    # eyes
    for side in (-1, 1):
        ex, ey = cx + side * 102, 152
        ellipse([ex - 50, ey - 50, ex + 50, ey + 50], (255, 255, 255, 255), OUTLINE, 6)
        look = 9 * side
        ellipse([ex - 23 + look, ey - 25, ex + 25 + look, ey + 23], (25, 18, 16, 255), None, 1)
        ellipse([ex - 11 + look, ey - 15, ex + 2 + look, ey - 2], (255, 255, 255, 255), None, 1)

    # smile: manual parabola polyline (reliable in PIL)
    pts = []
    for i in range(21):
        t = -1 + i * 0.1
        pts.append(P(cx + t * 68, 438 + 42 * (1 - t * t)))
    d.line(pts, fill=OUTLINE, width=9 * S, joint="curve")

    return img.resize((w, h), Image.LANCZOS)


def main():
    ensure_extracted()
    font_path = glob.glob(FONT_GLOB)[0]
    print("font:", font_path)
    logo = Image.open(SRC).convert("RGBA")
    ow, oh = logo.size
    W, H = ow * SCALE, oh * SCALE
    logo_big = logo.resize((W, H), Image.LANCZOS)

    canvas = Image.new("RGBA", (W, TOP + H + BOTTOM), (0, 0, 0, 0))
    canvas.alpha_composite(logo_big, (0, TOP))

    # ---- crab riding the top-right of the letters (over F/T) ----
    crab = draw_crab()
    target_w = int(W * 0.21)
    target_h = int(crab.height * target_w / crab.width)
    crab = crab.resize((target_w, target_h), Image.LANCZOS)
    crab_cx = int(W * 0.815)
    bbox = crab.getbbox()
    crab_x = crab_cx - (bbox[0] + bbox[2]) // 2
    crab_y = (TOP + 165) - bbox[3]   # feet grip 165px (3x) down the letter tops
    if crab_y < 0:
        crab_y = 0
    canvas.alpha_composite(crab, (crab_x, crab_y))

    # ---- subtitle: BRust Edition (case-preserving font) ----
    draw = ImageDraw.Draw(canvas)
    text1, text2 = "BRust", " Edition"
    font_size = 200
    font = ImageFont.truetype(font_path, font_size)
    while True:
        b1 = draw.textbbox((0, 0), text1, font=font, stroke_width=8)
        b2 = draw.textbbox((0, 0), text2, font=font, stroke_width=8)
        total_w = (b1[2] - b1[0]) + (b2[2] - b2[0])
        if total_w <= W * 0.60 or font_size <= 40:
            break
        font_size -= 6
        font = ImageFont.truetype(font_path, font_size)

    stroke = 9
    b1 = draw.textbbox((0, 0), text1, font=font, stroke_width=stroke)
    b2 = draw.textbbox((0, 0), text2, font=font, stroke_width=stroke)
    w1 = b1[2] - b1[0]
    w2 = b2[2] - b2[0]
    x = (W - (w1 + w2)) // 2 - b1[0]
    y_base = TOP + H + 22 - b1[1]

    draw.text((x + 7, y_base + 8), text1, font=font, fill=(0, 0, 0, 170),
              stroke_width=stroke, stroke_fill=(0, 0, 0, 170))
    draw.text((x + w1 + 7, y_base + 8), text2, font=font, fill=(0, 0, 0, 170),
              stroke_width=stroke, stroke_fill=(0, 0, 0, 170))
    draw.text((x, y_base), text1, font=font, fill=(245, 109, 33, 255),
              stroke_width=stroke, stroke_fill=(38, 12, 4, 255))
    draw.text((x + w1, y_base), text2, font=font, fill=(245, 245, 245, 255),
              stroke_width=stroke, stroke_fill=(24, 24, 24, 255))

    canvas.save(OUT)
    ratio = canvas.width / canvas.height
    print(f"saved {OUT}")
    print(f"size={canvas.size} aspect={ratio:.4f}")
    print(f"JS display: width 56rem -> height {56/ratio:.2f}rem (orig 9.6rem)")
    print(f"crab at x={crab_x} y={crab_y} size={crab.size} bbox={bbox}")
    print(f"subtitle font {font_size}px at y={y_base} widths {w1}+{w2}")


if __name__ == "__main__":
    main()
