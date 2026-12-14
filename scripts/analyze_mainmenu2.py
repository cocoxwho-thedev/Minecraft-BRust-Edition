import re, zipfile

# 1) vanilla UI definition files in APK
z = zipfile.ZipFile(r"C:\Users\cocodev\Documents\minecraft-26-70.apk")
ui = [n for n in z.namelist() if "/ui/" in n and n.endswith(".json")]
print(f"vanilla UI json files: {len(ui)}")
for n in ui[:80]:
    print(" ", n)

# 2) hbui region around fabQuery/layoutQuery (main menu client-driven layout)
txt = open(r"C:\Users\cocodev\REA_BRust\extracted\index-4c060fc963e210aab9bc.js",
           encoding="utf-8", errors="ignore").read()
seg = txt[1195000:1225000]
print("\n===== fab/layout region keywords =====")
for kw in ["fab", "title", "logo", "version", "Footer", "footer", "copyright", "imageQuery", "layoutQuery", "mainMenu"]:
    idxs = [m.start() for m in re.finditer(re.escape(kw), seg)]
    print(f"{kw}: {len(idxs)}")

# print compact slices around fabIds usage
for m in re.finditer(r"fabIds", seg):
    s = m.start()
    print("\n--- fabIds ctx:", seg[max(0, s-500):s+900].replace("\n", " ")[:1400])
