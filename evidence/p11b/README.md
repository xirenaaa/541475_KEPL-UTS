# Bukti P11b — Favorit pribadi buku

## Revisi format dan screenshot JPG

Laporan terbaru mengikuti format dokumen contoh pengguna: sampul UGM,
Times New Roman, margin 1 inci, dan bagian A–F. Semua screenshot yang
dipakai pada laporan terbaru berada di `real/` dalam format **JPEG asli**:
frontend dari browser headed pada aplikasi Compose nyata dan Docker dari
jendela native. Gambar HTML transkrip pada laporan awal tidak dipakai lagi.

Pengambilan ulang AC2 merah pada worktree commit `8e5004e` benar-benar
menghasilkan 422 yang diharapkan tetapi 404 yang diterima. Pengambilan
ulang hijau menghasilkan 11 tes lulus / 81 assertion. Lognya disimpan di
`real/red-rerun.txt` dan `real/green-rerun.txt`; file tes tetap sama.

**Belum lengkap untuk bukti terminal:** alat kontrol komputer menolak
PowerShell dengan `product policy blocks this app`. Screenshot terminal
merah, hijau, dan git log perlu diambil manual. Simpan sebagai
`real/red-terminal.jpg`, `real/green-terminal.jpg`, dan `real/git-terminal.jpg`.
Builder akan memasukkan screenshot asli tersebut setelah tersedia.
Laporan terbaru menyatakan kekurangan ini; tidak ada gambar terminal tiruan.

Enam commit fitur awal tetap dipertahankan. Perubahan laporan sesudah
permintaan revisi menjadi commit dokumentasi tambahan, bukan perubahan
retrospektif pada rencana atau tes. Bagian di bawah mencatat bukti awal.

Repository penyerahan:
https://github.com/xirenaaa/541475_KEPL-UTS/tree/feature/p11b-favorites

Laporan: [P11b_541475_Falah_Auladi.pdf](../../P11b_541475_Falah_Auladi.pdf).
Identitas: Falah Auladi, NIM 24/541475/SV/24912.

## Urutan yang benar-benar dijalankan

| Langkah plan.md | Commit | Hasil |
| --- | --- | --- |
| 1 dokumen | `2d8ed74` | PRD, ERD, OpenAPI, plan masuk lebih dahulu |
| 2 bentuk data | `6fa741f` | Migrasi dan 12 tes constraint SQLite lulus |
| 3 tes dulu | `8e5004e` | File FavoriteTest di-commit, lalu tes dijalankan: 10 gagal, 1 lulus |
| 4 API | `0e1ecbd` | Tes yang sama: 11 lulus, 81 assertion; suite: 34 lulus, 121 assertion |
| 5 frontend | `e77ec01` | Build dan uji browser frontend Compose lulus |
| 6 bukti | commit yang memuat file ini | PDF, screenshot, transkrip, dan skrip reproduksi |

Screenshot `git-log.png` diambil sebelum commit laporan (langkah 6), sehingga
memuat lima commit terdahulu. Commit laporan tidak dapat memuat screenshot
hash dirinya sendiri. Riwayat lengkap enam commit tersedia lewat GitHub atau:

```powershell
git log --reverse --oneline d24e456..HEAD
git diff 8e5004e HEAD -- backend/tests/Feature/FavoriteTest.php
```

Perintah kedua harus kosong. Hash SHA-256 file tes saat merah dan hijau sama:
`50A9CA58E9A3D61111F9BD5090CFC45A7D9D1583C3E2E03F963750F9443118DE`.

## Bukti tes di laptop

`red.txt` dan `green.txt` adalah output asli `php artisan test` di laptop,
bukan hasil yang ditulis manual. `red.png`/`green.png` merupakan screenshot
**tampilan HTML transkrip tersebut**, bukan screenshot terminal interaktif.
Label ini juga dicantumkan dalam PDF. Seluruh output dan assertion asli
tersedia dalam file teks; HTML hanya mengatur keterbacaan.

- Merah: AC2 mengharapkan 422 tetapi menerima 404 karena route belum ada;
  exit code 1. Tes ID buku tidak ada kebetulan sudah lulus dengan 404.
- Hijau: 11 tes API lulus, 81 assertion, exit code 0; tes tidak diubah.
- `suite.txt`: seluruh suite 34 tes lulus, 121 assertion.
- `test-hash-red.txt` dan `test-hash-green.txt`: hash file yang sama.
- `document-checks.txt`: YAML dan referensi kontrak valid, PRD tercetak pada
  satu halaman A4 (font 10,5 pt, margin 18 mm).

Untuk menjalankan suite pada PHP laptop dengan `pdo_sqlite`:

```powershell
cd backend
composer install
# Jika .env belum ada: Copy-Item .env.example .env; php artisan key:generate
$env:PAO_DISABLE='true'
php artisan test --filter=FavoriteTest --colors=never
php artisan test --colors=never
```

`PAO_DISABLE` hanya memilih tampilan PHPUnit yang mudah dibaca manusia,
bukan mengubah tes atau assertion. phpunit.xml memakai SQLite in-memory.

Untuk mengulang kondisi merah tanpa merusak checkout aktif, buat worktree
terpisah pada commit tes `8e5004e`, jalankan `composer install`, siapkan
`.env` dari contoh dan `php artisan key:generate`, lalu jalankan perintah
tes di atas. Endpoint belum ada pada commit tersebut.

## Menjalankan fitur dengan Docker Compose

