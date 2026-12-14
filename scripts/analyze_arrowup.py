import re, zipfile
txt = open(r"C:\Users\cocodev\REA_BRust\extracted\index-4c060fc963e210aab9bc.js",
           encoding="utf-8", errors="ignore").read()
for pat, label in [(r"gI\.ArrowUp", "gI.ArrowUp usages"), (r"ArrowUp", "ArrowUp all")]:
    hits = list(re.finditer(pat, txt))
    print(f"\n===== {label}: {len(hits)} =====")
    for m in hits[:6]:
        s = m.start()
        print(f"--- @{s}: " + txt[max(0, s-500):s+700].replace("\n", " ")[:1200]); print()

# CSS: search for gradient pink / fab classes in menus css
z = zipfile.ZipFile(r"C:\Users\cocodev\Documents\minecraft-26-70.apk")
for name in z.namelist():
    if name.endswith(".css") and "hbui" in name:
        css = z.read(name).decode("utf-8", "ignore")
        for kw in ["fab", "Fab", "gradient"]:
            if kw in css:
                print(name, kw, css.count(kw))
