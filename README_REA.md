# REA — Reverse Engineering Anything
## Projek BRust Edition (Minecraft Bedrock Android 26.70 → branding CxW Rust)

Status: **patch branding SELESAI & terverifikasi struktural** (zipalign + apksigner v3).
Catatan jujur: engine game-nya **belum** di-rewrite ke Rust — `libminecraftpe.so`
masih C++ asli. Patch ini adalah fase 1: identitas BRust Edition di title screen.
Rewrite penuh ke Rust adalah projek jangka panjang terpisah, tidak diklaim selesai di sini.

### Hasil akhir (v1, arm64-only — sudah digantikan v2 Universal di bagian bawah)
- `output\Minecraft-BRust-26.70.apk` (juga disalin ke `Documents\Minecraft-BRust-26.70.apk`)
  - SHA-256: `0199DF437300ED612A884EFF656D9BBB8A087E1813D6677AEB458AEBAB10211E`
  - Ukuran: 469.854.737 byte. Package tetap `sdevtech.original`, versionName `1.26.70.3`.
- Preview (MOCK composite, bukan screenshot HP): `output\preview-title-BRust.png`
  - teks splash kuning "100% Rust!" di preview hanya contoh; di game splash aslinya acak dari `splashes.json`.

### Apa saja yang ditemukan (bongkar APK)
APK `Documents\minecraft-26-70.apk` = 13.270 entry, 470.518.488 byte.
Menu/title baru bukan texture lama, melainkan web UI OreUI:
`assets/assets/gui/dist/hbui/` (React bundle + CSS).

| Kebutuhan | Lokasi asli di APK |
|---|---|
| Logo "MINECRAFT" | `hbui/assets/minecraft-logo-c907bcc6d2cfac6f58fa.png` (851×146), dirender komponen JS `rMe`/`bMe`, ukuran display dari `aMe` = 56×9.6rem |
| Teks versi kanan-bawah | komponen JS `yMe`/`SMe`: `` `© Mojang AB v${minor}.${patch}` `` → `v26.70` (versi hardcoded `"1.26.70.3"` di bundle). Di CSS aslinya pill ini `left:0;bottom:0`. |
| Splash text kuning | CSS `.cb5943…{left:55rem;top:7rem}` rotate −20° |

### Patch yang dilakukan (hanya 3 dari 13.267 entry; sisanya byte-identical)
1. **Logo PNG** (`scripts\make_logo.py`): logo asli di-upscale 3× (2553×893), ditambah:
   - Ferris, maskot Rust (crab oranye digambar programatis), **duduk menaiki huruf F/T**, kaki mencengkeram depan huruf.
   - Subtitle **`BRust Edition`** di bawah title — "BRust" oranye, "Edition" putih, font Minecraft Seven Pixel Perfect Bold **asli dari APK** (font Minecraft Ten ternyata ALL-CAPS sehingga kata "BRust" rusak jadi "BRUST" — diverifikasi dengan fonttest).
2. **JS bundle** (`index-4c060fc963e210aab9bc.js`):
   - Ukuran display logo Regular: `width:56,height:9.6` → `width:48,height:16.79` (rasio PNG baru; sedikit diperkecil agar kolom layar muat di HP kecil).
   - Footer: `` `© Mojang AB …` `` → `` `CxW Rust (${a.currentGameVersion.minor}.${a.currentGameVersion.patch})` `` → tampil **`CxW Rust (26.70)`**.
3. **CSS** (`index-9694a7298a901e20d2f8.css`):
   - Splash: `left:55rem→47.1rem`, `top:7rem→10.5rem` (mengikuti posisi logo baru).
   - Area konten di bawah logo: `height:24.8rem→20.8rem` (kompensasi tinggi logo).
   - Pill versi: `left:0→right:0` (pindah ke pojok kanan bawah).

### Repack & signing
- Signature lama (`META-INF/ANDROIDD.SF/.RSA`, `MANIFEST.MF`) dibuang; semua entry lain dicopy raw byte-identical.
- `zipalign -f 4` lalu di-sign `apksigner` (v3) dengan key projek ini:
  - Keystore: `keystore\brust.keystore`, alias `brust`, password disimpan lokal / GitHub Secrets (tidak di-commit)
  - **Jaga keystore+password ini**: tanpa itu patch berikutnya tidak bisa update-in-place.
  - Cert SHA-256: `e37f0f19e722bda0590402d6abe75b76331ff80773faf1addb51d0e5486b3193`
