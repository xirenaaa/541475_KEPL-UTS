# Favorit pribadi buku

## Masalah
Pengguna Bibliotech perlu menandai buku untuk dibaca kembali tanpa mencari
ulang di katalog. Fitur ini menambah daftar favorit pribadi yang tersimpan
di server, beserta tombol tambah/hapus dan penghitung di katalog.

## Penggunanya siapa
Pengguna yang sudah login dengan akun aplikasi perpustakaan digital.
Daftar favorit hanya milik akun yang sedang login.

## Out of scope
Peminjaman, reservasi, notifikasi, berbagi favorit, peringkat buku, dan
perubahan alur CRUD buku atau autentikasi.

## Acceptance criteria
1. **AC1:** `POST /api/favorites` dengan `book_id` valid dan slot tersedia
   menghasilkan **201**; `GET /api/favorites` menghasilkan **200** dengan
   buku tersebut, termasuk setelah halaman dimuat ulang.
2. **AC2 (aturan bisnis):** satu pengguna hanya boleh memiliki **3 buku
   favorit berbeda**. Penambahan buku berbeda ke-4 menghasilkan **422**,
   pesan `Maksimal 3 buku favorit per pengguna.`, dan jumlah tetap 3.
3. **AC3:** menambah buku yang sudah difavoritkan menghasilkan **409**
   dengan pesan `Buku sudah ada di favorit.`, termasuk ketika sudah penuh;
   tidak ada baris duplikat.
4. **AC4:** tanpa token, ketiga endpoint favorit menghasilkan **401**.
   Akun B tidak melihat atau menghapus favorit akun A; penghapusan hanya
   menyasar pasangan pengguna aktif dan buku.
5. **AC5:** `book_id` kosong, bukan integer, atau tidak ada menghasilkan
   **422** dan `errors.book_id`, tanpa menyimpan favorit.
6. **AC6:** `DELETE /api/favorites/{book}` untuk buku yang ada menghasilkan
   **204** tanpa body (juga jika belum difavoritkan). Slot dapat dipakai
   lagi; ID buku tidak ada menghasilkan **404**. Menghapus buku/akun
   menghapus favorit terkait melalui foreign key.
7. **AC7:** katalog menampilkan `Favorit saya: n/3`, tombol `Favoritkan` /
   `Hapus favorit`, filter `Hanya favorit saya`, dan pesan error dari API.
   Tombol dinonaktifkan selama permintaan berjalan; kegagalan tidak
   menambah penghitung atau mengubah status buku menjadi favorit.
