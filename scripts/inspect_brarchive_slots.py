import sys, zipfile, struct
sys.path.insert(0, r"C:\Users\cocodev\REA_BRust\scripts")
from brarchive import parse

z = zipfile.ZipFile(r"C:\Users\cocodev\Documents\minecraft-26-70.apk")
data = z.read("assets/assets/resource_packs/vanilla/__brarchive/textures/ui.brarchive")
arch = parse(data)
print("count", arch["count"])
for k in range(1143, 1150):
    off = 16 + k * 256
    slot = data[off:off + 256]
    print(f"slot {k} name+rel+size={arch['slots'][k]}")
    print("  @232:", slot[232:].hex())
    print("  u32s:", [struct.unpack_from("<I", slot, r)[0] for r in range(232, 256, 4)])

slots = arch["slots"]
bad = [i for i in range(len(slots) - 1) if slots[i][1] + slots[i][2] > slots[i + 1][1]]
print("overlap slots:", bad[:20], "count", len(bad))
print("zero-size slots:", [i for i, s in enumerate(slots) if s[2] == 0][:20])
print("zero-rel slots:", [i for i, s in enumerate(slots) if s[1] == 0][:20])
# gap stats
gaps = [(i, len(g)) for i, g in enumerate(arch["gaps"]) if len(g) > 0]
print("nonzero gaps:", gaps[:20], "total nonzero:", len(gaps))
print("last slot:", slots[-1], "archive size:", len(data), "data_start:", arch["data_start"])
