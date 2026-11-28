# Screenshot asli P11b

Seluruh bukti gambar sudah diambil mandiri dan disimpan sebagai JPG.

- `red-tests.jpg`: screenshot jendela VS Code Test Explorer pada checkout commit 8e5004e. AC2 benar-benar gagal: mengharapkan 422 tetapi mendapat 404.
- `green-tests.jpg`: screenshot Test Results VS Code setelah menjalankan FavoriteTest. Hasilnya 11 passed, 81 assertions.
- `git-history.jpg`: screenshot editor VS Code yang membuka output asli `git log --reverse --format="%h  %s" d24e456..1893e80`. Keenam commit fitur tampak berurutan. Ini tampilan file keluaran Git, bukan jendela terminal.
- `docker-native.jpg`: jendela Docker Desktop dengan tiga container aktif.
- `frontend-three.jpg`, `frontend-limit.jpg`, `frontend-filter.jpg`, `frontend-remove.jpg`: screenshot aplikasi Compose nyata di localhost:8080.

Tes GUI menggunakan ekstensi resmi `recca0120.vscode-phpunit` versi 3.9.41, PHP 8.5.4, dan PHPUnit 12.5.40. Workspace merah menunjuk worktree sebelum implementasi; workspace hijau menunjuk backend aplikasi saat ini. Keduanya memakai file tes yang sama dan SQLite in-memory sesuai phpunit.xml. Pengaturan `PAO_DISABLE=true` hanya memilih keluaran yang dapat dibaca manusia.

Perintah `php artisan test` tetap dijalankan melalui CLI; outputnya tersedia pada red-rerun.txt dan green-rerun.txt. Bukti visual pengujian diambil dari Test Explorer yang benar-benar mengeksekusi PHPUnit lokal. Tidak ada terminal tiruan atau HTML transkrip yang digunakan dalam laporan akhir.

PNG native sumber tetap dipertahankan. Konversi PNG ke JPG hanya mengubah encoding gambar, tanpa mengganti isi atau menambahkan overlay. Screenshot frontend dihasilkan langsung sebagai JPEG. capture-manifest.json mencatat sumber, ukuran, dan hash setiap JPG.

Format PDF mengikuti contoh pengguna, menggunakan sampul UGM, Times New Roman, margin 1 inci, dan bagian A?F. Referensi aslinya tidak diubah. Jalankan ulang builder dari root repo dengan:

```powershell
python evidence/p11b/build_report.py
```

Builder memasukkan delapan JPG asli dan membangun ulang P11b_Screenshot_Asli_JPG.zip. Enam commit fitur tetap utuh; perbaikan laporan dilakukan dalam commit dokumentasi berikutnya.
