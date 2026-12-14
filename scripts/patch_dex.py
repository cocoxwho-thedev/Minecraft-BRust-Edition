"""Patch ServerManager.loadMcfix() in classes.dex to also load the Rust lib 'brust'.

Uses apktool (tools/apktool.jar) to disassemble/reassemble classes.dex:
  apktool d --no-res  -> edit smali -> apktool b -> extract classes.dex
Output: patched/classes-patched.dex (verified separately by verify_dex_patch.py).
"""
import subprocess, zipfile, os, sys
from paths import WORK, ARM64_APK

APKTOOL = str(WORK / "tools" / "apktool.jar")
SRC_APK = str(ARM64_APK)
OUTDIR = str(WORK / "patched" / "apktool-out")
REBUILT = str(WORK / "patched" / "apktool-rebuilt.apk")
SMALI = os.path.join(OUTDIR, "smali", "sdevtech", "original", "ServerManager.smali")

OLD = """.method public static loadMcfix()V
    .locals 1

    :try_start_0
    const-string v0, "mcfix"

    invoke-static {v0}, Ljava/lang/System;->loadLibrary(Ljava/lang/String;)V
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0

    goto :goto_0

    :catch_0
    move-exception v0

    :goto_0
    return-void
.end method"""

NEW = """.method public static loadMcfix()V
    .locals 1

    :try_start_0
    const-string v0, "mcfix"

    invoke-static {v0}, Ljava/lang/System;->loadLibrary(Ljava/lang/String;)V
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0

    goto :goto_0

    :catch_0
    move-exception v0

    :goto_0
    :try_start_1
    const-string v0, "brust"

    invoke-static {v0}, Ljava/lang/System;->loadLibrary(Ljava/lang/String;)V
    :try_end_1
    .catch Ljava/lang/Throwable; {:try_start_1 .. :try_end_1} :catch_1

    goto :goto_1

    :catch_1
    move-exception v0

    :goto_1
    return-void
.end method"""


def run(cmd):
    print(">", " ".join(cmd), flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout[-3000:])
        print(r.stderr[-3000:])
        raise SystemExit(f"command failed: {cmd[0]} ...")
    tail = (r.stdout + r.stderr).strip().splitlines()
    for line in tail[-4:]:
        print(" ", line)


def main():
    # keep a copy of the original classes.dex for verify_dex_patch.py comparisons
    with zipfile.ZipFile(SRC_APK) as z:
        open(WORK / "patched" / "classes-orig.dex", "wb").write(z.read("classes.dex"))
    run(["java", "-jar", APKTOOL, "d", "-f", "--no-res", "-o", OUTDIR, SRC_APK])
    txt = open(SMALI, encoding="utf-8").read()
    assert txt.count(OLD) == 1, f"loadMcfix smali pattern count={txt.count(OLD)}"
    open(SMALI, "w", encoding="utf-8").write(txt.replace(OLD, NEW))
    print("smali patched: loadMcfix now also loads \"brust\"")
    run(["java", "-jar", APKTOOL, "b", OUTDIR, "-o", REBUILT])
    z = zipfile.ZipFile(REBUILT)
    data = z.read("classes.dex")
    open(os.path.join(WORK, "patched", "classes-patched.dex"), "wb").write(data)
    print(f"classes-patched.dex: {len(data)} bytes")


if __name__ == "__main__":
    main()
