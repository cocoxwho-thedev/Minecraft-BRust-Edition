import re
base = r"C:\Users\cocodev\REA_BRust\extracted\ui_brarchive"

def ctx(fname, pat, w_before=300, w_after=2600, label=""):
    txt = open(f"{base}\\{fname}", encoding="utf-8", errors="ignore").read()
    hits = list(re.finditer(pat, txt))
    print(f"\n===== {fname} {label} ({len(hits)} hits) =====")
    for m in hits[:2]:
        s = m.start()
        print(txt[max(0, s-w_before):s+w_after])
        print("\n----")

ctx("ui_art_assets_common.json", r'"title_panel_content":\{', 400, 3200, "TITLE_PANEL_CONTENT DEF")
ctx("play_screen.json", r'"copyright":\{', 200, 1800, "COPYRIGHT DEF")
ctx("play_screen.json", r'"version":\{', 200, 1600, "VERSION DEF")
ctx("start_screen.json", r'title_panel_content@', 500, 1200, "START SCREEN USAGE")
ctx("start_screen.json", r'"copyright":\{', 200, 1500, "START COPYRIGHT DEF")