Siapkan `.env` root mengikuti `.env.example` jika belum ada. Jangan commit
file rahasia ini. Dari root repo:

```powershell
docker compose up -d --build db backend frontend
docker compose ps
```

Buka **http://localhost:8080**. Akun seed yang benar menurut DatabaseSeeder:
`admin@perpustakaan.com` / `password123`; atau buat akun sendiri lewat Daftar.
Untuk demo batas tiga, katalog memerlukan sedikitnya empat buku. Seeder
menyiapkan tiga; tambah buku keempat lewat tombol Tambah Buku.

1. Favoritkan tiga buku: penghitung menjadi 3/3.
2. Favoritkan buku berbeda keempat: pesan batas tiga tampil, penghitung
   tetap 3/3, respons POST 422 pada Network browser.
3. Muat ulang: tiga favorit tetap ada.
4. Centang Hanya favorit saya: daftar hanya memuat tiga buku.
5. Hapus satu favorit: respons 204, daftar/hitung menjadi dua.
6. Lepas filter lalu favoritkan buku keempat: berhasil 201 menjadi 3/3.

`verify_frontend.cjs` menjalankan alur ini di browser headless dengan API
nyata, tanpa mock. Skrip membuat akun demo baru dan memastikan katalog
memiliki empat buku; data demo disimpan di database Compose. Ia tidak
mengubah favorit akun lain. Dependensi `puppeteer-core` sudah ada di repo.
Path Brave pada skrip disesuaikan bila laptop menggunakan browser berbeda.

```powershell
cd frontend
npm ci
npm run build
cd ..
node evidence/p11b/verify_frontend.cjs
Get-Content -Raw evidence/p11b/verify_database.php | docker compose exec -T backend php
```

Verifikasi database menggunakan transaksi yang di-rollback. Jangan
menjalankan `RefreshDatabase` atau suite PHPUnit pada database aplikasi
yang berisi data; suite laptop sudah menggunakan SQLite in-memory.

Bukti runtime: `docker-compose-build.txt`, `docker-status.txt`,
`migration-status.txt`, `mariadb-constraints.txt`, `frontend-results.json`,
`frontend-uat.txt`, dan screenshot `frontend-*.png`.

## Satu usulan AI yang diubah

**Usulan:** nonaktifkan semua tombol Favoritkan setelah mencapai tiga.
**Alasan diubah:** pengguna perlu memahami alasan penolakan server dan
frontend bukan penjaga aturan bisnis API. Usulan ini dibahas dan ditolak
dalam percakapan pengerjaan sebelum frontend diimplementasikan.
**Pengganti:** tombol tetap mengirim permintaan saat penuh; API memberi
422 dengan pesan jelas, UI tidak menambah hitungan/status, dan database
menegakkan batas melalui tiga slot unik. Tombol dinonaktifkan hanya saat
memuat data favorit atau menunggu respons.

## Penjelasan kode untuk dipelajari

- `PRD.md` adalah sumber AC1–AC7; kontrak HTTP ada di `openapi.yaml`.
- Migrasi membuat satu tabel penghubung pengguna dan buku. Slot hanya
  1–3 dan unik per pengguna, sehingga batas tiga juga berlaku di database.
- `FavoriteController::store` memvalidasi buku, mengunci baris pengguna
  dalam transaksi, memeriksa duplikat dahulu (409), memilih slot kosong,
  lalu menyimpan (201) atau menolak kapasitas (422).
- `index` dan `destroy` selalu memfilter user_id dari token. Mengirim
  user_id milik akun lain tidak dapat memindahkan kepemilikan favorit.
- `BooksPage.vue` memperbarui status hanya setelah respons sukses, serta
  mengambil ulang favorit dari server saat halaman dimuat.
- `FavoriteTest` memeriksa perilaku HTTP dan efek database;
  `FavoriteSchemaTest` mencoba menyimpan data invalid langsung ke DB.

## Catatan mesin dan pembuatan laporan

Docker Desktop 4.100.1 dipasang dari vendor resmi atas izin pengguna.
Startup awal terhambat karena C: penuh. Installer dan cadangan disk
percobaan dipindah ke `D:/tmp/p11b-docker-install`; disk data Docker yang
baru ditempatkan di `D:/DockerData/P11b/disk`, melalui junction dari lokasi
bawaannya. Engine akhirnya berjalan tanpa reboot Windows. Tidak ada file
pribadi yang dihapus. Langkah instalasi mengacu pada
[dokumentasi Docker](https://docs.docker.com/desktop/setup/install/windows-install/).

Laporan dibuat dari bukti yang sudah ada, bukan menghasilkan ulang tes
merah pada kode yang sudah hijau. Skrip `prepare_views.py` menyiapkan HTML
log, `render_cli_evidence.cjs` mengambil screenshot transkrip, dan
`build_report.py` menyusun PDF. Skrip Python memerlukan PyYAML, ReportLab,
dan PyMuPDF; dependensi ini hanya untuk laporan, bukan aplikasi.

```powershell
python evidence/p11b/validate_documents.py
python evidence/p11b/prepare_views.py
node evidence/p11b/render_cli_evidence.cjs
python evidence/p11b/build_report.py
```

Builder merender setiap halaman PDF menjadi PNG untuk pemeriksaan visual
di `D:/tmp/p11b-pdf-qa`. Screenshot UI tidak dimodifikasi atau dibuat ulang
secara ilustratif. File tugas lama yang sudah ada tidak dimasukkan ke commit.
