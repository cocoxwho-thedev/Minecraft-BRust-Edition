import zipfile, struct

p = r"C:\Users\cocodev\Documents\minecraft-26-70.apk"
z = zipfile.ZipFile(p)
print("META-INF:")
for i in z.infolist():
    if i.filename.startswith("META-INF"):
        print(" ", i.filename, i.compress_type, i.file_size)
print("\nPatched-target entries:")
targets = [
    "assets/assets/gui/dist/hbui/assets/minecraft-logo-c907bcc6d2cfac6f58fa.png",
    "assets/assets/gui/dist/hbui/index-4c060fc963e210aab9bc.js",
    "assets/assets/gui/dist/hbui/index-9694a7298a901e20d2f8.css",
]
for t in targets:
    i = z.getinfo(t)
    print(f" {t}\n   compress_type={i.compress_type} (0=STORED,8=DEFLATED) size={i.file_size} comp={i.compress_size} crc={i.CRC:#x}")

# alignment of stored entries (.so): parse local headers
print("\nStored-entry data offsets (alignment check):")
raw = open(p, "rb").read(1 << 20)  # first MB enough for early libs? libs are later; scan via zipfile header_offset instead
for i in z.infolist():
    if i.compress_type == zipfile.ZIP_STORED:
        # local header: sig(4) ver(2) flags(2) method(2) time(2) date(2) crc(4) comp(4) uncomp(4) fnlen(2) extralen(2)
        with open(p, "rb") as f:
            f.seek(i.header_offset)
            hdr = f.read(30)
            fnlen, extralen = struct.unpack("<HH", hdr[26:30])
        data_start = i.header_offset + 30 + fnlen + extralen
        print(f" {i.filename}: data@{data_start} %4={data_start%4} %4096={data_start%4096} %16384={data_start%16384}")
        if i.filename.endswith(".so"):
            print("   ^ .so")
