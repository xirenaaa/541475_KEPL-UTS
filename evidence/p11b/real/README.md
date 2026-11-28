# Screenshot asli dan revisi format P11b

Format PDF mengikuti dokumen contoh pengguna: sampul UGM, Times New Roman,
margin 1 inci, judul pertemuan, bagian A–F, dan caption gambar. Dokumen
contoh asli tidak diubah; hash dan ukurannya dicatat di `artifact.md`.

## JPG yang sudah tersedia

- `docker-native.jpg`: jendela Docker Desktop asli, tiga layanan aktif.
- `frontend-three.jpg`: tiga favorit berhasil ditambahkan.
- `frontend-limit.jpg`: buku keempat ditolak dengan pesan batas tiga.
- `frontend-filter.jpg`: filter tiga favorit pengguna aktif.
- `frontend-remove.jpg`: satu favorit dihapus, penghitung menjadi 2/3.

Keempat screenshot frontend diambil langsung sebagai JPEG dari browser
headed pada aplikasi Compose di localhost:8080. Screenshot Docker berasal
dari jendela native; PNG sumber dipertahankan dan hanya encoding gambarnya
diubah menjadi JPEG sesuai permintaan. Tidak ada isi gambar yang digambar
ulang, diganti, atau diberi overlay hasil pengujian.

`capture-manifest.json` mencatat ukuran, sumber, dan SHA-256. Paket JPG
ada di root repo: `P11b_Screenshot_Asli_JPG.zip`.

## Tiga screenshot terminal yang masih perlu diambil manual

Alat kontrol komputer menolak PowerShell dengan pesan
`product policy blocks this app`. Karena itu PDF tidak memasukkan gambar
terminal buatan. Tes merah/hijau sudah dieksekusi ulang melalui CLI dan
output aslinya tersimpan sebagai `red-rerun.txt` dan `green-rerun.txt`.

Pada PowerShell yang dibuka sendiri, jalankan:

```powershell
$captureScript = 'D:\TRPL UGM\SEM 5\KEPL UTS\evidence\p11b\real\capture_terminal.ps1'
& $captureScript -Mode Red
& $captureScript -Mode Green
& $captureScript -Mode History
```

Ambil screenshot setiap hasil sebelum menekan Enter. Simpan sebagai JPG:

1. `red-terminal.jpg`: AC2 gagal, mengharapkan 422 tetapi menerima 404,
   checkout terpisah pada commit `8e5004e`.
2. `green-terminal.jpg`: 11 tes favorit lulus, 81 assertion, exit code 0.
3. `git-terminal.jpg`: urutan commit dan perbandingan tes yang kosong.

Mode Red memakai worktree yang sudah disiapkan di
`D:/tmp/p11b-format-revision/red-checkout`. Cabang aplikasi aktif tidak
diubah. Setelah ketiga JPG tersedia, jalankan builder dari root repo:

```powershell
python evidence/p11b/build_report.py
```

Builder memasukkan ketiga screenshot asli tersebut secara otomatis,
memperbarui status kelengkapan dalam PDF, dan membangun ulang paket JPG.
Sebelum semuanya tersedia, bagian bukti terminal ditandai belum lengkap.
