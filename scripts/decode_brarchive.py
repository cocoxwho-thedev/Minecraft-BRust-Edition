import zipfile, struct

z = zipfile.ZipFile(r"C:\Users\cocodev\Documents\minecraft-26-70.apk")
data = z.read("assets/assets/resource_packs/vanilla/__brarchive/ui.brarchive")
count = struct.unpack_from("<I", data, 8)[0]
print("count", count, "version", struct.unpack_from("<I", data, 12)[0])
SLOT = 256
base = 16
for k in [0, 1, 2, 3, 100, 128, 129, 181]:
    off = base + k * SLOT
    slot = data[off:off+SLOT]
    nl = slot[0]
    name = slot[1:1+nl]
    print(f"\nslot {k} @off={off} name_len_byte={nl} name={name!r}")
    print(" first32:", slot[:32].hex())
    print(" last32 :", slot[-32:].hex())
    # try u32 fields in last 32
    for rel in range(224, 256, 4):
        v = struct.unpack_from("<I", slot, rel)[0]
        if v:
            print(f"   u32@{rel} = {v} ({v:#x})")

data_start = base + count * SLOT
print("\ndata_start guessed:", data_start)
print(data[data_start:data_start+300])
