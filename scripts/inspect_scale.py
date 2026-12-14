import re
txt = open(r"C:\Users\cocodev\REA_BRust\extracted\index-4c060fc963e210aab9bc.js",
           encoding="utf-8", errors="ignore").read()
for pat in [r"\brs\.Provider", r"\bls\.Provider", r"\bos\.Provider", r"SCALING_800"]:
    hits = [m.start() for m in re.finditer(pat, txt)]
    print(pat, hits[:6])
    for s in hits[:3]:
        print("  ", txt[max(0, s-350):s+350].replace("\n", " "))
        print()
