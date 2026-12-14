import zipfile, re, binascii

z = zipfile.ZipFile(r"C:\Users\cocodev\Documents\minecraft-26-70.apk")
for name in ["assets/assets/resource_packs/vanilla/__brarchive/ui.brarchive",
             "assets/assets/resource_packs/vanilla/__brarchive/textures/ui.brarchive"]:
    info = z.getinfo(name)
    data = z.read(name)
    print(f"\n===== {name} size={info.file_size} =====")
    print("header hex:", binascii.hexlify(data[:96]).decode())
    print("header ascii:", data[:96])
    low = data.lower()
    for kw in [b"mojang", b"copyright", b"main_menu", b"mainmenu", b"splash", b"title.png", b"logo", b"version", b"start_screen", b"hud_screen"]:
        c = low.count(kw)
        if c:
            print(f" {kw}: {c}")
            idxs = [m.start() for m in re.finditer(re.escape(kw), low)][:4]
            for s in idxs:
                print("   ...", data[max(0, s-90):s+140][:230])
    # printable strings containing .json (screen defs)
    strs = re.findall(rb"[ -~]{5,140}", data)
    jsons = [s for s in strs if s.endswith(b".json")]
    print(f" .json strings: {len(jsons)}")
    for s in jsons[:60]:
        print("   ", s)
