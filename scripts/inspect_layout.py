import re, zipfile

txt = open(r"C:\Users\cocodev\REA_BRust\extracted\index-4c060fc963e210aab9bc.js",
           encoding="utf-8", errors="ignore").read()
i = txt.find("sMe=({logo")
seg = txt[i:i+2200]
print(seg)
print("\n--- class hashes in sMe ---")
print(re.findall(r'"([0-9a-f]{20})"', seg))

css = zipfile.ZipFile(r"C:\Users\cocodev\Documents\minecraft-26-70.apk").read(
    "assets/assets/gui/dist/hbui/index-9694a7298a901e20d2f8.css").decode("utf-8", "ignore")
for h in re.findall(r'"([0-9a-f]{20})"', seg):
    for m in re.finditer(re.escape(h), css):
        s = m.start()
        print(f"\n.{h} :: {css[max(0,s-10):s+320]}")
        break
