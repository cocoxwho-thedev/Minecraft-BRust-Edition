import zipfile, io, struct, sys, logging
logging.disable(logging.CRITICAL)
from brarchive import parse
from paths import WORK, ARM64_APK, V7A_APK
from PIL import Image
from elftools.elf.elffile import ELFFile
from androguard.core.dex import DEX

ORIG = str(ARM64_APK)
FINAL = str(WORK / "output" / "Minecraft-BRust-26.70-Universal.apk")
V7SRC = str(V7A_APK)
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
zf = zipfile.ZipFile(FINAL)
z7 = zipfile.ZipFile(V7SRC)
print("testzip final:", zf.testzip())
onames = [i.filename for i in zo.infolist()]
fnames = [i.filename for i in zf.infolist()]
print(f"orig={len(onames)} final={len(fnames)}")
print("missing vs orig:", [n for n in onames if n not in fnames])
added = [n for n in fnames if n not in onames]
print("added vs orig:", added)
diff = [n for n in fnames if n in PATCHED or (n in onames and zo.getinfo(n).CRC != zf.getinfo(n).CRC)]
print("orig entries differing:", diff)
print("libMCPELIFE present:", any("MCPELIFE" in n for n in fnames))

def elf_check(data):
    elf = ELFFile(io.BytesIO(data))
    syms = [s.name for s in elf.get_section_by_name(".dynsym").iter_symbols() if s.name]
    return elf["e_ident"]["EI_CLASS"], elf["e_machine"], [s for s in syms if s in ("JNI_OnLoad", "brust_init", "brust_version", "brust_format_version")]

print("\nadded v7a libs CRC vs source + ELF:")
for n in sorted(x for x in added if x.startswith("lib/armeabi-v7a/") and "brust" not in x):
    d = zf.read(n)
    print(f"  {n}: crc_match={zf.getinfo(n).CRC == z7.getinfo(n).CRC} ELF={elf_check(d)[:2]}")
print("\nlibbrust (Rust) both ABIs:")
for n in ["lib/arm64-v8a/libbrust.so", "lib/armeabi-v7a/libbrust.so"]:
    d = zf.read(n)
    cls, mach, exps = elf_check(d)
    print(f"  {n}: class={cls} machine={mach} exports={exps} size={len(d)}")
print("\narm64 orig libs unchanged:", all(zf.getinfo(n).CRC == zo.getinfo(n).CRC
      for n in fnames if n.startswith("lib/arm64-v8a/") and "brust" not in n))

logo = Image.open(io.BytesIO(zf.read("assets/assets/gui/dist/hbui/assets/minecraft-logo-c907bcc6d2cfac6f58fa.png")))
print("\nhbui logo in FINAL:", logo.size)
logo.save(WORK / "output" / "logo-from-final-apk.png")
splash = Image.open(io.BytesIO(zf.read("res/drawable-xxhdpi/splash_screen_logo.png")))
print("splash in FINAL:", splash.size)
splash.convert("RGBA").save(WORK / "output" / "splash-from-final-apk.png")

js = zf.read("assets/assets/gui/dist/hbui/index-4c060fc963e210aab9bc.js").decode("utf-8")
print("JS footer CxW Rust (no v/parens):", "`CxW Rust ${a.currentGameVersion.minor}.${a.currentGameVersion.patch}`" in js)
lang = zf.read("assets/assets/resource_packs/vanilla/texts/en_US.lang").decode("utf-8")
print("lang keys:", [l for l in lang.splitlines() if l.startswith(("menu.copyright", "menu.brust_version"))])
ui = parse(zf.read("assets/assets/resource_packs/vanilla/__brarchive/ui.brarchive"))
print("ui start version -> brust lang key:", '"text":"menu.brust_version"' in ui["files"]["start_screen.json"].decode("utf-8"))
tex = parse(zf.read("assets/assets/resource_packs/vanilla/__brarchive/textures/ui.brarchive"))
timg = Image.open(io.BytesIO(tex["files"]["title.png"]))
print("native title.png in FINAL:", timg.size)
timg.save(WORK / "output" / "title-from-final-apk.png")

dex = DEX(zf.read("classes.dex"))
for cls in dex.get_classes():
    if cls.get_name() == "Lsdevtech/original/ServerManager;":
        for m in cls.get_methods():
            if m.get_name() == "loadMcfix":
                outs = [ins.get_output() for ins in m.get_instructions()]
                print("dex loadMcfix loads mcfix+brust:", any('"mcfix"' in o for o in outs), any('"brust"' in o for o in outs), "| tries:", len(m.get_code().get_tries() or []))
print("VERIFY_FINAL_V3_DONE")
