"""Composite preview of the patched title/brand screen (MOCK, not a device screenshot).

Uses the real background-main image from the APK, the patched logo at 48rem
display width, a sample splash rotated -20deg at the patched CSS position,
and the footer pill 'CxW Rust (26.70)' at bottom-right."""
import glob, zipfile
from PIL import Image, ImageDraw, ImageFont

APK = r"C:\Users\cocodev\REA_BRust\output\Minecraft-BRust-26.70.apk"
LOGO = r"C:\Users\cocodev\REA_BRust\patched\minecraft-logo-c907bcc6d2cfac6f58fa.png"
OUT = r"C:\Users\cocodev\REA_BRust\output\preview-title-BRust.png"
W, H = 1920, 1080

z = zipfile.ZipFile(APK)
bg_name = [n for n in z.namelist() if "background-main" in n][0]
bg = Image.open(__import__("io").BytesIO(z.read(bg_name))).convert("RGB")
print("background:", bg_name, bg.size)
# cover-crop to 1920x1080
scale = max(W / bg.width, H / bg.height)
bg = bg.resize((int(bg.width * scale), int(bg.height * scale)), Image.LANCZOS)
x0 = (bg.width - W) // 2
y0 = (bg.height - H) // 2
canvas = bg.crop((x0, y0, x0 + W, y0 + H)).convert("RGBA")
draw = ImageDraw.Draw(canvas)

logo = Image.open(LOGO).convert("RGBA")
logo_w = int(W * 0.56)
logo_h = int(logo.height * logo_w / logo.width)
logo_disp = logo.resize((logo_w, logo_h), Image.LANCZOS)
lx = (W - logo_w) // 2
ly = int(H * 0.16)
canvas.alpha_composite(logo_disp, (lx, ly))

# splash (sample text) rotated -20deg, centred at patched position:
# left 47.1rem / logo width 48rem, top 10.5rem / logo height 16.79rem
font_path = glob.glob(r"C:\Users\cocodev\REA_BRust\extracted\Minecraft-Ten*.otf")[0]
sfont = ImageFont.truetype(font_path, 44)
splash_text = "100% Rust!"
sb = draw.textbbox((0, 0), splash_text, font=sfont)
sw, sh = sb[2] - sb[0], sb[3] - sb[1]
layer = Image.new("RGBA", (sw + 40, sh + 40), (0, 0, 0, 0))
ld = ImageDraw.Draw(layer)
ld.text((20 - sb[0], 20 - sb[1]), splash_text, font=sfont, fill=(255, 255, 0, 255),
        stroke_width=3, stroke_fill=(64, 64, 0, 255))
layer = layer.rotate(20, expand=True, resample=Image.BICUBIC)  # PIL ccw +20 = visual -20 (CSS)
cx = lx + int(logo_w * 47.1 / 48)
cy = ly + int(logo_h * 10.5 / 16.79)
canvas.alpha_composite(layer, (cx - layer.width // 2, cy - layer.height // 2))

# footer pill bottom-right (patched CSS: right:0;bottom:0; bg #242425)
ffont = ImageFont.truetype(glob.glob(r"C:\Users\cocodev\REA_BRust\extracted\Minecraft-Seven*.otf")[0], 30)
ftext = "CxW Rust (26.70)"
fb = draw.textbbox((0, 0), ftext, font=ffont)
fw, fh = fb[2] - fb[0], fb[3] - fb[1]
pad_x, pad_y = 26, 12
draw.rectangle([W - fw - pad_x * 2, H - fh - pad_y * 2, W, H], fill=(36, 36, 37, 255))
draw.text((W - fw - pad_x - fb[0], H - fh - pad_y - fb[1]), ftext, font=ffont, fill=(255, 255, 255, 255))

# loading label under logo (children area, mock)
lfont = ImageFont.truetype(glob.glob(r"C:\Users\cocodev\REA_BRust\extracted\Minecraft-Seven*.otf")[0], 36)
lt = "Loading..."
lb = draw.textbbox((0, 0), lt, font=lfont)
draw.text(((W - (lb[2] - lb[0])) // 2 - lb[0], ly + logo_h + 60 - lb[1]), lt, font=lfont,
          fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0, 255))

canvas.convert("RGB").save(OUT, quality=92)
print("saved", OUT)
