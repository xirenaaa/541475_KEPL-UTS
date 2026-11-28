# Bentuk data favorit pribadi

```mermaid
erDiagram
    users ||--o{ favorites : menyimpan
    books ||--o{ favorites : ditandai
    users {
        bigint id PK
        varchar name
        varchar email UK
        varchar password
    }
    books {
        bigint id PK
        varchar title
        varchar author
        varchar isbn UK
        varchar publisher "nullable"
        integer year "nullable"
        text description "nullable"
    }
    favorites {
        bigint id PK
        bigint user_id FK
        bigint book_id FK
        enum slot "1, 2, 3; NOT NULL"
    }
```

`users` dan `books` sudah ada (termasuk kolom bawaan autentikasi serta
timestamps); fitur hanya menambah `favorites`. Tidak perlu timestamp
favorit karena urutan penandaan dan riwayat bukan kebutuhan fitur.

| Kolom favorites | Bentuk dan batasan database |
| --- | --- |
| id | BIGINT auto increment, primary key, NOT NULL |
| user_id | BIGINT unsigned, NOT NULL, FK users.id, ON DELETE CASCADE |
| book_id | BIGINT unsigned, NOT NULL, FK books.id, ON DELETE CASCADE |
| slot | ENUM('1','2','3'), NOT NULL, ditentukan server |

- UNIQUE(user_id, book_id): satu buku hanya sekali per pengguna.
- UNIQUE(user_id, slot) bersama domain slot: maksimal tiga baris favorit
  per pengguna **juga ditegakkan database**, bukan hanya hitungan frontend.
- MariaDB/MySQL memakai ENUM dengan strict mode Laravel; SQLite memakai
  CHECK yang dihasilkan schema builder untuk ENUM. FK SQLite diaktifkan
  oleh konfigurasi aplikasi; kedua engine diuji sesuai runtime tersedia.
- Index FK book_id disediakan eksplisit untuk cascade/join.
- API mengambil identitas dari token, tidak menerima user_id atau slot.
  Saat tambah/hapus, transaksi mengunci baris users milik pengguna aktif
  (`SELECT ... FOR UPDATE` pada MariaDB) untuk mengurutkan permintaan
  bersamaan sebelum mencari slot kosong; unique tetap menjadi penjaga DB.
- Daftar API diurutkan berdasarkan books.id. Menghapus favorit membebaskan
  slot; menghapus buku/akun tidak meninggalkan orphan.

Migrasi baru: `backend/database/migrations/2026_11_28_000001_create_favorites_table.php`.
Rollback hanya menghapus tabel fitur, tidak menyentuh tabel buku/pengguna.
