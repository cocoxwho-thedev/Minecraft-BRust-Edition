import zipfile, io, re
from elftools.elf.elffile import ELFFile

def lib_info(zpath, entry):
    z = zipfile.ZipFile(zpath)
    data = z.read(entry)
    elf = ELFFile(io.BytesIO(data))
    print(f"\n=== {entry} size={len(data)}")
    symtab = elf.get_section_by_name(".dynsym")
    if symtab:
        names = []
        for s in symtab.iter_symbols():
            st_type = s["st_info"]["type"]
            if s.name and ("JNI" in s.name or "Java_" in s.name or (st_type == "STT_FUNC" and s["st_value"] != 0)):
                names.append(s.name)
        print("exports (JNI/Java_/funcs):", names[:40], "total dynsym funcs:", len(names))
    dyn = elf.get_section_by_name(".dynamic")
    if dyn:
        for tag in dyn.iter_tags():
            print("  dyn:", tag.entry.d_tag, getattr(tag, "needed", getattr(tag, "soname", "")))
    # printable strings interesting
    strs = re.findall(rb"[ -~]{5,100}", data)
    keys = [b"license", b"mcfix", b"MCPELIFE", b"pairip", b"check", b"verify", b"http", b"JNI", b"load", b"patch", b"hook"]
    hits = []
    for s in strs:
        low = s.lower()
        if any(k.lower() in low for k in keys):
            hits.append(s)
    print(f"strings hits ({len(hits)}):")
    for s in hits[:50]:
        print("   ", s[:160])

lib_info(r"C:\Users\cocodev\Documents\minecraft-26-70.apk", "lib/arm64-v8a/libmcfix.so")
lib_info(r"C:\Users\cocodev\REA_BRust\source\minecraft-1.26.70.3-armeabi-v7a.apk", "lib/armeabi-v7a/libMCPELIFE.so")
