import re
txt = open(r"C:\Users\cocodev\REA_BRust\extracted\index-4c060fc963e210aab9bc.js",
           encoding="utf-8", errors="ignore").read()

def ctx(pat, label, maxn=3, w=600):
    hits = list(re.finditer(pat, txt))
    print(f"\n===== {label}: {len(hits)} =====")
    for m in hits[:maxn]:
        s = m.start()
        print(f"--- @{s}: " + txt[max(0, s-w):s+w].replace("\n", " ")[:1200]); print()

ctx(r"fabQuery", "fabQuery usages")
ctx(r"layoutQuery", "layoutQuery usages")
ctx(r"DynamicElement|dynamicElement", "dynamic element")
ctx(r"elementId", "elementId")
