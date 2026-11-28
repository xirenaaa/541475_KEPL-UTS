"""Build the submission PDF from recorded verification artifacts."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
from xml.sax.saxutils import escape

import pymupdf as fitz
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, Table, TableStyle,
)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUTPUT = ROOT / 'P11b_541475_Falah_Auladi.pdf'
QA = Path('D:/tmp/p11b-pdf-qa')
QA.mkdir(parents=True, exist_ok=True)
pdfmetrics.registerFont(TTFont('ArialP11b', 'C:/Windows/Fonts/arial.ttf'))
pdfmetrics.registerFont(TTFont('ArialBoldP11b', 'C:/Windows/Fonts/arialbd.ttf'))
styles = getSampleStyleSheet()
styles.add(ParagraphStyle('BodyP11b', fontName='ArialP11b', fontSize=10.2, leading=15, spaceAfter=8))
styles.add(ParagraphStyle('TitleP11b', fontName='ArialBoldP11b', fontSize=20, leading=25, spaceAfter=14))
styles.add(ParagraphStyle('HeadP11b', fontName='ArialBoldP11b', fontSize=13, leading=18, spaceAfter=10))
styles.add(ParagraphStyle('SmallP11b', fontName='ArialP11b', fontSize=8.5, leading=12, spaceAfter=6))
styles.add(ParagraphStyle('CaptionP11b', parent=styles['SmallP11b'], alignment=TA_CENTER, spaceBefore=7, spaceAfter=12))
story = []


def p(text, style='BodyP11b'):
    story.append(Paragraph(text, styles[style]))


def pic(name, caption, max_height=140*mm):
    image = Image(str(HERE / name))
    ratio = min(174*mm/image.imageWidth, max_height/image.imageHeight)
    image.drawWidth = image.imageWidth * ratio
    image.drawHeight = image.imageHeight * ratio
    story.append(image)
    p(caption, 'CaptionP11b')


def page(title):
    if story:
        story.append(PageBreak())
    p(title, 'HeadP11b')


results = json.loads((HERE / 'frontend-results.json').read_text())
assert results['base'] == 'http://localhost:8080', 'Only record the Compose frontend in this report.'
hash_now = hashlib.sha256((ROOT / 'backend/tests/Feature/FavoriteTest.php').read_bytes()).hexdigest()
hash_committed = hashlib.sha256(subprocess.check_output([
    'git', 'show', '8e5004e:backend/tests/Feature/FavoriteTest.php'
], cwd=ROOT)).hexdigest()
# Git stores LF and a Windows worktree can use CRLF: compare semantic bytes too.
assert subprocess.check_output(['git', 'diff', '8e5004e', '--', 'backend/tests/Feature/FavoriteTest.php'], cwd=ROOT) == b''

p('Laporan P11b<br/>Fitur Favorit Pribadi Buku', 'TitleP11b')
p('Falah Auladi<br/>NIM 24/541475/SV/24912<br/>Sarjana Terapan Teknologi Rekayasa Perangkat Lunak<br/>'
  'Sekolah Vokasi, Universitas Gadjah Mada<br/>Konfigurasi dan Evolusi Perangkat Lunak<br/>'
  'Dosen pengampu: Galih Malela Damaraji<br/>28 November 2026')
p('Hasil fitur', 'HeadP11b')
p('Bibliotech kini menyediakan favorit buku pribadi dengan batas tiga buku per akun. '
  'Pengguna dapat menambah, melihat, memfilter, dan menghapus favorit melalui katalog. '
  'Penambahan buku berbeda keempat ditolak server dengan 422 dan tidak mengubah daftar.')
p('Repository: <link href="https://github.com/xirenaaa/541475_KEPL-UTS/tree/feature/p11b-favorites" '
  'color="#174a80">github.com/xirenaaa/541475_KEPL-UTS/tree/feature/p11b-favorites</link>', 'SmallP11b')
p('Ringkasan verifikasi', 'HeadP11b')
for text in [
    'Dokumen kebutuhan, ERD, kontrak API, dan rencana masuk sebelum migrasi maupun implementasi.',
    'Tes API ditulis dan di-commit lebih dahulu. Merah: 10 gagal, 1 lulus; hijau: 11 lulus, 81 assertion.',
    'Seluruh suite laptop: 34 tes lulus, 121 assertion. Build produksi frontend berhasil.',
    'Aplikasi dijalankan lewat Docker Compose: Vue/Nginx, Laravel/FrankenPHP, dan MariaDB.',
    'Alur frontend diuji lewat browser headless dengan respons API nyata, tanpa mock.',
]:
    p('• ' + text)
p('File utama: PRD.md, erd.md, openapi.yaml, plan.md, migrasi favorites, '
  'FavoriteTest.php, FavoriteSchemaTest.php, dan bukti pada evidence/p11b/.', 'SmallP11b')

page('Urutan pekerjaan dan riwayat commit')
p('plan.md dibuat pada commit pertama. Enam langkah memiliki subjek commit yang tetap. '
  'Screenshot berikut diambil sebelum commit terakhir yang memuat laporan ini; '
  'lima commit awal membuktikan rencana dan tes mendahului implementasi. '
  'Commit keenam bernama docs(p11b): record verification evidence and submission report '
  'dapat diperiksa langsung pada riwayat cabang repository.')
pic('git-log.png', 'Gambar 1. Output asli git log, diurutkan dari langkah pertama.', 96*mm)
rows = [['Langkah', 'Hasil yang diperiksa'],
        ['1', 'PRD, ERD, OpenAPI, dan plan ditulis sebelum kode'],
        ['2', 'Migrasi dan 12 tes constraint database lulus'],
        ['3', '11 tes kontrak API; hasil merah sebelum endpoint ada'],
        ['4', 'API selesai; tes yang sama hijau; seluruh suite lulus'],
        ['5', 'Frontend selesai, build lulus, alur browser diverifikasi'],
        ['6', 'Bukti, petunjuk reproduksi, dan laporan PDF ini']]
table = Table([[Paragraph(escape(c), styles['SmallP11b']) for c in row] for row in rows], colWidths=[22*mm, 148*mm])
table.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#eef1f5')),
                          ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                          ('LEFTPADDING', (0, 0), (-1, -1), 8), ('RIGHTPADDING', (0, 0), (-1, -1), 8),
                          ('TOPPADDING', (0, 0), (-1, -1), 6), ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                          ('LINEBELOW', (0, 0), (-1, 0), .5, colors.lightgrey)]))
story.append(table)

page('Tes merah sebelum implementasi')
p('Pada commit 8e5004e, FavoriteTest sudah tersimpan dan endpoint /api/favorites belum ada. '
  'Perintah php artisan test --filter=FavoriteTest --colors=never dijalankan pada PHP laptop '
  'dengan database SQLite in-memory. AC2 mengharapkan 422 untuk penambahan buku keempat, '
  'tetapi menerima 404. Exit code 1; 10 tes gagal dan 1 tes lulus.')
pic('red.png', 'Gambar 2. Screenshot transkrip output asli red.txt. Assertion AC2 gagal pada status 422.', 170*mm)
p('Screenshot tes pada laporan ini menampilkan file output asli perintah di browser agar mudah dibaca; '
  'bukan tangkapan terminal interaktif. Log lengkap red.txt dan green.txt ikut di-commit. '
  'Tes terakhir mendapat 404 sesuai harapan meskipun endpoint belum ada; bukti merah utama adalah AC2.', 'SmallP11b')

page('Tes hijau dengan tes yang sama')
p('Setelah controller dan route ditambahkan, 11 tes API favorit lulus dengan 81 assertion. '
  'Seluruh suite berisi 34 tes lulus dengan 121 assertion. File FavoriteTest tidak diubah '
  'antara commit tes dan implementasi; git diff terhadap commit 8e5004e kosong.')
pic('green.png', 'Gambar 3. Screenshot transkrip output asli green.txt; exit code 0.', 130*mm)
p('SHA-256 file tes saat merah dan hijau:', 'SmallP11b')
p(hash_now.upper(), 'SmallP11b')
p('Bukti hash: test-hash-red.txt dan test-hash-green.txt. Tes mencakup batas tiga, duplikat 409, '
  'autentikasi 401, isolasi akun, input invalid 422, serta hapus idempoten 204 dan slot yang dapat dipakai lagi.', 'SmallP11b')
p('Bentuk data dan kontrak', 'HeadP11b')
p('Tabel favorites memiliki user_id dan book_id NOT NULL dengan foreign key CASCADE, '
  'UNIQUE(user_id, book_id), ENUM slot 1–3, dan UNIQUE(user_id, slot). Kombinasi domain dan '
  'keunikan slot membuat baris keempat mustahil disimpan untuk pengguna yang sama. '
  'Transaksi API mengunci baris users untuk mengurutkan mutasi akun yang sama.')
p('Kontrak: GET /favorites → 200/401; POST /favorites → 201/401/409/422; '
  'DELETE /favorites/{book} → 204/401/404. Semua identitas pengguna diambil dari token. '
  'Constraint juga diverifikasi langsung di MariaDB Compose; hasil ada di mariadb-constraints.txt.', 'SmallP11b')

page('Bukti fitur dari frontend Docker Compose')
p('Frontend di http://localhost:8080 menggunakan Nginx dan proxy /api ke backend Compose. '
  'Akun demo baru digunakan agar favorit pengguna lain tidak berubah. Tiga tombol Favoritkan '
  'menghasilkan 201; klik buku keempat menghasilkan 422 dan penghitung tetap 3/3.')
pic('frontend-limit.png', 'Gambar 4. Pesan batas tiga dari API terlihat pada katalog; buku keempat tidak menjadi favorit.', 145*mm)
p('Setelah reload, tiga favorit tetap tampil. Filter hanya menampilkan buku favorit. '
  'Menghapus satu favorit menghasilkan 204, menurunkan penghitung menjadi dua, dan '
  'memungkinkan buku keempat ditambahkan. Tidak ada JavaScript page error selama pengujian.')
pic('frontend-remove.png', 'Gambar 5. Filter favorit setelah satu buku dihapus: penghitung dan daftar menjadi dua.', 96*mm)

page('Docker Compose dan usulan AI yang diubah')
p('Perintah yang dijalankan', 'HeadP11b')
p('docker compose up -d --build db backend frontend<br/>'
  'docker compose ps<br/>node evidence/p11b/verify_frontend.cjs', 'SmallP11b')
pic('docker-status.png', 'Gambar 6. Status layanan Compose dan hasil verifikasi frontend.', 106*mm)
p('Usulan AI yang ditolak atau diubah', 'HeadP11b')
p('<b>Usulan:</b> saat favorit mencapai 3/3, nonaktifkan seluruh tombol Favoritkan untuk buku lain. '
  '<b>Alasan tidak dipakai:</b> pengguna tidak dapat melihat alasan penolakan dari server; '
  'batas pada UI saja juga tidak melindungi API dari permintaan langsung. '
  '<b>Pengganti:</b> tombol tetap dapat mengirim permintaan saat daftar penuh. Server menolak '
  'buku keempat dengan 422 dan pesan yang jelas; frontend mempertahankan penghitung serta '
  'status buku. Tombol hanya dinonaktifkan selama pemuatan atau permintaan berlangsung. '
  'Database menegakkan batas secara mandiri melalui slot 1–3 yang unik per akun.')
p('Catatan pelaksanaan', 'HeadP11b')
p('Docker Desktop dipasang untuk demonstrasi. Startup awal gagal karena drive C: kehabisan '
  'ruang. Installer dan cadangan percobaan dipindah ke D:, lalu disk data Docker yang baru '
  'ditempatkan di D:/DockerData/P11b/disk. Setelah itu engine berjalan. '
  'Perubahan kode aplikasi tetap terbatas pada fitur favorit.', 'SmallP11b')
p('Pengujian browser menggunakan skrip headless lokal dengan respons jaringan nyata. '
  'Akses browser native tidak tersedia untuk pemeriksaan otomatis. '
  'Cara menjalankan ulang dan lokasi seluruh bukti dicatat di evidence/p11b/README.md.', 'SmallP11b')


def footer(canvas, doc):
    canvas.setFont('ArialP11b', 8)
    canvas.setFillColor(colors.HexColor('#666666'))
    canvas.drawString(18*mm, 12*mm, 'P11b | Falah Auladi | 24/541475/SV/24912')
    canvas.drawRightString(192*mm, 12*mm, str(doc.page))


doc = SimpleDocTemplate(str(OUTPUT), pagesize=A4, rightMargin=18*mm, leftMargin=18*mm,
                        topMargin=17*mm, bottomMargin=19*mm, title='P11b Fitur Favorit Pribadi Buku', author='Falah Auladi')
doc.build(story, onFirstPage=footer, onLaterPages=footer)
pdf = fitz.open(OUTPUT)
for number, sheet in enumerate(pdf, 1):
    sheet.get_pixmap(matrix=fitz.Matrix(1.2, 1.2)).save(QA / f'page-{number}.png')
print(f'Built {OUTPUT.name}: {len(pdf)} pages; rendered every page to {QA}')
print('Worktree test SHA256:', hash_now)
print('Committed test SHA256:', hash_committed)
