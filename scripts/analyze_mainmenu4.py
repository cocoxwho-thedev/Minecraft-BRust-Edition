import re
txt = open(r"C:\Users\cocodev\REA_BRust\extracted\index-4c060fc963e210aab9bc.js",
           encoding="utf-8", errors="ignore").read()
seg = txt[1309600:1332000]
open(r"C:\Users\cocodev\REA_BRust\output\mainmenu-segment.js", "w", encoding="utf-8").write(seg)
print("segment len", len(seg))
for kw in ["logo", "title", "version", "copyright", "Mojang", "splash", "footer", "Footer", "discovery", "Discovery", "chevron", "Chevron", "arrow", "Arrow", "fab", "Fab", "image", "texture", "bMe", "rMe", "createElement"]:
    hits = [m.start() for m in re.finditer(re.escape(kw), seg)]
    print(f"{kw}: {len(hits)} {hits[:12]}")

# print all string literals in segment (short ones, likely ids/labels)
strs = re.findall(r'"([^"\\]{2,60})"', seg)
uniq = []
for s in strs:
    if s not in uniq:
        uniq.append(s)
print("\nstring literals:")
for s in uniq:
    print(" ", repr(s))
