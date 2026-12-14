import re
txt = open(r"C:\Users\cocodev\REA_BRust\extracted\index-4c060fc963e210aab9bc.js",
           encoding="utf-8", errors="ignore").read()

# definitions of $8 and D8 (minified names may be function $8 / const $8)
for pat in [r"function \$8\(", r"const \$8=", r"\$8=\(", r"function D8\(", r"const D8="]:
    hits = list(re.finditer(pat, txt))
    print(f"{pat}: {len(hits)}")
    for m in hits[:2]:
        s = m.start()
        print(f" @{s}: " + txt[max(0, s-150):s+1600].replace("\n", " ")[:1750]); print()

# icon set gI
for m in list(re.finditer(r"gI=\{", txt))[:2]:
    s = m.start()
    print(f"\ngI at @{s}: " + txt[s:s+1200].replace("\n", " "))
