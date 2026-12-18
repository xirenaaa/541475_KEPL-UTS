"""Rebuild the P11b PDF using the supplied PPD report's page and type system.

Screenshots come from live native Test Explorer, Git output in VS Code,
Docker Desktop, and the running Compose frontend.
"""
from pathlib import Path
import hashlib
import json
import re
import subprocess
from datetime import datetime, timezone
from zipfile import ZipFile, ZIP_DEFLATED
from xml.sax.saxutils import escape

import pymupdf as fitz
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, KeepTogether,
    Table, TableStyle, Preformatted,
)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / 'P11b_541475_Falah_Auladi.pdf'
QA = Path('D:/tmp/p11b-format-revision/report-render')
QA.mkdir(parents=True, exist_ok=True)
pdfmetrics.registerFont(TTFont('TNR', 'C:/Windows/Fonts/times.ttf'))
pdfmetrics.registerFont(TTFont('TNRBold', 'C:/Windows/Fonts/timesbd.ttf'))
pdfmetrics.registerFontFamily('TNR', normal='TNR', bold='TNRBold')
styles = {
    'body': ParagraphStyle('body', fontName='TNR', fontSize=12, leading=18,
                           alignment=TA_JUSTIFY, firstLineIndent=36, spaceAfter=6),
    'plain': ParagraphStyle('plain', fontName='TNR', fontSize=12, leading=18, spaceAfter=6),
    'heading': ParagraphStyle('heading', fontName='TNRBold', fontSize=12, leading=15,
                              spaceBefore=10, spaceAfter=6, keepWithNext=True),
    'sub': ParagraphStyle('sub', fontName='TNRBold', fontSize=12, leading=15,
                          spaceBefore=6, spaceAfter=6, keepWithNext=True),
    'center': ParagraphStyle('center', fontName='TNR', fontSize=12, leading=18,
                             alignment=TA_CENTER, spaceAfter=6),
    'caption': ParagraphStyle('caption', fontName='TNRBold', fontSize=12, leading=15,
                              alignment=TA_CENTER, spaceBefore=6, spaceAfter=10),
    'cell': ParagraphStyle('cell', fontName='TNR', fontSize=10, leading=13),
    'code': ParagraphStyle('code', fontName='Courier', fontSize=8.5, leading=11,
                           alignment=TA_LEFT, spaceAfter=8),
}
story = [Spacer(1, 600), PageBreak()]
figure_count = 0
pending = [name for name in ['red-tests.jpg', 'green-tests.jpg', 'git-history.jpg']
           if not (HERE / name).exists()]


def para(text, kind='body'):
    story.append(Paragraph(text, styles[kind]))


def figure(name, title, max_height=260):
    global figure_count
    image = Image(str(HERE / name))
    factor = min(468 / image.imageWidth, max_height / image.imageHeight)
    image.drawWidth = image.imageWidth * factor
    image.drawHeight = image.imageHeight * factor
    figure_count += 1
    caption = Paragraph(f'Gambar {figure_count}. {title}', styles['caption'])
    story.append(KeepTogether([image, caption]))


