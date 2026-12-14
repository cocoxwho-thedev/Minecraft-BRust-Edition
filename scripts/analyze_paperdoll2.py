import re
txt = open(r"C:\Users\cocodev\REA_BRust\extracted\index-4c060fc963e210aab9bc.js",
           encoding="utf-8", errors="ignore").read()
seg = txt[1233471:1241000]
pretty = seg.replace("t.createElement", "\nt.createElement")
print(pretty[:14000])
print("\n== keywords in $8 segment ==")
for kw in ["ArrowUp", "Chevron", "button", "Button", "Expand", "expand", "onClick", "aria", "label"]:
    print(kw, seg.count(kw))
