# REA / BRust Edition - full rebuild pipeline v3 (logo/splash/main-menu assets -> Rust libs -> dex patch -> patch+merge -> zipalign -> sign -> verify)
$ErrorActionPreference = "Stop"
$ROOT = "C:\Users\cocodev\REA_BRust"
$BT = "C:\Android\android-sdk\build-tools\36.0.0"
$ALIGNED = "$ROOT\output\brust-aligned.apk"
$FINAL = "$ROOT\output\Minecraft-BRust-26.70-Universal.apk"
if (-not $env:BRUST_KEYSTORE_PASSWORD) { throw "Set env BRUST_KEYSTORE_PASSWORD dulu (password keystore signing)" }
if (-not $env:BRUST_KEY_PASSWORD) { $env:BRUST_KEY_PASSWORD = $env:BRUST_KEYSTORE_PASSWORD }

python "$ROOT\scripts\make_logo.py"
python "$ROOT\scripts\make_splash_logo.py"
Copy-Item "$ROOT\patched\splash-coco-arialblack.png" "$ROOT\patched\splash_screen_logo.png" -Force
python "$ROOT\scripts\make_mainmenu_assets.py"
Push-Location "$ROOT\rust\brust-native"
cargo build --release --target aarch64-linux-android
if ($LASTEXITCODE -ne 0) { throw "cargo arm64 gagal" }
cargo build --release --target armv7-linux-androideabi
if ($LASTEXITCODE -ne 0) { throw "cargo armv7 gagal" }
Pop-Location
python "$ROOT\scripts\make_libbrust_zip.py"
python "$ROOT\scripts\patch_dex.py"
python "$ROOT\scripts\verify_dex_patch.py"
python "$ROOT\scripts\patch_apk.py"
node --check "$ROOT\patched\index-patched.js"
python "$ROOT\scripts\verify_unsigned.py"

& "$BT\zipalign.exe" -f 4 "$ROOT\output\brust-unsigned.apk" $ALIGNED
if ($LASTEXITCODE -ne 0) { throw "zipalign gagal" }

& "$BT\apksigner.bat" sign --ks "$ROOT\keystore\brust.keystore" --ks-pass "env:BRUST_KEYSTORE_PASSWORD" `
  --key-pass "env:BRUST_KEY_PASSWORD" --ks-key-alias brust `
  --v1-signing-enabled false --v2-signing-enabled true --v3-signing-enabled true `
  --out $FINAL $ALIGNED
if ($LASTEXITCODE -ne 0) { throw "apksigner gagal" }

& "$BT\apksigner.bat" verify --verbose --print-certs $FINAL
& "$BT\zipalign.exe" -c 4 $FINAL
python "$ROOT\scripts\verify_final.py"
Write-Host "BUILD OK: $FINAL"