def table(rows, widths):
    data = [[Paragraph(escape(str(value)), styles['cell']) for value in row] for row in rows]
    item = Table(data, colWidths=widths, repeatRows=1, hAlign='CENTER')
    item.setStyle(TableStyle([
        ('LINEABOVE', (0, 0), (-1, 0), .6, colors.black),
        ('LINEBELOW', (0, 0), (-1, 0), .4, colors.black),
        ('LINEBELOW', (0, -1), (-1, -1), .6, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(KeepTogether([item, Spacer(1, 8)]))


def output_text(name):
    raw = (HERE / name).read_bytes()
    return raw.decode('utf-16' if raw.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig')


def terminal_evidence(name, caption, fallback):
    if (HERE / name).exists():
        figure(name, caption, 265)
    else:
        para(fallback, 'plain')


def cover(canvas, doc):
    canvas.setFont('TNR', 14)
    for y, text in zip([84, 108, 132, 156], [
        'LAPORAN PRAKTIKUM',
        'KONFIGURASI DAN EVOLUSI PERANGKAT LUNAK',
        'PERTEMUAN 11b',
        '[PENGEMBANGAN FITUR FAVORIT PRIBADI BUKU]',
    ]):
        canvas.drawCentredString(306, 792-y, text)
    canvas.drawImage(str(HERE / 'ugm-logo.png'), 230.26, 792-366.6, width=150.9,
                     height=156.6, preserveAspectRatio=True, mask='auto')
    canvas.setFont('TNR', 12)
    canvas.drawCentredString(306, 792-419, 'Disusun oleh:')
    for y, label, value in [
        (439, 'Nama', 'Falah Auladi'), (459, 'NIM', '24/541475/SV/24912'),
        (479, 'Kelas', 'PL5B1'), (499, 'Dosen Pengampu', 'Galih Malela Damaraji'),
    ]:
        canvas.drawString(185.42, 792-y, label)
        canvas.drawString(284.69, 792-y, ': ' + value)
    canvas.setFont('TNR', 14)
    for y, text in zip([588, 610, 632, 654, 676, 698], [
        'PROGRAM STUDI D-IV TEKNOLOGI REKAYASA PERANGKAT LUNAK',
        'DEPARTEMEN TEKNIK ELEKTRO DAN INFORMATIKA',
        'SEKOLAH VOKASI', 'UNIVERSITAS GADJAH MADA', 'YOGYAKARTA', '2026',
    ]):
        canvas.drawCentredString(306, 792-y, text)


para('PERTEMUAN 11b', 'center')
para('[PENGEMBANGAN FITUR FAVORIT PRIBADI BUKU]', 'center')
para('A. Tujuan Percobaan', 'heading')
for item in [
    '1. Menambahkan satu fitur kecil berupa favorit pribadi pada aplikasi perpustakaan digital Bibliotech.',
    '2. Menerapkan urutan kebutuhan, bentuk data, kontrak API, rencana, tes, implementasi, dan pembuktian.',
    '3. Membuktikan batas maksimal tiga favorit melalui tes yang ditulis sebelum implementasi.',
    '4. Menjalankan fitur melalui Docker Compose dan memeriksa perilakunya dari frontend.',
]:
    para(item, 'plain')
para('B. Dasar Teori', 'heading')
para('1. Kebutuhan yang Dapat Diuji', 'sub')
para('PRD mendefinisikan masalah, pengguna, batas ruang lingkup, dan acceptance criteria. '
     'Pada fitur ini, aturan bisnisnya adalah maksimal tiga buku favorit berbeda per pengguna. '
     'Hasil yang diharapkan dinyatakan secara terukur: penambahan buku keempat menghasilkan '
     'HTTP 422 dan jumlah favorit tetap tiga.')
para('2. Integritas Data dan Kontrak API', 'sub')
para('Tabel favorites menghubungkan pengguna dengan buku. Foreign key mencegah data yatim; '
     'constraint unique mencegah pasangan pengguna-buku yang berulang. Domain slot 1–3 '
     'dan slot unik per pengguna juga menegakkan batas kapasitas pada database. '
     'Kontrak OpenAPI menjelaskan masukan, keluaran, autentikasi, serta status respons endpoint.')
para('3. Pengujian Sebelum Implementasi', 'sub')
para('Tes ditulis sebelum endpoint dibuat. Pada kondisi merah, tes AC2 mengharapkan 422 '
     'tetapi menerima 404. Setelah controller dan route ditambahkan, tes yang sama lulus. '
     'File tes tidak dilonggarkan atau diganti untuk memperoleh hasil hijau.')

para('C. Hasil dan Pembahasan', 'heading')
para('1. Kebutuhan dan Ruang Lingkup Fitur', 'sub')
para('Pengguna yang sudah login dapat menandai buku, melihat favoritnya, menyaring katalog, '
     'dan menghapus favorit. Daftar disimpan pada server dan tetap tersedia setelah halaman '
     'dimuat ulang. Peminjaman, reservasi, notifikasi, dan berbagi favorit berada di luar lingkup.')
table([
    ['AC', 'Kondisi dan hasil yang diharapkan'],
    ['AC1', 'Buku valid disimpan dengan 201 dan terlihat kembali melalui GET 200.'],
    ['AC2', 'Buku berbeda keempat ditolak 422; jumlah tetap tiga.'],
    ['AC3', 'Buku duplikat ditolak 409, termasuk ketika kapasitas penuh.'],
    ['AC4', 'Tanpa token mendapat 401; favorit akun lain tidak dapat dibaca atau dihapus.'],
    ['AC5', 'book_id kosong, tidak valid, atau tidak ada mendapat 422.'],
    ['AC6', 'Hapus favorit menghasilkan 204 dan membebaskan slot; buku tidak ada mendapat 404.'],
    ['AC7', 'Frontend menampilkan penghitung, tombol, filter, dan pesan penolakan API.'],
], [42, 426])
para('2. Bentuk Data dan Kontrak Endpoint', 'sub')
para('Migrasi 2026_11_28_000001_create_favorites_table.php membuat kolom id, user_id, '
     'book_id, dan slot. Semua kolom tersebut wajib terisi. Pasangan user_id–book_id dan '
     'user_id–slot masing-masing unik. Penghapusan buku atau akun menghapus favorit terkait '
     'melalui ON DELETE CASCADE. Constraint diuji pada SQLite dan MariaDB Compose.')
table([
    ['Endpoint', 'Sukses', 'Error'],
    ['GET /api/favorites', '200', '401'],
    ['POST /api/favorites', '201', '401, 409, 422'],
    ['DELETE /api/favorites/{book}', '204', '401, 404'],
], [300, 64, 104])
para('3. Rencana dan Urutan Commit', 'sub')
para('plan.md ditulis pada commit pertama, sebelum migrasi, tes fitur, dan implementasi. '
     'Enam commit pekerjaan fitur tercatat berurutan sebagai berikut. Revisi dokumentasi '
     'dilakukan setelah rangkaian fitur selesai dan tidak mengubah riwayat keenam langkah.')
table([
    ['Langkah', 'Commit', 'Hasil'],
    ['1', '2d8ed74', 'PRD, ERD, OpenAPI, dan plan'],
    ['2', '6fa741f', 'Migrasi dan tes constraint'],
    ['3', '8e5004e', 'Tes acceptance sebelum API'],
    ['4', '0e1ecbd', 'Implementasi API; tes hijau'],
    ['5', 'e77ec01', 'Tombol dan filter pada frontend'],
    ['6', '1893e80', 'Bukti dan laporan awal'],
], [52, 72, 344])
terminal_evidence('git-history.jpg', 'Output git log asli ditampilkan pada editor VS Code.',
                  'Screenshot terminal git log belum tersedia. Daftar di atas berasal dari '
                  'git log aktual; output lengkap disimpan di real/git-log-current.txt.')

para('4. Pengujian Merah pada Commit Sebelum Implementasi', 'sub')
para('Pengujian ulang dilakukan pada worktree terpisah dengan HEAD 8e5004e, yaitu commit '
     'yang sudah memuat FavoriteTest tetapi belum memuat controller favorit. Perintah '
     'php artisan test --filter=fourth_different_favorite_is_rejected_with_422 menghasilkan '
     'satu tes gagal dan exit code 1. Assertion mengharapkan 422, sedangkan API mengembalikan 404.')
terminal_evidence('red-tests.jpg', 'AC2 gagal pada commit sebelum implementasi, dari Test Explorer lokal.',
                  'Screenshot terminal merah perlu diambil manual. Output eksekusi asli '
                  'yang tersedia disimpan dalam real/red-rerun.txt; output tersebut tidak '
                  'direkonstruksi menjadi gambar terminal.')
story.append(Preformatted('Petikan output asli CLI:\nExpected response status code [422] but received 404.\n'
                         'Failed asserting that 404 is identical to 422.\nTests: 1 failed (1 assertions)\nExit code: 1', styles['code']))
para('5. Pengujian Hijau dengan File Tes yang Sama', 'sub')
para('Pada checkout implementasi, php artisan test --filter=FavoriteTest menghasilkan '
     '11 tes lulus dengan 81 assertion dan exit code 0. Seluruh suite juga sudah lulus '
     '34 tes dengan 121 assertion. Hash SHA-256 file tes merah dan hijau identik:')
story.append(Preformatted('50A9CA58E9A3D61111F9BD5090CFC45A7D9D\n1583C3E2E03F963750F9443118DE', styles['code']))
terminal_evidence('green-tests.jpg', 'Sebelas tes favorit lulus pada Test Explorer tanpa perubahan file tes.',
                  'Screenshot terminal hijau perlu diambil manual. Output eksekusi asli '
                  'tersedia di real/green-rerun.txt; perbandingan git diff terhadap commit '
                  '8e5004e tidak menunjukkan perubahan file tes.')
if pending:
    para('Pengambilan screenshot terminal otomatis terhambat karena alat kontrol komputer '
         'memblokir aplikasi PowerShell. Karena itu, bukti gambar merah, hijau, dan git log '
         'masih memerlukan pengambilan manual. Gambar frontend dan Docker pada bagian '
         'berikut merupakan screenshot aplikasi yang benar-benar berjalan.', 'plain')
else:
    para('Screenshot merah dan hijau diambil dari Test Explorer VS Code yang menjalankan '
         'PHPUnit lokal. Output git log ditangkap dari editor VS Code. Gambar berikut '
         'berasal dari aplikasi yang benar-benar berjalan.', 'plain')

para('6. Menjalankan Aplikasi melalui Docker Compose', 'sub')
para('Aplikasi dijalankan dengan docker compose up -d --build db backend frontend. '
     'Service database memakai MariaDB, backend memakai Laravel dan FrankenPHP, '
     'sedangkan frontend dilayani Nginx. Aplikasi diakses melalui http://localhost:8080. '
     'Screenshot Docker Desktop memperlihatkan stack kepluts dan tiga container aktif.')
figure('docker-native.jpg', 'Stack Compose dan tiga container aktif pada Docker Desktop.', 265)

para('7. Menambah Tiga Favorit', 'sub')
para('Pengujian frontend memakai akun demo baru dan katalog dengan sedikitnya empat buku. '
     'Tiga penambahan pertama menghasilkan respons 201. Penghitung berubah menjadi 3/3, '
     'dan tombol pada tiga buku tersebut berubah menjadi Hapus favorit. Screenshot diambil '
     'langsung sebagai JPEG dari browser yang menampilkan aplikasi, tanpa membuat ulang isi layar.')
figure('frontend-three.jpg', 'Tiga buku berhasil disimpan sebagai favorit pribadi.', 245)
para('8. Menolak Buku Keempat', 'sub')
para('Ketika buku berbeda keempat difavoritkan, server mengembalikan 422 dengan pesan '
     'Maksimal 3 buku favorit per pengguna. Frontend menampilkan pesan tersebut, '
     'mempertahankan penghitung pada 3/3, dan tidak mengubah status buku keempat.')
figure('frontend-limit.jpg', 'Penolakan buku keempat melalui frontend dengan jumlah tetap 3/3.', 245)
para('9. Memuat Ulang dan Memfilter Favorit', 'sub')
para('Setelah halaman dimuat ulang, daftar tiga favorit kembali diperoleh dari API. '
     'Ketika Hanya favorit saya diaktifkan, katalog menampilkan tepat tiga buku milik '
     'pengguna aktif. Hasil ini membuktikan daftar tersimpan pada server dan filter bekerja.')
figure('frontend-filter.jpg', 'Filter hanya menampilkan tiga buku favorit pengguna aktif.', 245)
para('10. Menghapus Favorit dan Menggunakan Slot Kembali', 'sub')
para('Satu favorit dihapus melalui tombol Hapus favorit. API mengembalikan 204, '
     'penghitung menjadi 2/3, dan daftar terfilter berkurang menjadi dua. Setelah filter '
     'dinonaktifkan, buku keempat berhasil ditambahkan dengan 201 karena slot tersedia kembali.')
figure('frontend-remove.jpg', 'Penghapusan satu favorit menurunkan penghitung menjadi 2/3.', 235)

para('D. Tugas dan Analisis', 'heading')
para('1. Analisis Aturan Bisnis', 'sub')
para('Batas tiga favorit tidak hanya diperiksa frontend. Controller mengunci baris '
     'pengguna dalam transaksi sebelum memeriksa daftar dan memilih slot kosong. '
     'Database juga membatasi slot pada nilai 1, 2, dan 3, dengan keunikan slot per '
     'pengguna. Dengan demikian, permintaan langsung ke API tetap tunduk pada batas kapasitas.')
para('2. Satu Usulan AI yang Diubah', 'sub')
para('Usulan AI yang dipertimbangkan adalah menonaktifkan semua tombol Favoritkan '
     'setelah daftar mencapai 3/3. Usulan tersebut diubah karena pengguna perlu melihat '
     'alasan penolakan dari server, dan aturan API harus tetap berlaku untuk permintaan langsung. '
     'Sebagai gantinya, tombol tetap mengirim permintaan ketika daftar penuh; server '
     'mengembalikan 422 dan frontend menampilkan pesannya. Tombol dinonaktifkan hanya '
     'selama data dimuat atau permintaan masih diproses.')
para('3. Bukti dan Reproduksi', 'sub')
para('Semua JPG pada laporan berasal dari tangkapan aplikasi aktual. Docker Desktop '
     'ditangkap melalui jendela native; screenshot frontend diambil langsung sebagai '
     'JPEG dengan kualitas 95 dari browser headed yang menjalankan skenario pada API nyata. '
     'Tidak ada respons API yang dimock. Lokasi JPG dan catatan pengambilan berada di '
     'evidence/p11b/real/. ' + ('Screenshot terminal yang belum tersedia dinyatakan secara terbuka.'
     if pending else 'Screenshot Test Explorer dipasangkan dengan output CLI dan riwayat Git asli.'))

para('E. Kesimpulan', 'heading')
para('Fitur favorit pribadi dengan batas tiga buku berhasil diterapkan pada Bibliotech. '
     'Dokumen kebutuhan, bentuk data, dan kontrak dibuat sebelum implementasi. Tes '
     'acceptance di-commit lebih dahulu, terbukti gagal pada endpoint yang belum ada, '
     'lalu lulus dengan file tes yang sama setelah API ditambahkan. Fitur berjalan '
     'melalui Docker Compose dan alurnya berhasil diverifikasi dari frontend. ' + (
     'Untuk melengkapi seluruh syarat bukti tugas, screenshot terminal merah, hijau, '
     'dan git log masih perlu ditambahkan secara manual.' if pending else
     'Screenshot pengujian merah, hijau, riwayat Git, dan fitur sudah dilampirkan.'))
para('F. Daftar Pustaka', 'heading')
for entry in [
    '[1] Ketentuan tugas P11b mata kuliah Konfigurasi dan Evolusi Perangkat Lunak, 2026.',
    '[2] Falah Auladi. Repository Bibliotech dan dokumen PRD.md, erd.md, openapi.yaml, '
    'plan.md serta tes. https://github.com/xirenaaa/541475_KEPL-UTS/tree/feature/p11b-favorites. '
    'Diakses 28 November 2026.',
]:
    para(entry, 'plain')

assert subprocess.check_output([
    'git', 'diff', '8e5004e', '--', 'backend/tests/Feature/FavoriteTest.php',
], cwd=ROOT) == b'', 'The test must remain unchanged.'
doc = SimpleDocTemplate(str(OUT), pagesize=letter, rightMargin=72, leftMargin=72,
                        topMargin=72, bottomMargin=72, title='Laporan P11b Fitur Favorit Pribadi Buku', author='Falah Auladi')
doc.build(story, onFirstPage=cover)
pdf = fitz.open(OUT)
for i, sheet in enumerate(pdf, 1):
    sheet.get_pixmap(matrix=fitz.Matrix(1.4, 1.4)).save(QA / f'page-{i}.png')
print(f'Built {OUT.name}: {len(pdf)} pages; real screenshot figures: {figure_count}.')
print(f'Review images: {QA}')

from PIL import Image as PILImage
captures = []
for file in sorted(HERE.glob('*.jpg')):
    with PILImage.open(file) as image:
        assert image.format == 'JPEG', f'{file.name} is not JPEG'
        captures.append({
            'file': file.name, 'format': image.format, 'width': image.width, 'height': image.height,
            'sha256': hashlib.sha256(file.read_bytes()).hexdigest(),
            'source': ('native VS Code Test Explorer running local PHPUnit' if file.name in ['red-tests.jpg','green-tests.jpg'] else
                       'native VS Code editor displaying actual git log output' if file.name == 'git-history.jpg' else
                       'native Docker Desktop window' if file.name.startswith('docker') else
                       'headed browser, live localhost:8080 Compose frontend'),
        })
(HERE / 'capture-manifest.json').write_text(json.dumps({
    'createdAt': datetime.now(timezone.utc).isoformat(), 'captures': captures,
    'pendingManualCaptures': pending,
}, indent=2), encoding='utf-8')
with ZipFile(ROOT / 'P11b_Screenshot_Asli_JPG.zip', 'w', ZIP_DEFLATED) as bundle:
    for capture in captures:
        bundle.write(HERE / capture['file'], capture['file'])
    bundle.write(HERE / 'capture-manifest.json', 'capture-manifest.json')
print(f'Bundled {len(captures)} verified JPEG captures; pending manual: {len(pending)}.')
