import zipfile, re, json

APK = r"C:\Users\cocodev\Documents\minecraft-26-70.apk"
z = zipfile.ZipFile(APK)

# vanilla pack contents.json: paths containing main/title/logo/splash/ui
print("== vanilla contents.json interesting paths ==")
try:
    cj = json.loads(z.read("assets/assets/resource_packs/vanilla/contents.json"))
    paths = []
    def walk(o):
        if isinstance(o, dict):
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
        elif isinstance(o, str):
            paths.append(o)
    walk(cj)
    for p in paths:
        lp = p.lower()
        if any(k in lp for k in ["main", "title", "logo", "splash", "copyright", "version", "/ui/"]):
            print(" ", p)
    print("total paths in contents.json:", len(paths))
except Exception as e:
    print("contents err", e)

print("\nnative lib string scan (arm64 libminecraftpe.so):")
keywords = [b"mojang ab", "© mojang".encode(), b"copyright_label", b"version_label", b"title_logo", b"main_menu", b"mainmenu", b"splash_text", b"title.png"]
counts = {k: 0 for k in keywords}
examples = {}
with z.open("lib/arm64-v8a/libminecraftpe.so") as f:
    tail = b""
    while True:
        chunk = f.read(8 << 20)
        if not chunk:
            break
        data = tail + chunk
        low = data.lower()
        for k in keywords:
            c = low.count(k.lower())
            counts[k] += c
            if c and k not in examples:
                idx = low.find(k.lower())
                examples[k] = data[max(0, idx-70):idx+110]
        tail = data[-96:]
for k in keywords:
    print(f" {k}: {counts[k]}  {examples.get(k, b'')[:180]}")
