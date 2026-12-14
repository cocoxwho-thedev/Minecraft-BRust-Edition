import zipfile, re

z = zipfile.ZipFile(r"C:\Users\cocodev\Documents\minecraft-26-70.apk")

print("== en_US.lang menu.* keys ==")
lang = z.read("assets/assets/resource_packs/vanilla/texts/en_US.lang").decode("utf-8", "ignore")
for line in lang.splitlines():
    if line.startswith(("menu.copyright", "menu.version", "menu.getStarted")):
        print(repr(line))

print("\n== ui.brarchive play.version / title_panel_content contexts ==")
data = z.read("assets/assets/resource_packs/vanilla/__brarchive/ui.brarchive")
text = data.decode("utf-8", "ignore")
for pat in [r'"version":\{', r'"copyright":\{', r'title_panel_content', r'"title_panel":\{']:
    hits = list(re.finditer(pat, text))
    print(f"\n--- {pat}: {len(hits)}")
    for m in hits[:4]:
        s = m.start()
        print(text[max(0, s-200):s+700].replace("\n", " ")[:900])
        print("  ...")

print("\n== hbui B8 component definition ==")
txt = open(r"C:\Users\cocodev\REA_BRust\extracted\index-4c060fc963e210aab9bc.js",
           encoding="utf-8", errors="ignore").read()
for m in re.finditer(r"function B8\(|const B8=|B8=\(", txt):
    s = m.start()
    print(f"@{s}: " + txt[max(0, s-200):s+1300].replace("\n", " ")[:1500])
