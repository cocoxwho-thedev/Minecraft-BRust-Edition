import zipfile, logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

APK = r"C:\Users\cocodev\Documents\minecraft-26-70.apk"
z = zipfile.ZipFile(APK)

for dexname in ["classes.dex", "classes2.dex", "classes3.dex", "classes4.dex"]:
    try:
        data = z.read(dexname)
    except KeyError:
        continue
    d = DEX(data)
    for cls in d.get_classes():
        cname = cls.get_name()
        if "ServerManager" in cname or "sdevtech" in cname:
            print(f"\n===== {dexname} CLASS {cname} super={cls.get_superclassname()} =====")
            for m in cls.get_methods():
                code = m.get_code()
                print(f" METHOD {m.get_name()} {m.get_descriptor()} access={m.get_access_flags_string()}")
                if code is not None:
                    for i, ins in enumerate(m.get_instructions()):
                        print(f"    [{i}] {ins.get_name()} {ins.get_output()}")
    # xref search: any method output containing loadMcfix / mcfix_init
    for cls in d.get_classes():
        for m in cls.get_methods():
            code = m.get_code()
            if code is None:
                continue
            for ins in m.get_instructions():
                out = ins.get_output()
                if "loadMcfix" in out or "mcfix_init" in out:
                    print(f"XREF {dexname} {cls.get_name()}->{m.get_name()}: {ins.get_name()} {out}")
