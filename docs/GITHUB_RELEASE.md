# Release Otomatis via GitHub Actions

Workflow: `.github/workflows/build-release.yml` — build APK Universal
(arm64-v8a + armeabi-v7a, termasuk `libbrust.so` Rust), verifikasi, buat tag,
release notes otomatis, dan GitHub Release berisi APK + `SHA256SUMS.txt`.

## Sekali setup (wajib sebelum release pertama)

### 1. Secrets (Settings → Secrets and variables → Actions)

| Secret | Isi |
|---|---|
| `ANDROID_KEYSTORE_BASE64` | File `keystore/brust.keystore` di-encode base64: `base64 -w0 brust.keystore` |
| `ANDROID_KEYSTORE_PASSWORD` | Password keystore signing kamu (jangan commit password ke repo) |
| `ANDROID_KEY_PASSWORD` | Opsional — kosongkan/pakai yang sama dengan di atas |
| `ANDROID_KEY_ALIAS` | Opsional — default `brust` |

> ⚠️ Keystore menentukan signature semua rilis. Kalau hilang/di-ganti, APK
> berikutnya tidak bisa di-install menimpa versi sebelumnya. Jangan commit
> file `.keystore` ke repo (sudah di-.gitignore).

### 2. APK sumber game (tidak disimpan di repo)

Workflow butuh Minecraft 1.26.70.3 versi **arm64** dan **armeabi-v7a**.
Pilih salah satu cara (dicek berurutan oleh workflow):

1. **Input URL saat dispatch** — isi `arm64_apk_url` dan `armeabi_v7a_url`
   dengan URL unduhan langsung kedua APK.
2. **Folder `source/` di repo** — letakkan file dengan nama persis:
   - `source/minecraft-26-70.apk`
   - `source/minecraft-1.26.70.3-armeabi-v7a.apk`
   
   (cocok untuk repo privat + Git LFS; repo publik sangat tidak disarankan)
3. **GitHub Release bernama `source-apks`** — buat release (tag apa pun,
   mis. `source-apks-v1`) dan unggah kedua APK sebagai asetnya.

## Cara membuat release

| Cara | Langkah |
|---|---|
| Manual (paling aman) | Actions → **Build & Release BRust Edition** → Run workflow → isi tag bila mau (kosong = auto `v26.70-brust.N`), URL APK bila perlu, centang prerelease bila perlu |
| Push tag | `git tag v26.70-brust.5 && git push origin v26.70-brust.5` |
| Push ke main | Sertakan `[release]` di pesan commit, mis. `git commit -m "feat: ... [release]"` lalu push ke `main` |

Tag otomatis: `v26.70-brust.1`, `.2`, … (selanjutnya = tag terakhir + 1).
Release notes dibuat otomatis dari commit sejak tag sebelumnya
(`generate_release_notes`) ditambah ringkasan build (ABI, SHA-256, commit).

## Yang dilakukan workflow

1. checkout + tentukan tag → setup Python/Java/Node/Android SDK+NDK/Rust
2. unduh apktool, siapkan APK sumber, konfigurasi linker Rust ke NDK runner
3. decode keystore dari secret
4. build logo/splash/aset main menu (`make_logo.py`, `make_splash_logo.py`, `make_mainmenu_assets.py`)
5. compile Rust `libbrust.so` arm64 + arm32 (`cargo build --release`, plus `cargo test`)
6. patch dex via smali (`patch_dex.py` — `loadMcfix` juga memuat `brust`)
7. patch + gabung semua ABI (`patch_apk.py`), `node --check`, verifikasi unsigned
8. `zipalign` + sign `apksigner` (v3) + verifikasi signature/badging/isi (`verify_final.py`)
9. checksum SHA-256, upload artifact, buat tag + GitHub Release otomatis

Catatan: `build.ps1` adalah pipeline setara untuk Windows lokal.
`.cargo/config.toml` di repo berisi path linker Windows lokal — di CI
workflow menimpanya dengan path NDK Linux runner sebelum compile Rust.
