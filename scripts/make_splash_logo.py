"""Replace Android splash 'MOJANG STUDIOS' wordmark with 'CoCo X Who'.
Original: res/drawable-xxhdpi/splash_screen_logo.png 240x198 white on transparent.
Layout mimics the original: big line 1, letterspaced smaller line 2, white, transparent bg.
Baselines aligned via PIL text anchors.
"""
import os
from PIL import Image, ImageDraw, ImageFont
from paths import WORK

OUT_DIR = WORK / "patched"
W, H = 240, 198
WHITE = (255, 255, 255, 255)

# label -> candidate font paths (first existing wins; Windows first, then Linux CI fallbacks)
_CANDIDATE_PATHS = {
    "arialblack": [r"C:\Windows\Fonts\ariblk.ttf",
                   "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                   "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"],
    "arialbold": [r"C:\Windows\Fonts\arialbd.ttf",
                  "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
                  "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
    "segoe": [r"C:\Windows\Fonts\segoeuib.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
    "mcseven": [str(WORK / "extracted" / "Minecraft-Seven-Pixel-Perfect-Bold-441887ea484ca8dd21be.ttf")],
}
CANDIDATES = {}
for _label, _paths in _CANDIDATE_PATHS.items():
    for _p in _paths:
        if os.path.exists(_p):
            CANDIDATES[_label] = _p
            break


def fit_size(draw, text, path, max_w, start):
    size = start
    while size > 8:
        f = ImageFont.truetype(path, size)
        if draw.textlength(text, font=f) <= max_w:
            return f, size
        size -= 2
    return ImageFont.truetype(path, 8), 8


def make(path, label):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    max_w = W - 16
    line1 = "CoCo X"
    f1, s1 = fit_size(d, line1, path, max_w, 64)
    w1 = d.textlength(line1, font=f1)
    y1 = 30
    d.text((W / 2, y1), line1, font=f1, fill=WHITE, anchor="ma")

    # line 2: "Who" letterspaced to line1 width, all glyphs baseline-aligned via anchor "la" (same ascent)
    letters = "Who"
    s2 = 40
    while s2 > 10:
        f2 = ImageFont.truetype(path, s2)
        widths = [d.textlength(ch, font=f2) for ch in letters]
        gap = (w1 - sum(widths)) / (len(letters) - 1)
        if gap >= 6:
            break
        s2 -= 2
    y2 = y1 + 78
    x = (W - w1) / 2
    for ch, cw in zip(letters, widths):
        d.text((x, y2), ch, font=f2, fill=WHITE, anchor="la")
        x += cw + gap

    out = os.path.join(OUT_DIR, f"splash-coco-{label}.png")
    img.save(out)
    print(label, "line1", s1, "line2", s2, "gap", round(gap, 1), "->", out)
    return img


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    labels = [k for k, p in CANDIDATES.items() if os.path.exists(p)]
    sheet = Image.new("RGB", (W * 3 * len(labels) + 20 + 10 * len(labels), H * 3 + 20), (0, 0, 0))
    x = 10
    for label in labels:
        img = make(CANDIDATES[label], label)
        big = img.resize((W * 3, H * 3), Image.NEAREST)
        bg = Image.new("RGBA", big.size, (0, 0, 0, 255))
        bg.alpha_composite(big)
        sheet.paste(bg.convert("RGB"), (x, 10))
        x += W * 3 + 10
    out = os.path.join(OUT_DIR, "splash-coco-candidates.png")
    sheet.save(out)
    print("sheet saved", out, sheet.size)


if __name__ == "__main__":
    main()
