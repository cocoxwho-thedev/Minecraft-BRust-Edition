import zipfile, io, logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

APK = r"C:\Users\cocodev\Documents\minecraft-26-70.apk"
z = zipfile.ZipFile(APK)

for dexname in ["classes.dex", "classes3.dex"]:
    data = z.read(dexname)
    d = DEX(data)
    print(f"\n===== {dexname} =====")
    methods = []
    for cls in d.get_classes():
        methods.extend(cls.get_methods())
    for m in methods:
        code = m.get_code()
        if code is None:
            continue
        ins_list = list(m.get_instructions())
        hit_idx = None
        for i, ins in enumerate(ins_list):
            out = ins.get_output()
            if "mcfix" in out:
                hit_idx = i
                break
        if hit_idx is None:
            continue
        print(f"METHOD: {m.get_class_name()}->{m.get_name()} {m.get_descriptor()}")
        # try/catch info
        print(" code attrs:", [a for a in dir(code) if "try" in a.lower() or "catch" in a.lower()])
        try:
            tries = code.get_tries()
            print(" tries:", tries)
        except Exception as e:
            print(" tries err", e)
        lo = max(0, hit_idx - 8)
        hi = min(len(ins_list), hit_idx + 9)
        for i in range(lo, hi):
            mark = ">>>" if i == hit_idx else "   "
            ins = ins_list[i]
            print(f" {mark} [{i}] {ins.get_name()} {ins.get_output()}")
        print(" FULL method:")
        for i, ins in enumerate(ins_list):
            print(f"   [{i}] {ins.get_name()} {ins.get_output()}")
