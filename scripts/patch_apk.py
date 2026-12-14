"""REA / BRust Edition - patch the APK. (v3: + main menu + Rust native lib)

Patched entries (everything else copied byte-identical):
1. minecraft-logo-*.png      -> logo + Ferris crab riding it + 'BRust Edition' (brand screen)
2. index-*.js                -> logo display 48x16.79rem, footer -> 'CxW Rust 26.70'
3. index-*.css               -> splash reposition, content height, footer right:0
4. splash_screen_logo.png    -> Android splash 'MOJANG STUDIOS' -> 'CoCo X Who'
5. vanilla/texts/en_US.lang  -> menu.copyright='© Not affiliated with Mojang',
                                + menu.brust_version='CxW Rust 26.70'
6. vanilla/__brarchive/ui.brarchive
                             -> start_screen/play_screen version labels use
                                menu.brust_version with no #version binding
7. vanilla/__brarchive/textures/ui.brarchive
                             -> title.png = MINECRAFT + crab + 'BRust Edition' (main menu logo)
8. classes.dex               -> ServerManager.loadMcfix also loads "brust" (Rust lib, own try/catch)

Plus added entries:
- 10 genuine armeabi-v7a native libraries (same build 1.26.70.3, ELF32 verified)
  into lib/armeabi-v7a/ (mirror's libMCPELIFE.so excluded: never loaded by this dex;
  sdevtech dex loads 'mcfix' in try/catch and patches checkLicense() at Java level).
- libbrust.so for arm64-v8a + armeabi-v7a, compiled from rust/brust-native (Rust).

Old signature files (META-INF/ANDROIDD.SF/.RSA, MANIFEST.MF) are dropped;
zipalign + apksigner are run afterwards by build.ps1.
"""
import struct, sys, zlib, zipfile, os
from paths import WORK, ARM64_APK, V7A_APK

SRC = str(ARM64_APK)
PNG_NAME = "assets/assets/gui/dist/hbui/assets/minecraft-logo-c907bcc6d2cfac6f58fa.png"
JS_NAME = "assets/assets/gui/dist/hbui/index-4c060fc963e210aab9bc.js"
CSS_NAME = "assets/assets/gui/dist/hbui/index-9694a7298a901e20d2f8.css"
SPLASH_NAME = "res/drawable-xxhdpi/splash_screen_logo.png"
LANG_NAME = "assets/assets/resource_packs/vanilla/texts/en_US.lang"
UIBR_NAME = "assets/assets/resource_packs/vanilla/__brarchive/ui.brarchive"
TEXUI_NAME = "assets/assets/resource_packs/vanilla/__brarchive/textures/ui.brarchive"
DEX_NAME = "classes.dex"
V7_SRC = str(V7A_APK)
BRUST_ZIP = str(WORK / "patched" / "libbrust-staging.zip")
UNSIGNED = str(WORK / "output" / "brust-unsigned.apk")

LOG = []
def log(msg):
    print(msg, flush=True)
    LOG.append(msg)


def patch_js(txt: str) -> str:
    old1 = "aMe={[nMe.Regular]:{width:56,height:9.6,src:eMe}"
    new1 = "aMe={[nMe.Regular]:{width:48,height:16.79,src:eMe}"
    assert txt.count(old1) == 1, f"aMe pattern count={txt.count(old1)}"
    txt = txt.replace(old1, new1)
    log("  JS: logo display 56x9.6 -> 48x16.79rem")

    # footer: `© Mojang AB ${IIFE}${GO(e)}`  ->  `CxW Rust (${minor}.${patch})`
    start = txt.find("`© Mojang AB")
    assert start != -1, "footer start not found"
    end_marker = "`,[a],[n]);return t.createElement(\"fast-div\""
    end = txt.find(end_marker, start)
    assert end != -1, "footer end not found"
    segment = txt[start:end + 1]
    assert "currentGameVersion" in segment and "Mojang AB" in segment, segment[:200]
    replacement = "`CxW Rust ${a.currentGameVersion.minor}.${a.currentGameVersion.patch}`"
    txt = txt[:start] + replacement + txt[end + 1:]
    log(f"  JS: footer replaced ({len(segment)} chars -> {len(replacement)}): {replacement}")
    assert "Mojang AB" not in txt
    return txt


