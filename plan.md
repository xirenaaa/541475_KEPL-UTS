# Rencana P11b — Favorit pribadi

Ditulis sebelum migrasi, tes fitur, dan implementasi. Baseline: `d24e456`.
Cabang: `feature/p11b-favorites`. Setiap langkah menghasilkan tepat satu
commit dengan subjek berikut; tidak ada squash atau penulisan ulang riwayat.

1. **`docs(p11b): define favorites requirements data and API plan`**
   Hasil: `PRD.md` maksimal satu halaman dengan empat bagian, `erd.md`,
   `openapi.yaml`, dan rencana ini. Selesai jika AC1–AC7 memiliki hasil
   terukur dan semua endpoint punya skema serta respons sukses/error.
2. **`feat(p11b): constrain favorites storage in database`**
   Hasil: migrasi `favorites` dan `FavoriteSchemaTest`. Selesai jika
   migrasi/rollback di SQLite serta tes NOT NULL, kedua FK, cascade,
   unique pasangan, unique slot, dan domain slot lulus; belum ada endpoint.
3. **`test(p11b): specify favorites acceptance before implementation`**
   Hasil: `FavoriteTest` yang menguji AC1–AC6 dan bukti merah.
   Selesai jika tes sudah ter-commit lalu `php artisan test
   --filter=FavoriteTest` dijalankan di laptop dan gagal karena endpoint
   belum tersedia. Simpan output asli, exit code, dan screenshot.
4. **`feat(p11b): implement authenticated favorites API`**
   Hasil: controller dan route favorit sesuai kontrak, transaksi dengan
   penguncian baris pengguna saat alokasi slot. Selesai jika tes langkah 3
   dan seluruh suite hijau tanpa mengubah file tes tersebut; simpan bukti
   hijau serta hash tes yang sama dengan langkah 3.
5. **`feat(p11b): expose personal favorites in book catalog`**
   Hasil: tombol, penghitung, filter favorit, dan penanganan error/loading
   di Vue. Selesai jika `npm run build` lulus dan alur tambah, muat ulang,
   hapus, filter, dan penolakan buku ke-4 terbukti dari frontend.
6. **`docs(p11b): record verification evidence and submission report`**
   Hasil: `evidence/p11b/`, petunjuk reproduksi, satu usulan AI yang diubah
   beserta alasannya, screenshot tes merah/hijau, git log, fitur berjalan,
   dan `P11b_541475_Falah_Auladi.pdf`. Selesai jika aplikasi dijalankan via
   Docker Compose dan bukti frontend serta laporan PDF diperiksa.
   Jika runtime Docker tidak tersedia, catat hambatan secara eksplisit;
   bukti lokal tidak boleh diberi label Docker atau diklaim memenuhi ini.

File lama di luar langkah ini tidak ikut staging. Langkah yang terhambat
dicatat apa adanya di laporan; jumlah commit tidak menyamarkan kegagalan.
