import re
txt = open(r"C:\Users\cocodev\REA_BRust\extracted\index-4c060fc963e210aab9bc.js",
           encoding="utf-8", errors="ignore").read()

print("== om(\"MainMenu...\") namespaces ==")
seen = sorted(set(re.findall(r'om\("(MainMenu[^"]*)"', txt)))
for s in seen:
    print(" ", s)

print("\n== 'main-menu' contexts ==")
for m in list(re.finditer(r"main-menu", txt))[:10]:
    s = m.start()
    print(f"--- @{s}: " + txt[max(0, s-350):s+500].replace("\n", " ")[:850]); print()

print("\n== MainMenuScreen contexts ==")
for m in list(re.finditer(r"MainMenuScreen", txt))[:8]:
    s = m.start()
    print(f"--- @{s}: " + txt[max(0, s-350):s+500].replace("\n", " ")[:850]); print()
