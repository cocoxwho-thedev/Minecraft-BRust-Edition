import re
txt = open(r"C:\Users\cocodev\REA_BRust\extracted\index-4c060fc963e210aab9bc.js",
           encoding="utf-8", errors="ignore").read()
for m in re.finditer(r"guiScale", txt):
    s = m.start()
    print(f"--- @{s}: {txt[max(0,s-320):s+320]}")
    print()
