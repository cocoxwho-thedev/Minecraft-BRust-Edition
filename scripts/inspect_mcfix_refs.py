import zipfile, re, logging
logging.disable(logging.CRITICAL)

def scan(zpath, entry, keywords):
    z = zipfile.ZipFile(zpath)
    print(f"\n{entry} in {zpath.split(chr(92))[-1]}:")
    counts = {k: 0 for k in keywords}
    examples = {}
    with z.open(entry) as f:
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
                    examples[k] = data[max(0, idx-50):idx+80]
            tail = data[-64:]
    for k in keywords:
        print(f"  {k}: {counts[k]}  {examples.get(k, b'')[:130]}")

scan(r"C:\Users\cocodev\Documents\minecraft-26-70.apk", "lib/arm64-v8a/libminecraftpe.so", [b"mcfix", b"MCPELIFE", b"pairip", b"checkLicense"])
scan(r"C:\Users\cocodev\REA_BRust\source\minecraft-1.26.70.3-armeabi-v7a.apk", "lib/armeabi-v7a/libminecraftpe.so", [b"mcfix", b"MCPELIFE", b"pairip", b"checkLicense"])
scan(r"C:\Users\cocodev\Documents\minecraft-26-70.apk", "lib/arm64-v8a/libmcfix.so", [b"pairip", b"minecraftpe", b"license", b"check", b"dlsym", b"dlopen"])

# MainActivity license methods in sdevtech dex
from androguard.core.dex import DEX
z = zipfile.ZipFile(r"C:\Users\cocodev\Documents\minecraft-26-70.apk")
for dexname in ["classes3.dex", "classes.dex"]:
    d = DEX(z.read(dexname))
    for cls in d.get_classes():
        if cls.get_name() == "Lcom/mojang/minecraftpe/MainActivity;":
            print(f"\nMainActivity in {dexname}:")
            for m in cls.get_methods():
                nm = m.get_name().lower()
                if any(k in nm for k in ["license", "verify", "check", "mcfix"]):
                    print(f"  {m.get_name()} {m.get_descriptor()} access={m.get_access_flags_string()}")
                    code = m.get_code()
                    if code:
                        for i, ins in enumerate(m.get_instructions()):
                            print(f"    [{i}] {ins.get_name()} {ins.get_output()}")