def patch_css(txt: str) -> str:
    old_splash = ".cb59432779012f312175{display:flex;justify-content:center;left:55rem;position:absolute;text-align:center;top:7rem;"
    new_splash = ".cb59432779012f312175{display:flex;justify-content:center;left:47.1rem;position:absolute;text-align:center;top:10.5rem;"
    assert txt.count(old_splash) == 1, f"splash count={txt.count(old_splash)}"
    txt = txt.replace(old_splash, new_splash)
    log("  CSS: splash left 55->47.1rem, top 7->10.5rem")

    old_cc = ".cc22c7918e2992b93e25{align-items:center;flex-direction:column;flex-shrink:0;height:24.8rem;"
    new_cc = ".cc22c7918e2992b93e25{align-items:center;flex-direction:column;flex-shrink:0;height:20.8rem;"
    assert txt.count(old_cc) == 1, f"cc22 count={txt.count(old_cc)}"
    txt = txt.replace(old_cc, new_cc)
    log("  CSS: content area height 24.8 -> 20.8rem")

    old_ft = ".b2c4d177c8d52527d520{background-color:#242425;color:#ffffff;left:0;"
    new_ft = ".b2c4d177c8d52527d520{background-color:#242425;color:#ffffff;right:0;"
    assert txt.count(old_ft) == 1, f"footer css count={txt.count(old_ft)}"
    txt = txt.replace(old_ft, new_ft)
    log("  CSS: footer pill left:0 -> right:0 (bottom-right)")
    return txt


