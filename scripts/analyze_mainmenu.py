import re, zipfile

txt = open(r"C:\Users\cocodev\REA_BRust\extracted\index-4c060fc963e210aab9bc.js",
           encoding="utf-8", errors="ignore").read()

def ctx(pat, label, maxn=4, w=450):
    hits = list(re.finditer(pat, txt))
    print(f"\n===== {label}: {len(hits)} hits =====")
    for m in hits[:maxn]:
        s = m.start()
        print(f"--- @{s}: " + txt[max(0, s-w):s+w].replace("\n", " ")[:900])
        print()

ctx(r"copyright", "copyright")
ctx(r"DressingRoom|dressingRoom|dressing-room", "dressing room")
ctx(r"splashText", "splashText usages")
ctx(r"vanilla\.menus\.[A-Za-z_.]+", "vanilla.menus queries", maxn=30, w=120)
