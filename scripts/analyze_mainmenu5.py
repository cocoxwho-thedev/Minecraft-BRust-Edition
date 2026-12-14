import re
raw = open(r"C:\Users\cocodev\REA_BRust\extracted\index-4c060fc963e210aab9bc.js", "rb").read()
txt = raw.decode("utf-8", "ignore")

print("copyright symbol occurrences in index JS:", txt.count("©"))
for m in re.finditer("©", txt):
    s = m.start()
    print(f" @{s}: " + txt[max(0, s-250):s+250].replace("\n", " "))

print("\n== _ee MainMenu return JSX (pretty-ish) ==")
seg = txt[1313900:1323000]
pretty = seg.replace("t.createElement", "\nt.createElement")
open(r"C:\Users\cocodev\REA_BRust\output\mainmenu-return.txt", "w", encoding="utf-8").write(pretty)
print(pretty[:9000])
