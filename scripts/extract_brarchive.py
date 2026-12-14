import zipfile, struct, os, re, json

def parse_brarchive(data):
    count = struct.unpack_from("<I", data, 8)[0]
    version = struct.unpack_from("<I", data, 12)[0]
    slots = []
    for k in range(count):
        off = 16 + k * 256
        nl = data[off]
        name = data[off+1:off+1+nl].decode()
        rel, size = struct.unpack_from("<II", data, off+248)
        slots.append((name, rel, size))
    data_start = 16 + count * 256
    files = {}
    for name, rel, size in slots:
        files[name] = data[data_start+rel:data_start+rel+size]
    return slots, files

z = zipfile.ZipFile(r"C:\Users\cocodev\Documents\minecraft-26-70.apk")
data = z.read("assets/assets/resource_packs/vanilla/__brarchive/ui.brarchive")
slots, files = parse_brarchive(data)
print("parsed", len(files), "files; total data bytes check:", sum(s for _,_,s in slots))
outdir = r"C:\Users\cocodev\REA_BRust\extracted\ui_brarchive"
os.makedirs(outdir, exist_ok=True)
for name, content in files.items():
    open(os.path.join(outdir, name), "wb").write(content)

print("\nnames containing common/play/start/title/art:")
for n in files:
    if any(k in n for k in ["common", "play", "start", "title", "art"]):
        print(" ", n, len(files[n]))

print("\nwhich files contain definitions:")
for pat in [b'"title_panel_content":{', b'"copyright":{', b'"version":{', b'"editor_text_panel":{', b'common_art']:
    hits = [n for n, c in files.items() if pat in c]
    print(pat, "->", hits[:10])