- Script yang bisa diulang: `scripts\make_logo.py` → `scripts\patch_apk.py` → `scripts\build.ps1`.

### Bukti verifikasi (dijalankan, bukan klaim)
- `zipfile.testzip()` final: semua 13.267 entry CRC OK; diff vs original tepat 3 entry di atas.
- `node --check` JS yang dipatch: OK (syntax valid).
- `zipalign -c 4` final: exit 0.
- `apksigner verify --verbose`: **Verifies**, v3 true, signer CN=CxW BRust Edition REA.
- `aapt2 dump badging`: identik original (package, versionCode 972607003, minSdk 28, targetSdk 36).
- Logo diekstrak dari APK FINAL (`output\logo-from-final-apk.png`) dan dilihat manual: crab + BRust Edition benar.

### Belum terverifikasi (butuh HP user)
Tidak ada device/AVD di mesin ini, jadi **belum ada bukti jalan di device**.
Posisi splash (10.5rem) dihitung dari CSS asli — perlu dicek visual di HP.
Kalau posisi splash/loading meleset di GUI scale HP-mu, kirim screenshot, kita tweak angkanya.

### Cara install di HP (hati-hati, signature berubah)
1. **Backup world dulu!** Signature baru ≠ signature APK original, Android menolak update langsung.
   Salin folder world (umumnya `Android/data/sdevtech.original/games/com.mojang/minecraftWorlds`) ke tempat aman.
2. Uninstall Minecraft yang lama, lalu install `Minecraft-BRust-26.70.apk` (izinkan "install from unknown source").
   Syarat: Android ≥9 (minSdk 28), arsitektur arm64.
3. Fitur online (Xbox sign-in, Realms, Marketplace, lisensi) **bisa gagal** karena signature/integrity tidak sama dengan rilis resmi — patch ini kosmetik title screen, mode offline/local adalah target utamanya.

### Struktur folder
```
REA_BRust\
  README_REA.md
  extracted\     logo & font asli dari APK
  patched\       logo baru, JS & CSS hasil patch
  scripts\       make_logo.py, patch_apk.py, build.ps1, verify_*.py, inspect_*.py
  output\        Minecraft-BRust-26.70.apk, preview, logo-from-final-apk.png, patch.log
  keystore\      brust.keystore
```

---

## Update v2 — Universal arm64 + armeabi-v7a, splash "CoCo X Who"

File baru: `Documents\Minecraft-BRust-26.70-Universal.apk`
- SHA-256: `02C711CC8F0109FAD3B6ABF282DC1E3E776C7CA7C3E61CB9D754575F8F2E519D` (572.099.894 byte)
- `aapt2 dump badging`: `native-code: 'arm64-v8a' 'armeabi-v7a'`, package & signature sama dengan v1 (bisa install menimpa v1, tetap backup world dulu).

### Loading screen MOJANG → CoCo X Who
Targetnya `res/drawable-xxhdpi/splash_screen_logo.png` (240×198) — wordmark putih
"MOJANG STUDIOS" pada Android Splash Screen API. Diverifikasi tidak ada texture MOJANG
kedua di resource pack (pencarian string di `ui.brarchive` hanya menemukan `title.png` dkk).
Diganti teks putih transparan "CoCo X / W h o" (Arial Black, layout mengikuti wordmark asli;
script `scripts\make_splash_logo.py`). Hasil terverifikasi dari APK final: `output\splash-from-final-apk.png`.

### Dukungan 32-bit (fat APK) — bagaimana merge dilakukan & kenapa aman
APK asli hanya berisi `lib/arm64-v8a/` (11 `.so`). Library armeabi-v7a tidak bisa dibuat
dari versi 64-bit — harus library asli hasil compile 32-bit untuk build yang sama (1.26.70.3).
Sumber yang dipakai: `source\minecraft-1.26.70.3-armeabi-v7a.apk`
(SHA-256 `E4D3BDE61B8564E4A12C85B69A8FF8F45B3B9EAEF545517D56435CD2FD34AB30`, mirror pihak ketiga —
hanya **10 file `lib/armeabi-v7a/*.so` Mojang** yang diambil, diverifikasi ELF32/machine=ARM
dan CRC di APK final identik byte-per-entry dengan sumber).

