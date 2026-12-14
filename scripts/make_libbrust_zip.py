"""Stage Rust libbrust.so (both ABIs) into patched/libbrust-staging.zip (DEFLATED)."""
import zipfile, os
from paths import WORK

OUT = str(WORK / "patched" / "libbrust-staging.zip")
entries = [
    (str(WORK / "rust" / "brust-native" / "target" / "aarch64-linux-android" / "release" / "libbrust.so"), "lib/arm64-v8a/libbrust.so"),
    (str(WORK / "rust" / "brust-native" / "target" / "armv7-linux-androideabi" / "release" / "libbrust.so"), "lib/armeabi-v7a/libbrust.so"),
]
for src, arc in entries:
    assert os.path.exists(src), f"missing built lib: {src} (run cargo build first)"
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for src, arc in entries:
        z.write(src, arc)
        print(f"staged {arc} <- {src} ({os.path.getsize(src)} bytes)")
print("OK", OUT)
