import zipfile, sys
from brarchive import parse
from paths import WORK, ARM64_APK

ORIG = str(ARM64_APK)
NEW = str(WORK / "output" / "brust-unsigned.apk")
PATCHED = {
    "assets/assets/gui/dist/hbui/assets/minecraft-logo-c907bcc6d2cfac6f58fa.png",
    "assets/assets/gui/dist/hbui/index-4c060fc963e210aab9bc.js",
    "assets/assets/gui/dist/hbui/index-9694a7298a901e20d2f8.css",
    "res/drawable-xxhdpi/splash_screen_logo.png",
    "assets/assets/resource_packs/vanilla/texts/en_US.lang",
    "assets/assets/resource_packs/vanilla/__brarchive/ui.brarchive",
    "assets/assets/resource_packs/vanilla/__brarchive/textures/ui.brarchive",
    "classes.dex",
}

zo = zipfile.ZipFile(ORIG)
zn = zipfile.ZipFile(NEW)
print("testzip (reads & CRC-checks every entry)...")
print("testzip:", zn.testzip())
onames = [i.filename for i in zo.infolist()]
nnames = [i.filename for i in zn.infolist()]
print(f"orig={len(onames)} new={len(nnames)}")
print("missing in new:", [n for n in onames if n not in nnames])
print("added in new:", [n for n in nnames if n not in onames])
diff_crc = [n for n in nnames if n in onames and n not in PATCHED and zo.getinfo(n).CRC != zn.getinfo(n).CRC]
print("unchanged entries with different CRC:", diff_crc[:10], "count:", len(diff_crc))
for name in sorted(PATCHED):
    a, b = zo.getinfo(name), zn.getinfo(name)
    print(f"patched {name.split('/')[-1]}: {a.file_size} -> {b.file_size} (method {a.compress_type}->{b.compress_type})")

js = zn.read("assets/assets/gui/dist/hbui/index-4c060fc963e210aab9bc.js").decode("utf-8")
print("JS CxW Rust footer:", "CxW Rust ${a.currentGameVersion.minor}" in js, "| Mojang AB present:", "Mojang AB" in js)
lang = zn.read("assets/assets/resource_packs/vanilla/texts/en_US.lang").decode("utf-8")
for line in lang.splitlines():
    if line.startswith(("menu.copyright", "menu.brust_version")):
        print(" lang:", repr(line))
ui = parse(zn.read("assets/assets/resource_packs/vanilla/__brarchive/ui.brarchive"))
ss = ui["files"]["start_screen.json"].decode("utf-8")
print("start_screen version label -> brust:", '"text":"menu.brust_version"' in ss and '"bindings":[]' in ss)
tex = parse(zn.read("assets/assets/resource_packs/vanilla/__brarchive/textures/ui.brarchive"))
print("title.png in textures archive:", len(tex["files"]["title.png"]), "bytes")
print("VERIFY_UNSIGNED_V3_DONE")