Temuan REA penting sebelum merge (pakai pyelftools + androguard):
- Kedua `libminecraftpe.so` **tidak** mereferensikan `mcfix`/`MCPELIFE` sama sekali;
  DT_NEEDED v7a bahkan tidak memuat `libpairipcore.so`.
- Mirror v7a menyuntik `libMCPELIFE.so` + dex sendiri (`checkLicense`, `loadLibrary` di `classes6.dex`).
  Library itu **di-exclude** dari merge: dex build sdevtech tidak pernah me-load-nya.
- Di dex sdevtech, `ServerManager.loadMcfix()` hanya berisi
  `try { System.loadLibrary("mcfix") } catch { return }` (dipanggil `MainActivity.onCreate`) —
  jadi absennya `libmcfix` versi v7a **tidak crash** di 32-bit, exception ditelan.
- Bypass lisensi build ini ada di Java layer: `MainActivity.checkLicense()` sudah di-patch
  menjadi `return 0`, berlaku untuk semua ABI.

Sisa ketidakpastian (jujur): fungsi native `libmcfix` di arm64 tidak punya padanan v7a di
merge ini (fungsinya tidak ter-load dari Java selain init-array library itu sendiri).
Kalau di HP 32-bit ada masalah, kirim logcat/screenshot — dari sana ketahuan apakah
mcfix perlu di-port. Belum ada device 32-bit di mesin ini untuk pengujian langsung.
Catatan: manifest dasar tetap minSdk 28, jadi HP 32-bit butuh Android 9+.

### Verifikasi v2 (dijalankan)
- `apksigner verify`: Verifies (v3). `zipalign -c 4`: exit 0. `testzip`: semua entry CRC OK.
- Diff vs original tepat: 4 entry dipatch (logo, JS, CSS, splash) + 10 lib v7a ditambahkan.
- ELF di APK final: arm64 = class 2/machine 183 (CRC identik original), v7a = class 1/machine 40 (CRC identik sumber).
- Script lama v1 disimpan sebagai `scripts\patch_apk_v1.py`; pipeline v2 ada di `scripts\build.ps1`.

---

## Update v3 — main menu asli + library Rust (dari screenshot user)

File baru (menimpa Universal v2 di Documents; v2 diarsipkan sebagai `output\...\Universal-v2.apk`):
- `Documents\Minecraft-BRust-26.70-Universal.apk` — 572.689.862 byte
- SHA-256: `1AC69DDBA531B7EC36C5520BA9E8A8C92E7BD3F7F3DDC5E6A3DF997CEBEF3E4F`

Screenshot user menunjukkan **main menu** berbeda dari brand screen v1/v2:
logo/copyright/versi di menu utama adalah layer native (`start_screen.json`
dalam `ui.brarchive` + tekstur `title.png` dalam `textures/ui.brarchive`),
sementara tombol-tombolnya overlay hbui. Patch v3 menyasar layer itu:

1. **Kanan bawah `v26.70` → `CxW Rust 26.70`**: label `start.version` di
   `start_screen.json` (dan `play.version` di `play_screen.json`) teksnya diganti
   `menu.brust_version` dan binding `#version` dikosongkan; key baru di
   `en_US.lang` = `CxW Rust 26.70`. Footer brand screen di JS juga disamakan formatnya.
2. **Kiri bawah `© Mojang AB` → `© Not affiliated with Mojang`**: nilai
   `menu.copyright` di `vanilla/texts/en_US.lang` diganti (simbol © dipertahankan seperti aslinya).
3. **BRust Edition di bawah MINECRAFT (main menu)**: `title.png` native
   (1937×333) diganti komposisi logo + crab Ferris + `BRust Edition` (1937×678)
   di dalam `textures/ui.brarchive`. Frame panel pocket 55%×18.85%x ≈ rasio tekstur
   baru (2,86 vs 2,92), ukuran huruf di layar nyaris sama dengan aslinya.
4. **Format `.brarchive` ter-reverse & terverifikasi**: header 16B + direktori
   slot 256B (nama, offset relatif @248, size @252) + data. Patch dilakukan
   secara bedah (splice data target + geser offset slot berikutnya);
   rebuild tanpa perubahan = byte-identical untuk kedua arsip
   (`scripts\brarchive.py`, `scripts\make_mainmenu_assets.py`).

