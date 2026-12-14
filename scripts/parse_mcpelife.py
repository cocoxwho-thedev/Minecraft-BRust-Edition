import re
txt = open(r"C:\Users\cocodev\.local\share\opencode\tool-output\tool_27383f5a8001cXioY3ofzNsm2l",
           encoding="utf-8", errors="ignore").read()
hrefs = re.findall(r'href="([^"]+)"', txt)
seen = []
for h in hrefs:
    if h not in seen:
        seen.append(h)
for h in seen:
    if any(k in h.lower() for k in ["download", ".apk", "drive", "mega", "mediafire", "file", "cdn", "storage", "xapk", "zip"]):
        print(h)
print("--- all hrefs count", len(seen))
# also look for data-* download attrs / js variables
for m in re.finditer(r"(https?://[^\s\"'<>]+)", txt):
    u = m.group(1)
    if any(k in u.lower() for k in [".apk", "download", "drive.google", "mega.nz"]):
        print("URL:", u[:300])
