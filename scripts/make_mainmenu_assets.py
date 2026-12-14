"""v3 main-menu assets:
1. textures/ui/title.png -> MINECRAFT + Ferris crab + 'BRust Edition' (1937 wide)
2. ui.brarchive: start_screen.json + play_screen.json version labels -> 'menu.brust_version'
3. en_US.lang: menu.copyright -> '© Not affiliated with Mojang', + menu.brust_version=CxW Rust 26.70
"""
import sys, io, zipfile
from brarchive import parse, patch
from paths import WORK, ARM64_APK
from PIL import Image

PATCHED_DIR = WORK / "patched"
PATCHED_DIR.mkdir(parents=True, exist_ok=True)
z = zipfile.ZipFile(ARM64_APK)

# --- 1. title texture ---
logo = Image.open(PATCHED_DIR / "minecraft-logo-c907bcc6d2cfac6f58fa.png").convert("RGBA")
tw = 1937
th = round(tw * logo.height / logo.width)
title_new = logo.resize((tw, th), Image.LANCZOS)
buf = io.BytesIO()
title_new.save(buf, format="PNG")
title_bytes = buf.getvalue()
title_new.save(PATCHED_DIR / "title-native-brust.png")
print(f"title texture: {logo.size} -> {(tw, th)}, png bytes={len(title_bytes)}")

tex_orig = z.read("assets/assets/resource_packs/vanilla/__brarchive/textures/ui.brarchive")
tex_patched = patch(tex_orig, {"title.png": title_bytes})
open(PATCHED_DIR / "textures-ui-brarchive-patched.bin", "wb").write(tex_patched)
a0, a1 = parse(tex_orig), parse(tex_patched)
assert a1["files"]["title.png"] == title_bytes
assert all(a1["files"][k] == a0["files"][k] for k in a0["files"] if k != "title.png")
print(f"textures ui.brarchive: {len(tex_orig)} -> {len(tex_patched)} OK (others unchanged)")

# --- 2. ui.brarchive version labels ---
ui_orig = z.read("assets/assets/resource_packs/vanilla/__brarchive/ui.brarchive")
ui_arch = parse(ui_orig)

OLD_BIND = '"bindings":[{"binding_name":"#version"}]'
def patch_version_label(content: bytes, fname: str, label_old: str) -> bytes:
    txt = content.decode("utf-8")
    assert txt.count(label_old) == 1, f"{fname}: label pattern count={txt.count(label_old)}"
    txt = txt.replace(label_old, label_old.replace('"#version"', '"menu.brust_version"'))
    # drop the #version binding that would overwrite text at runtime (only within this label: unique context by anchor)
    return txt.encode("utf-8")

repls = {}
# start_screen: version panel label (top_right, inside panel with label_background)
old_start = '"text":"#version","size":["default",10],"max_size":["100%","100%"],"anchor_from":"top_right","anchor_to":"top_right","bindings":[{"binding_name":"#version"}]'
new_start = '"text":"menu.brust_version","size":["default",10],"max_size":["100%","100%"],"anchor_from":"top_right","anchor_to":"top_right","bindings":[]'
c = ui_arch["files"]["start_screen.json"].decode("utf-8")
assert c.count(old_start) == 1, f"start version label count={c.count(old_start)}"
repls["start_screen.json"] = c.replace(old_start, new_start).encode("utf-8")
print("start_screen.json version label -> menu.brust_version, bindings []")

# play_screen: bare version label (top_right)
old_play = '"version":{"type":"label","color":"$main_header_text_color","layer":2,"text":"#version","size":["default",10],"max_size":["100%","100%"],"anchor_from":"top_right","anchor_to":"top_right","bindings":[{"binding_name":"#version"}]}'
new_play = '"version":{"type":"label","color":"$main_header_text_color","layer":2,"text":"menu.brust_version","size":["default",10],"max_size":["100%","100%"],"anchor_from":"top_right","anchor_to":"top_right","bindings":[]}'
c2 = ui_arch["files"]["play_screen.json"].decode("utf-8")
assert c2.count(old_play) == 1, f"play version label count={c2.count(old_play)}"
repls["play_screen.json"] = c2.replace(old_play, new_play).encode("utf-8")
print("play_screen.json version label -> menu.brust_version, bindings []")

ui_patched = patch(ui_orig, repls)
open(PATCHED_DIR / "ui-brarchive-patched.bin", "wb").write(ui_patched)
b1 = parse(ui_patched)
for fn in repls:
    assert b1["files"][fn] == repls[fn], fn
assert all(b1["files"][k] == ui_arch["files"][k] for k in ui_arch["files"] if k not in repls)
print(f"ui.brarchive: {len(ui_orig)} -> {len(ui_patched)} OK (others unchanged)")

# --- 3. en_US.lang ---
lang = z.read("assets/assets/resource_packs/vanilla/texts/en_US.lang")
old_line = "menu.copyright=©Mojang AB".encode("utf-8")
assert lang.count(old_line) == 1, lang.count(old_line)
lang2 = lang.replace(old_line, "menu.copyright=© Not affiliated with Mojang".encode("utf-8"))
if not lang2.endswith(b"\n"):
    lang2 += b"\r\n"
lang2 += "menu.brust_version=CxW Rust 26.70\r\n".encode("utf-8")
open(PATCHED_DIR / "en_US.lang", "wb").write(lang2)
print(f"en_US.lang: {len(lang)} -> {len(lang2)} bytes; copyright + brust_version keys set")
print("MAKE_MAINMENU_ASSETS_OK")