### Panel pink berpanah-keatas di screenshot
Tidak ditemukan di definisi UI game mana pun yang diperiksa (hbui index JS/CSS/atlas,
`start_screen.json`/`ui_art_assets_common.json`, pencarian tekstur panah/FAB).
Kemungkinan besar itu tombol overlay bawaan HP (game turbo/dashboard mengambang),
yang tidak bisa dihapus dari dalam APK. Cara memastikan & menghilangkan:
nonaktifkan Game Turbo/Game Dashboard untuk Minecraft di Settings HP, lalu screenshot ulang.
Kalau setelah itu masih ada, kirim crop close-up-nya — akan dilacak dari data layout native (`fabQuery`).

### Library Rust asli (bukan .so pinjaman)
- Proyek: `rust\brust-native\` (Cargo, cdylib, tanpa dependensi eksternal;
  `JNI_OnLoad`, `brust_init`, `brust_version`, `brust_format_version`).
  Unit test host lolos (`cargo test`: formats_version ok).
- Compile: `aarch64-linux-android` (ELF64, 359.248 B) dan
  `armv7-linux-androideabi` (ELF32, 282.708 B) via linker NDK 30 di `.cargo/config.toml`.
- Integrasi: `classes.dex` di-patch via smali (`scripts\patch_dex.py`, apktool baksmali):
  `ServerManager.loadMcfix()` sekarang memuat `mcfix` lalu `brust`, masing-masing
  di try/catch sendiri. Terverifikasi dari dex di APK final: class/method count
  identik dengan aslinya (8958/48532), tries=2. Di logcat akan muncul tag `BRustNative`.
- **Batasan jujur**: ini bukan rewrite engine Minecraft ke Rust. Engine game
  (`libminecraftpe.so`, C++ closed-source Mojang) tidak punya source-nya untuk
  di-compile ulang; rewrite penuh berarti menulis engine baru dari nol (proyek
  jangka panjang). Library Rust di atas adalah komponen native pertama proyek ini
  yang benar-benar dibangun dari source sendiri — bukan klaim engine sudah Rust.

### Verifikasi v3 (dijalankan)
- `apksigner verify`: Verifies (v3); `zipalign -c`: exit 0; `testzip`: semua CRC OK.
- `aapt2 dump badging`: `native-code: 'arm64-v8a' 'armeabi-v7a'`.
- Diff vs original tepat: 8 entry dipatch (logo hbui, JS, CSS, splash, en_US.lang,
  kedua .brarchive, classes.dex) + 12 lib ditambahkan (10 v7a + 2 libbrust).
- Dari APK final terverifikasi ulang: lang keys, label versi start_screen,
  title.png 1937×678, ELF kedua ABI, export libbrust, dan instruksi loadMcfix di dex.
- Pipeline lengkap v3: `scripts\build.ps1`.

---

## CI/CD — GitHub Actions (build semua ABI + auto tag + auto release)

- Workflow: `.github/workflows/build-release.yml` (21→22 steps, ubuntu-latest):
  setup Python/Java/Node/Android SDK+NDK/Rust → siapkan APK sumber →
  build logo/splash/aset main-menu → compile Rust arm64+arm32 → patch dex smali →
  patch+merge semua ABI → zipalign/sign (secret) → verifikasi penuh →
  SHA256SUMS → artifact → **tag otomatis + GitHub Release** (release notes
  digenerate dari commit sejak tag terakhir + ringkasan build).
- Tag otomatis: `v26.70-brust.1`, `.2`, … dari tag terakhir; bisa di-override
  via input `version`, atau push tag manual `v*`, atau push ke main dengan
  pesan commit mengandung `[release]`. Logika auto-tag diuji lokal (4 kasus lolos).
- Script pipeline dibuat portabel (path relatif repo + env
  `BRUST_ARM64_APK`/`BRUST_V7A_APK` via `scripts\paths.py`) agar identik
  jalan di Windows lokal maupun runner Linux; font splash Linux memakai
  fallback DejaVu/Liberation Bold.
- Setup sekali (secret keystore + cara menyediakan APK sumber arm64/v7a)
  tertulis di `docs\GITHUB_RELEASE.md`. File `.keystore` & APK sumber
  **tidak** masuk repo (lihat `.gitignore`).
