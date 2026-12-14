"""Central path resolution for the BRust pipeline (local Windows + GitHub Linux CI).

WORK        repo root (parent of scripts/), overridable via BRUST_WORK
ARM64_APK   original arm64 game APK (env BRUST_ARM64_APK, else source/minecraft-26-70.apk)
V7A_APK     armeabi-v7a game APK (env BRUST_V7A_APK, else source/minecraft-1.26.70.3-armeabi-v7a.apk)
"""
import os
from pathlib import Path

WORK = Path(os.environ.get("BRUST_WORK", Path(__file__).resolve().parent.parent))
ARM64_APK = Path(os.environ.get("BRUST_ARM64_APK", WORK / "source" / "minecraft-26-70.apk"))
V7A_APK = Path(os.environ.get("BRUST_V7A_APK", WORK / "source" / "minecraft-1.26.70.3-armeabi-v7a.apk"))
