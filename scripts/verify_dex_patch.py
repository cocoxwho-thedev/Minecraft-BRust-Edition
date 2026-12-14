import logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

from paths import WORK
for label, path in [("ORIGINAL", WORK / "patched" / "classes-orig.dex"),
                    ("PATCHED", WORK / "patched" / "classes-patched.dex")]:
    d = DEX(open(path, "rb").read())
    classes = d.get_classes()
    n_methods = sum(len(c.get_methods()) for c in classes)
    print(f"\n{label}: classes={len(classes)} methods={n_methods}")
    for cls in classes:
        if cls.get_name() == "Lsdevtech/original/ServerManager;":
            for m in cls.get_methods():
                if m.get_name() == "loadMcfix":
                    print(f" loadMcfix {m.get_descriptor()}:")
                    for i, ins in enumerate(m.get_instructions()):
                        print(f"   [{i}] {ins.get_name()} {ins.get_output()}")
                    tries = m.get_code().get_tries()
                    print("  tries:", len(tries) if tries else 0)
