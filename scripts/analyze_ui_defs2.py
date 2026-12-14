import zipfile, struct, io, re
from PIL import Image

def parse_brarchive(data):
    count = struct.unpack_from("<I", data, 8)[0]
    slots = []
    for k in range(count):
        off = 16 + k * 256
        nl = data[off]
        name = data[off+1:off+1+nl].decode()
        rel, size = struct.unpack_from("<II", data, off+248)
        slots.append((name, rel, size))
    ds = 16 + count * 256
    return {n: data[ds+r:ds+r+s] for n, r, s in slots}

z = zipfile.ZipFile(r"C:\Users\cocodev\Documents\minecraft-26-70.apk")
tex = parse_brarchive(z.read("assets/assets/resource_packs/vanilla/__brarchive/textures/ui.brarchive"))
print("title.png in textures/ui.brarchive:", "title.png" in tex)
if "title.png" in tex:
    im = Image.open(io.BytesIO(tex["title.png"]))
    print(" title.png:", im.size, im.mode, "bytes:", len(tex["title.png"]))
    im.save(r"C:\Users\cocodev\REA_BRust\extracted\title-native.png")
else:
    print("keys sample:", [k for k in tex if "title" in k][:20])

base = r"C:\Users\cocodev\REA_BRust\extracted\ui_brarchive"
def ctx(fname, pat, after=2400, before=250, label=""):
    txt = open(f"{base}\\{fname}", encoding="utf-8", errors="ignore").read()
    hits = list(re.finditer(pat, txt))
    print(f"\n===== {fname} {label}: {len(hits)} =====")
    for m in hits[:2]:
        s = m.start()
        print(txt[max(0, s-before):s+after][:after+before])
        print("\n----")

ctx("ui_art_assets_common.json", r'"title_panel_pocket":\{', 3000, 300, "TITLE PANEL POCKET")
ctx("ui_art_assets_common.json", r'"splash_text":\{', 1800, 300, "SPLASH TEXT DEF")
ctx("ui_art_assets_common.json", r'"title_image":\{', 1200, 300, "TITLE IMAGE DEF")

for fname in ["start_screen.json", "ui_art_assets_common.json"]:
    txt = open(f"{base}\\{fname}", encoding="utf-8", errors="ignore").read()
    print(f"\n== {fname} keyword counts ==")
    for kw in ["arrow", "chevron", "expand", "fab", "paperdoll", "character", "dressing", "upload", "Hexagon", "hexagon"]:
        c = txt.lower().count(kw.lower())
        if c:
            print(f"  {kw}: {c}")
            for m in list(re.finditer(re.escape(kw), txt, re.I))[:2]:
                s = m.start()
                print("   ...", txt[max(0, s-160):s+300].replace("\n", " ")[:460])
