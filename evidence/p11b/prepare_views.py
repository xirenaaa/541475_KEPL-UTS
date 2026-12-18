"""Display original CLI output in HTML for readable evidence screenshots."""
from pathlib import Path
import html
import subprocess

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent


def read_output(path):
    raw = path.read_bytes()
    return raw.decode('utf-16' if raw.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig').replace('\r\n', '\n').replace('\r', '')


def view(filename, title, command, source, color):
    text = read_output(OUT / source)
    (OUT / filename).write_text(f'''<!doctype html><html lang="id"><meta charset="utf-8">
<title>{html.escape(title)}</title><style>
body{{margin:28px;font:15px Arial,sans-serif;color:#18212b;background:#f3f5f7}}
h1{{font-size:24px;color:{color};margin:0 0 10px}}p{{margin:8px 0}}
pre{{background:white;border:1px solid #ccd4df;border-left:5px solid {color};
padding:16px;font:18px/1.35 Consolas,monospace;white-space:pre-line;overflow-wrap:anywhere}}
</style><h1>{html.escape(title)}</h1>
<p>Falah Auladi | 24/541475/SV/24912 | P11b | Output asli laptop, ditampilkan dari {source}</p>
<p><b>Perintah:</b> {html.escape(command)}</p><pre>{html.escape(text)}</pre></html>''', encoding='utf-8')


if __name__ == '__main__':
    view('red.html', 'Tes merah sebelum implementasi API',
         'php artisan test --filter=FavoriteTest --colors=never (commit 8e5004e)', 'red.txt', '#b42318')
    view('green.html', 'Tes hijau tanpa mengubah tes',
         'php artisan test --filter=FavoriteTest --colors=never', 'green.txt', '#166534')
    log = subprocess.check_output(['git', 'log', '--reverse', '--format=%h  %s', 'd24e456..HEAD'], cwd=ROOT).decode()
    (OUT / 'git-log.txt').write_text(log, encoding='utf-8')
    view('git-log.html', 'Urutan commit sesuai plan.md',
         'git log --reverse --format="%h  %s" d24e456..HEAD', 'git-log.txt', '#174a80')
    if (OUT / 'docker-status.txt').exists():
        view('docker-status.html', 'Docker Compose dan pengujian frontend',
             'docker compose ps; node evidence/p11b/verify_frontend.cjs', 'docker-status.txt', '#174a80')
