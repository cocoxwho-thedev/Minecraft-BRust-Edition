"""REA / BRust Edition - patch the APK.

Changes exactly 3 zip entries (everything else is copied byte-identical):
1. minecraft-logo-*.png      -> logo + Ferris crab riding it + 'BRust Edition'
2. index-*.js                -> logo display size 56x9.6 -> 48x16.79 rem,
                                 footer 'Mojang AB v26.70' -> 'CxW Rust (26.70)'
3. index-*.css               -> splash repositioned for the new logo,
                                 content area 24.8 -> 20.8rem (height compensation),
                                 footer pill left:0 -> right:0 (bottom-right)

Old v1 signature files (META-INF/ANDROIDD.SF/.RSA, MANIFEST.MF) are dropped;
zipalign + apksigner are run afterwards by build_apk.ps1.
"""
import struct, sys, zlib, zipfile, os

SRC = r"C:\Users\cocodev\Documents\minecraft-26-70.apk"
WORK = r"C:\Users\cocodev\REA_BRust"
PNG_NAME = "assets/assets/gui/dist/hbui/assets/minecraft-logo-c907bcc6d2cfac6f58fa.png"
JS_NAME = "assets/assets/gui/dist/hbui/index-4c060fc963e210aab9bc.js"
CSS_NAME = "assets/assets/gui/dist/hbui/index-9694a7298a901e20d2f8.css"
UNSIGNED = os.path.join(WORK, "output", "brust-unsigned.apk")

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
    replacement = "`CxW Rust (${a.currentGameVersion.minor}.${a.currentGameVersion.patch})`"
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

    for name, data in patched.items():
        orig = zin.getinfo(name)
        log(f"  {name.split('/')[-1]}: {orig.file_size} -> {len(data)} bytes (method={orig.compress_type})")
        assert orig.compress_type == zipfile.ZIP_STORED, "expected STORED for patched entries"

    sig_drop = lambda n: n.startswith("META-INF/") and n.rsplit("/", 1)[-1].rsplit(".", 1)[-1] in ("SF", "RSA", "MF", "DSA", "EC")

    central = []
    with open(SRC, "rb") as fin, open(UNSIGNED, "wb") as fout:
        new_offset = 0
        copied = replaced = dropped = 0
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
                fname = name.encode("utf-8")
                flags = info.flag_bits & ~0x08
                lh = struct.pack("<IHHHHHIIIHH",
                                 0x04034B50, info.extract_version, flags, info.compress_type,
                                 info.date_time[3] << 11 | info.date_time[4] << 5 | info.date_time[5] // 2,
                                 info.date_time[2] << 5 | info.date_time[1] | (info.date_time[0] - 1980) << 9,
                                 crc, len(data), len(data), len(fname), 0)
                fout.write(lh); fout.write(fname); fout.write(data)
                central.append((info, flags, crc, len(data), len(data), new_offset))
                new_offset += len(lh) + len(fname) + len(data)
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
        log(f"copied={copied} replaced={replaced} dropped_sig={dropped}")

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
