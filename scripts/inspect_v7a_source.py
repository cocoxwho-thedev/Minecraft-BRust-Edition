import zipfile, struct

V7 = r"C:\Users\cocodev\REA_BRust\source\minecraft-1.26.70.3-armeabi-v7a.apk"
A64 = r"C:\Users\cocodev\Documents\minecraft-26-70.apk"

z7 = zipfile.ZipFile(V7)
z64 = zipfile.ZipFile(A64)
print("v7a entries:", len(z7.infolist()), " arm64 entries:", len(z64.infolist()))
print("v7a META-INF:", [i.filename for i in z7.infolist() if i.filename.startswith("META-INF")])

libs7 = [i for i in z7.infolist() if i.filename.startswith("lib/")]
libs64 = [i for i in z64.infolist() if i.filename.startswith("lib/")]
print(f"\nv7a libs ({len(libs7)}):")
for i in libs7:
    print(f"  {i.filename} size={i.file_size} method={i.compress_type}")
print(f"\narm64 libs ({len(libs64)}):")
for i in libs64:
    print(f"  {i.filename} size={i.file_size} method={i.compress_type}")

def elf_info(z, name):
    d = z.read(name)[:64]
    ei_class = d[4]  # 1=32bit 2=64bit
    ei_data = d[5]   # 1=LE
    e_type, e_machine = struct.unpack("<HH", d[16:20])
    return ei_class, ei_data, e_type, e_machine

print("\nELF headers:")
for i in libs7:
    c, endian, t, m = elf_info(z7, i.filename)
    print(f"  {i.filename}: class={'32' if c==1 else '64' if c==2 else c} machine={m} ({'ARM' if m==40 else 'AArch64' if m==183 else '?'}) type={t}")
for i in libs64[:2]:
    c, endian, t, m = elf_info(z64, i.filename)
    print(f"  [64] {i.filename}: class={'64' if c==2 else c} machine={m}")

# version string inside libminecraftpe.so (v7a): search first ~30MB decompressed chunks is heavy; use read of full entry? ~250MB ok in RAM maybe.
# Instead scan with ZipFile.open streaming for b'1.26.70'
print("\nversion string scan in v7a libminecraftpe.so (streaming)...")
found = []
with z7.open("lib/armeabi-v7a/libminecraftpe.so") as f:
    buf = b""
    pos = 0
    while True:
        chunk = f.read(8 << 20)
        if not chunk:
            break
        data = buf + chunk
        idx = data.find(b"1.26.70")
        if idx != -1:
            found.append(data[max(0, idx-40):idx+40])
            if len(found) >= 3:
                break
        buf = data[-16:]
        pos += len(chunk)
for s in found:
    print("  ", s)

# compare a few shared asset CRCs between the two APKs
print("\nshared entry comparison (first differing examples):")
n7 = {i.filename: i.CRC for i in z7.infolist()}
n64 = {i.filename: i.CRC for i in z64.infolist()}
common = set(n7) & set(n64)
diff = [n for n in common if n7[n] != n64[n]]
print(f"common={len(common)} differing={len(diff)} only-v7a={len(set(n7)-set(n64))} only-64={len(set(n64)-set(n7))}")
for n in sorted(diff)[:30]:
    print("  DIFF", n)
print("only in v7a (non-lib examples):", [n for n in sorted(set(n7)-set(n64)) if not n.startswith("lib/")][:20])
print("only in arm64 (non-lib examples):", [n for n in sorted(set(n64)-set(n7)) if not n.startswith("lib/")][:20])
