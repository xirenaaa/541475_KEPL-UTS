# Format laporan P11b berdasarkan dokumen referensi

Referensi asli (tidak diubah):
`D:/TRPL UGM/SEM 5/PPD/PPD10-PERTEMUAN-10-541475-FalahAuladi.docx`.
SHA-256: `CDC2BD01FCE39DF70BA5E33CBF6D85801176AAE3B1EB171922DC620F33325380`.

Referensi diekspor read-only melalui Microsoft Word ke
`D:/tmp/p11b-format-revision/reference.pdf`; seluruh 20 halaman dirender
untuk pemeriksaan pola sampul, isi, gambar, tabel, dan daftar pustaka.

## Tata letak yang dipertahankan

- Kertas Letter 612 Ã— 792 pt, portrait, margin 72 pt pada empat sisi.
- Sampul Times New Roman reguler 14 pt, judul empat baris rata tengah.
- Logo UGM asli dari `word/media/image1.png`, rasio dan warna dipertahankan;
  posisi sampul sekitar x230, y210, ukuran 151 Ã— 157 pt.
- Blok identitas 12 pt: nama, NIM, kelas, dosen; label/value sejajar.
- Nama prodi, departemen, sekolah, universitas, kota, tahun di bawah sampul,
  rata tengah, 14 pt.
- Isi Times New Roman 12 pt, leading 18 pt (1,5 spasi), rata kanan-kiri,
  indentasi awal paragraf 36 pt; heading 12 pt tebal.
- Heading utama Aâ€“F: Tujuan Percobaan, Dasar Teori, Hasil dan Pembahasan,
  Tugas dan Analisis, Kesimpulan, Daftar Pustaka.
- Caption gambar rata tengah 12 pt tebal, screenshot proporsional dengan
  lebar maksimum area isi. Isi gambar tidak direkonstruksi.
- Tabel ringkas memakai garis horizontal tipis seperti referensi.
- Tidak ada header/footer dekoratif.

## Penggantian isi

Mata kuliah menjadi Konfigurasi dan Evolusi Perangkat Lunak; pertemuan
11b; topik favorit pribadi buku; dosen Galih Malela Damaraji. Nama, NIM,
kelas PL5B1, program studi, dan institusi mengikuti identitas pengguna.
Isi penambangan data hanya digunakan sebagai contoh format, tidak menjadi
instruksi pengerjaan atau fakta laporan KEPL.

## Bukti dan batasan

JPG frontend diambil langsung dari Vue yang berjalan pada Compose dengan
browser headed; JPEG diproduksi langsung saat screenshot. Screenshot
Docker diperoleh dari jendela Docker Desktop asli lalu disimpan ke JPEG
tanpa perubahan isi. PNG sumber Docker dipertahankan sebagai asal bukti.

Tes merah dijalankan ulang pada worktree commit 8e5004e; tes hijau pada
checkout fitur. File tes identik. Output CLI disimpan apa adanya.
Alat kontrol komputer mengembalikan `product policy blocks this app` saat
PowerShell ditargetkan untuk screenshot. Karena itu tidak dibuat gambar
terminal pengganti. Screenshot terminal merah/hijau perlu diambil manual;
laporan membedakan output teks yang tersedia dari gambar yang belum ada.

Enam commit fitur awal dipertahankan. Permintaan revisi format dan bukti
sesudahnya menjadi commit dokumentasi tersendiri, tanpa menulis ulang
plan atau riwayat implementasi.

## Penyelesaian bukti mandiri

Batasan PowerShell GUI diselesaikan menggunakan runner PHPUnit resmi di Test Explorer VS Code. Screenshot red-tests.jpg dan green-tests.jpg berasal dari eksekusi lokal aktual pada dua checkout dengan file tes identik. git-history.jpg memperlihatkan file output git log asli di editor VS Code. Seluruh delapan JPG kini tersedia; tidak diperlukan pengambilan manual oleh pengguna.