def main():
    os.makedirs(os.path.dirname(UNSIGNED), exist_ok=True)
    zin = zipfile.ZipFile(SRC)
    log(f"source entries: {len(zin.infolist())}")

    patched = {}
    patched[PNG_NAME] = open(os.path.join(WORK, "patched", os.path.basename(PNG_NAME)), "rb").read()
    js = zin.read(JS_NAME).decode("utf-8")
    js_new = patch_js(js)
    open(os.path.join(WORK, "patched", "index-patched.js"), "wb").write(js_new.encode("utf-8"))
    patched[JS_NAME] = js_new.encode("utf-8")
    css = zin.read(CSS_NAME).decode("utf-8")
    css_new = patch_css(css)
    open(os.path.join(WORK, "patched", "index-patched.css"), "wb").write(css_new.encode("utf-8"))
    patched[CSS_NAME] = css_new.encode("utf-8")
    patched[SPLASH_NAME] = open(os.path.join(WORK, "patched", "splash_screen_logo.png"), "rb").read()
    log("  splash_screen_logo.png: 'MOJANG STUDIOS' -> 'CoCo X Who' (240x198, white/transparent)")
    patched[LANG_NAME] = open(os.path.join(WORK, "patched", "en_US.lang"), "rb").read()
    log("  en_US.lang: menu.copyright -> '© Not affiliated with Mojang', +menu.brust_version")
    patched[UIBR_NAME] = open(os.path.join(WORK, "patched", "ui-brarchive-patched.bin"), "rb").read()
    log("  ui.brarchive: start/play version labels -> menu.brust_version (bindings [])")
    patched[TEXUI_NAME] = open(os.path.join(WORK, "patched", "textures-ui-brarchive-patched.bin"), "rb").read()
    log("  textures/ui.brarchive: title.png -> MINECRAFT + crab + BRust Edition")
    patched[DEX_NAME] = open(os.path.join(WORK, "patched", "classes-patched.dex"), "rb").read()
    log("  classes.dex: ServerManager.loadMcfix also loads \"brust\" (Rust lib)")

    for name, data in patched.items():
        orig = zin.getinfo(name)
        log(f"  {name.split('/')[-1]}: {orig.file_size} -> {len(data)} bytes (method={orig.compress_type})")
        assert orig.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED), f"unexpected method {orig.compress_type} for {name}"

    sig_drop = lambda n: n.startswith("META-INF/") and n.rsplit("/", 1)[-1].rsplit(".", 1)[-1] in ("SF", "RSA", "MF", "DSA", "EC")

    z7 = zipfile.ZipFile(V7_SRC)
    zb = zipfile.ZipFile(BRUST_ZIP)
    central = []
    with open(SRC, "rb") as fin, open(V7_SRC, "rb") as fin7, open(BRUST_ZIP, "rb") as finb, open(UNSIGNED, "wb") as fout:
        new_offset = 0
        copied = replaced = dropped = added_libs = 0
        for info in zin.infolist():
            name = info.filename
            if sig_drop(name):
                dropped += 1
                continue
            if info.flag_bits & 0x08:
                raise SystemExit(f"data descriptor flag on {name} - raw copy unsupported, aborting")

            if name in patched:
                data = patched[name]
                crc = zlib.crc32(data) & 0xFFFFFFFF
                if info.compress_type == zipfile.ZIP_DEFLATED:
                    co = zlib.compressobj(9, zlib.DEFLATED, -15)
                    payload = co.compress(data) + co.flush()
                else:
                    payload = data
                fname = name.encode("utf-8")
                flags = info.flag_bits & ~0x08
                lh = struct.pack("<IHHHHHIIIHH",
                                 0x04034B50, info.extract_version, flags, info.compress_type,
                                 info.date_time[3] << 11 | info.date_time[4] << 5 | info.date_time[5] // 2,
                                 info.date_time[2] << 5 | info.date_time[1] | (info.date_time[0] - 1980) << 9,
                                 crc, len(payload), len(data), len(fname), 0)
                fout.write(lh); fout.write(fname); fout.write(payload)
                central.append((info, flags, crc, len(payload), len(data), new_offset))
                new_offset += len(lh) + len(fname) + len(payload)
                replaced += 1
            else:
                # raw-copy local header + compressed data verbatim
                fin.seek(info.header_offset)
                lh = fin.read(30)
                sig, = struct.unpack("<I", lh[:4])
                assert sig == 0x04034B50, name
                fnlen, extralen = struct.unpack("<HH", lh[26:30])
                total = 30 + fnlen + extralen + info.compress_size
                fin.seek(info.header_offset)
                remaining = total
                while remaining > 0:
                    chunk = fin.read(min(8 << 20, remaining))
                    fout.write(chunk)
                    remaining -= len(chunk)
                central.append((info, info.flag_bits, info.CRC, info.compress_size, info.file_size, new_offset))
                new_offset += total
                copied += 1

        # --- merge extra libs (raw copy): genuine armeabi-v7a libs + our Rust libbrust.so ---
        for src_zip, src_fin, prefix, exclude in [
            (z7, fin7, "lib/armeabi-v7a/", "MCPELIFE"),
            (zb, finb, "lib/", None),
        ]:
            for info7 in src_zip.infolist():
                name7 = info7.filename
                if not name7.startswith(prefix):
                    continue
                if exclude and exclude in name7:
                    log(f"  excluded mirror-injected {name7} (never loaded by this build's dex)")
                    continue
                if info7.flag_bits & 0x08:
                    raise SystemExit(f"data descriptor flag on extra entry {name7} - aborting")
                src_fin.seek(info7.header_offset)
                lh = src_fin.read(30)
                sig, = struct.unpack("<I", lh[:4])
                assert sig == 0x04034B50, name7
                fnlen, extralen = struct.unpack("<HH", lh[26:30])
                total = 30 + fnlen + extralen + info7.compress_size
                src_fin.seek(info7.header_offset)
                remaining = total
                while remaining > 0:
                    chunk = src_fin.read(min(8 << 20, remaining))
                    fout.write(chunk)
                    remaining -= len(chunk)
                central.append((info7, info7.flag_bits, info7.CRC, info7.compress_size, info7.file_size, new_offset))
                new_offset += total
                added_libs += 1
        log(f"copied={copied} replaced={replaced} dropped_sig={dropped} added_libs={added_libs}")

        cd_start = new_offset
        for info, flags, crc, csize, usize, off in central:
            fname = info.filename.encode("utf-8")
            comment = info.comment or b""
            dos_time = info.date_time[3] << 11 | info.date_time[4] << 5 | info.date_time[5] // 2
            dos_date = info.date_time[2] << 5 | info.date_time[1] | (info.date_time[0] - 1980) << 9
            ch = struct.pack("<IHHHHHHIIIHHHHHII",
                             0x02014B50, (info.create_system << 8) | info.create_version,
                             info.extract_version, flags, info.compress_type, dos_time, dos_date,
                             crc, csize, usize, len(fname), 0, len(comment), 0, info.internal_attr,
                             info.external_attr, off)
            fout.write(ch); fout.write(fname); fout.write(comment)
            new_offset += len(ch) + len(fname) + len(comment)

        cd_size = new_offset - cd_start
        eocd = struct.pack("<IHHHHIIH", 0x06054B50, 0, 0, len(central), len(central),
                           cd_size, cd_start, len(zin.comment))
        fout.write(eocd); fout.write(zin.comment)

    log(f"unsigned written: {UNSIGNED} ({os.path.getsize(UNSIGNED)} bytes)")
    open(os.path.join(WORK, "output", "patch.log"), "w", encoding="utf-8").write("\n".join(LOG))
    print("OK")


if __name__ == "__main__":
    main()
