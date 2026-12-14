import re
txt = open(r"C:\Users\cocodev\REA_BRust\extracted\index-4c060fc963e210aab9bc.js",
           encoding="utf-8", errors="ignore").read()
for name in ["ls", "os", "rs"]:
    # creation: const ls = createContext(...)
    for m in re.finditer(rf"\b{name}=(?:\(0,t\.createContext\)|t\.createContext|createContext)", txt):
        s = m.start()
        print(f"{name}@{s}: {txt[s-200:s+300]}")
        print()
# find the provider that sets these - search '"os"' definitions are minified single letters, hard.
# Instead find sMe scale contexts by variable declarations near ... search for 'rs=' occurrences
for pat in [r"\brs=[A-Za-z_$][\w$]*\.createContext", r"\bos=[A-Za-z_$][\w$]*\.createContext", r"\bls=[A-Za-z_$][\w$]*\.createContext"]:
    print(pat, [m.start() for m in re.finditer(pat, txt)][:5])
