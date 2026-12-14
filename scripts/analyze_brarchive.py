import zipfile, re, struct

z = zipfile.ZipFile(r"C:\Users\cocodev\Documents\minecraft-26-70.apk")
name = "assets/assets/resource_packs/vanilla/__brarchive/ui.brarchive"
data = z.read(name)
print("size", len(data))
print("u32[0:5] header:", [struct.unpack_from('<I', data, i*4)[0] for i in range(5)])
print("u16 header 16..24:", struct.unpack_from('<HH', data, 8))

# find offsets of a few known filenames
targets = [b"_global_variables.json", b"_ui_defs.json", b"start_screen.json", b"hud_screen.json", b"update_version.json"]
offs = {}
for t in targets:
    idxs = [m.start() for m in re.finditer(re.escape(t), data)]
    offs[t] = idxs
    print(t, idxs[:5], "preceded by:", [data[max(0,i-16):i].hex() for i in idxs[:2]])

# guess: directory at offset X with fixed stride S. Check distance between first two filenames
first_two = sorted([v[0] for v in offs.values() if v])
print("sorted first occurrences:", first_two[:5])

# search en_US.lang locations
print("\nen_US.lang entries in apk:")
for n in z.namelist():
    if n.endswith("en_US.lang"):
        print(" ", n, z.getinfo(n).file_size)
for n in z.namelist():
    if "vanilla/texts/en_US" in n or n.endswith("vanilla/texts.brarchive"):
        print(" candidate:", n)
