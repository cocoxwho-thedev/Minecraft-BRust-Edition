import zipfile, io
from elftools.elf.elffile import ELFFile

def needed(zpath, entry):
    z = zipfile.ZipFile(zpath)
    data = z.read(entry)
    f = io.BytesIO(data)
    elf = ELFFile(f)
    dyn = elf.get_section_by_name(".dynamic")
    names = []
    if dyn:
        for tag in dyn.iter_tags():
            if tag.entry.d_tag == "DT_NEEDED":
                names.append(tag.needed)
            if tag.entry.d_tag == "DT_SONAME":
                names.append("SONAME=" + tag.soname)
    return names

A64 = r"C:\Users\cocodev\Documents\minecraft-26-70.apk"
V7 = r"C:\Users\cocodev\REA_BRust\source\minecraft-1.26.70.3-armeabi-v7a.apk"

for label, zp, entry in [
    ("ARM64 libminecraftpe", A64, "lib/arm64-v8a/libminecraftpe.so"),
    ("ARM64 libmcfix", A64, "lib/arm64-v8a/libmcfix.so"),
    ("V7A libminecraftpe", V7, "lib/armeabi-v7a/libminecraftpe.so"),
    ("V7A libMCPELIFE", V7, "lib/armeabi-v7a/libMCPELIFE.so"),
]:
    print(f"\n{label} ({entry}):")
    for n in needed(zp, entry):
        print("   ", n)

# dex / manifest loadLibrary references
for label, zp in [("ARM64", A64), ("V7A", V7)]:
    z = zipfile.ZipFile(zp)
    print(f"\n{label} dex references:")
    for name in z.namelist():
        if name.endswith(".dex"):
            data = z.read(name).lower()
            for kw in [b"mcfix", b"mcpelife", b"loadlibrary", b"minecraftpe"]:
                c = data.count(kw)
                if c:
                    print(f"   {name}: {kw.decode()} x{c}")
