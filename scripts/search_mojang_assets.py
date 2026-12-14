import zipfile, re

z = zipfile.ZipFile(r"C:\Users\cocodev\Documents\minecraft-26-70.apk")
print("entries containing b'mojang' (small/medium files):")
for i in z.infolist():
    if i.file_size > 3_000_000:
        continue
    try:
        data = z.read(i.filename)
    except Exception:
        continue
    low = data.lower()
    if b"mojang" in low:
        idxs = [m.start() for m in re.finditer(b"mojang", low)][:3]
        print(f" {i.filename} ({i.file_size}) hits={low.count(b'mojang')}")
        for s in idxs:
            print("   ...", data[max(0, s-60):s+80])

print("\nui.brarchive strings search:")
for name in ["assets/assets/resource_packs/vanilla/__brarchive/textures/ui.brarchive"]:
    info = z.getinfo(name)
    data = z.read(name)
    print(name, info.file_size)
    for m in re.finditer(rb"[ -~]{6,120}", data):
        s = m.group(0)
        if b"mojang" in s.lower() or b"splash" in s.lower() or b"title" in s.lower():
            print("  ", s[:160])
