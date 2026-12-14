import re
txt = open(r"C:\Users\cocodev\REA_BRust\extracted\index-4c060fc963e210aab9bc.js",
           encoding="utf-8", errors="ignore").read()

# find gI entries for Invite / Settings / Friends
gi = txt.find("gI={")
seg = txt[gi:gi+6000]
for name in ["Invite", "Settings", "Friends", "Hanger"]:
    m = re.search(rf"\b{name}:CP\(uI\(uI\{{}},([A-Za-z_$][\w$]*+)\)", seg)
    if m:
        print(name, "config var:", m.group(1))
    else:
        m2 = re.search(rf"\b{name}:CP\(([^)]+)\)", seg)
        print(name, "raw:", m2.group(0)[:200] if m2 else "NOT FOUND")

# find definitions of those config vars: VAR={...} or VAR=uI(...) with src/texture fields
for var in ["BP", "_P"]:
    for m in re.finditer(rf"(?:const |,|;|var ){re.escape(var)}=\{{", txt):
        s = m.start()
        print(f"\n{var} def @{s}: " + txt[s:s+600].replace("\n", " "))
        break

# search for icon config objects containing 'Invite' texture names near asset constants
for kw in ["invite@", "settings@", "arrow-up@", "Chevron-Up"]:
    for m in list(re.finditer(re.escape(kw), txt))[:2]:
        s = m.start()
        print(f"\n{kw} @{s}: " + txt[max(0,s-220):s+220].replace("\n", " "))
